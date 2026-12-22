"""Business services and transaction rules."""
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from collections import defaultdict
import csv
from pathlib import Path
from datetime import datetime
from config import TAX_RATE, MEMBERSHIP_DISCOUNTS, EXPIRY_WARNING_DAYS

PRODUCT_FIELDS = ["id", "name", "category", "unit", "price", "quantity", "reorder", "expiry", "supplier_id"]
SUPPLIER_FIELDS = ["id", "name", "contact", "address", "categories"]
CUSTOMER_FIELDS = ["id", "name", "contact", "membership"]

def money(value): return Decimal(str(value)).quantize(Decimal("0.01"))
def dec(value): return Decimal(str(value))

class Store:
    """In-memory domain state backed by Storage."""
    def __init__(self, storage):
        self.storage = storage
        self.products = {x["id"]: x for x in storage.load_csv("products")}
        self.suppliers = {x["id"]: x for x in storage.load_csv("suppliers")}
        self.customers = {x["id"]: x for x in storage.load_csv("customers")}
        self.purchases = storage.load_json("purchases"); self.sales = storage.load_json("sales")
        self.returns = storage.load_json("returns"); self.movements = storage.load_json("stock_movements")

    def persist(self):
        for key, fields in (("products", PRODUCT_FIELDS), ("suppliers", SUPPLIER_FIELDS), ("customers", CUSTOMER_FIELDS)):
            self.storage.save_csv(key, list(getattr(self, key).values()), fields)
        for name, attr in (("purchases", "purchases"), ("sales", "sales"), ("returns", "returns"), ("stock_movements", "movements")): self.storage.save_json(name, getattr(self, attr))

    def add(self, kind, row):
        collection = getattr(self, kind)
        if not row.get("id") or row["id"] in collection: raise ValueError("ID must be present and unique")
        if kind == "products":
            if dec(row["price"]) <= 0 or int(row["quantity"]) < 0 or int(row["reorder"]) < 0: raise ValueError("Invalid product price or quantity")
            if row.get("supplier_id") and row["supplier_id"] not in self.suppliers: raise ValueError("Unknown supplier")
        if kind == "customers" and row.get("membership", "none").lower() not in MEMBERSHIP_DISCOUNTS: raise ValueError("Unknown membership")
        collection[row["id"]] = row; self.persist()

    def update(self, kind, ident, changes):
        if ident not in getattr(self, kind): raise ValueError("Record not found")
        getattr(self, kind)[ident].update(changes); self.persist()

    def delete(self, kind, ident):
        if ident not in getattr(self, kind): raise ValueError("Record not found")
        refs = {"products": any(any(i["product_id"] == ident for i in s["items"]) for s in self.sales) or any(any(i["product_id"] == ident for i in p["items"]) for p in self.purchases), "suppliers": any(p.get("supplier_id") == ident for p in self.products.values()) or any(p["supplier_id"] == ident for p in self.purchases), "customers": any(s.get("customer_id") == ident for s in self.sales)}
        if refs[kind]: raise ValueError("Record has transaction or product dependencies")
        del getattr(self, kind)[ident]; self.persist()

    def purchase(self, supplier_id, lines):
        if supplier_id not in self.suppliers: raise ValueError("Unknown supplier")
        # Validate all lines before changing stock.
        for pid, qty, cost in lines:
            if pid not in self.products or self.products[pid].get("supplier_id") != supplier_id: raise ValueError("Product/supplier mismatch")
            if int(qty) <= 0 or dec(cost) <= 0: raise ValueError("Quantity and cost must be positive")
        ident = f"P{len(self.purchases)+1:04d}"; total = Decimal("0")
        for pid, qty, cost in lines:
            qty=int(qty); total += dec(cost)*qty; self.products[pid]["quantity"] = str(int(self.products[pid]["quantity"])+qty)
            self.movements.append(dict(date=date.today().isoformat(), product_id=pid, type="purchase", quantity=qty, reference=ident))
        self.purchases.append(dict(id=ident, supplier_id=supplier_id, date=date.today().isoformat(), items=[dict(product_id=p, quantity=int(q), unit_cost=str(money(c))) for p,q,c in lines], total=str(money(total))))
        self.persist(); return self.purchases[-1]

    def sale(self, customer_id, lines):
        if customer_id not in self.customers: raise ValueError("Registered customer required")
        today=date.today(); normalized=[]
        for pid, qty in lines:
            if pid not in self.products or int(qty) <= 0: raise ValueError("Unknown product or invalid quantity")
            p=self.products[pid]; expiry=p.get("expiry", "")
            if expiry and date.fromisoformat(expiry) < today: raise ValueError(f"{p['name']} is expired")
            if int(p["quantity"]) < int(qty): raise ValueError(f"Insufficient stock for {p['name']}")
            normalized.append((pid,int(qty),money(p["price"])))
        subtotal=sum((price*q for _,q,price in normalized), Decimal("0")); rate=MEMBERSHIP_DISCOUNTS.get(self.customers[customer_id].get("membership", "none").lower(), Decimal("0")); discount=money(subtotal*rate); tax=money((subtotal-discount)*TAX_RATE); total=money(subtotal-discount+tax)
        ident=f"B{len(self.sales)+1:04d}"; items=[]
        for pid,q,price in normalized:
            self.products[pid]["quantity"]=str(int(self.products[pid]["quantity"])-q); items.append(dict(product_id=pid,quantity=q,price=str(price),total=str(money(price*q))))
            self.movements.append(dict(date=today.isoformat(),product_id=pid,type="sale",quantity=-q,reference=ident))
        bill=dict(id=ident,customer_id=customer_id,date=today.isoformat(),items=items,subtotal=str(money(subtotal)),discount=str(discount),tax=str(tax),total=str(total),status="completed")
        self.sales.append(bill); self.persist(); return bill

    def cancel(self, bill_id):
        sale=next((s for s in self.sales if s["id"]==bill_id),None)
        if not sale or sale["status"] != "completed": raise ValueError("Completed bill not found")
        sale["status"]="cancelled"
        for item in sale["items"]: self.products[item["product_id"]]["quantity"]=str(int(self.products[item["product_id"]]["quantity"])+item["quantity"])
        self.persist()

    def process_return(self, bill_id, product_id, quantity, approved):
        sale=next((s for s in self.sales if s["id"]==bill_id and s["status"]=="completed"),None)
        if not sale or not approved: raise ValueError("Approved return requires a completed bill")
        if any(r["bill_id"]==bill_id and r["product_id"]==product_id for r in self.returns): raise ValueError("Return already processed for this bill item")
        item=next((i for i in sale["items"] if i["product_id"]==product_id),None); p=self.products.get(product_id)
        if not item or int(quantity)!=item["quantity"]: raise ValueError("Return quantity must match the original line")
        if p.get("expiry") and date.fromisoformat(p["expiry"])<date.today(): raise ValueError("Expired product cannot be restocked")
        # Refund the sale price actually charged, allocating bill discount and tax
        # proportionally across the original item subtotal.
        subtotal=dec(sale["subtotal"]); after_discount=subtotal-dec(sale["discount"])
        factor=(dec(sale["total"])/subtotal) if subtotal else Decimal(0)
        refund=money(dec(item["total"])*int(quantity)/item["quantity"]*factor)
        self.products[product_id]["quantity"]=str(int(p["quantity"])+int(quantity)); self.returns.append(dict(id=f"R{len(self.returns)+1:04d}",bill_id=bill_id,product_id=product_id,quantity=int(quantity),refund=str(refund),status="approved",date=date.today().isoformat()))
        self.movements.append(dict(date=date.today().isoformat(),product_id=product_id,type="return",quantity=int(quantity),reference=bill_id)); self.persist()

    def low_stock(self): return [p for p in self.products.values() if int(p["quantity"])<=int(p["reorder"])]
    def near_expiry(self, days=EXPIRY_WARNING_DAYS):
        end=date.today()+timedelta(days=days); return [p for p in self.products.values() if p.get("expiry") and date.today()<=date.fromisoformat(p["expiry"])<=end]
    def purchase_expenditure(self): return sum((dec(p["total"]) for p in self.purchases),Decimal("0"))

    def cost_of_goods_sold(self):
        latest_cost={}
        for purchase in self.purchases:
            for item in purchase["items"]: latest_cost[item["product_id"]]=dec(item["unit_cost"])
        cost=Decimal(0)
        for sale in self.sales:
            if sale.get("status")!="completed": continue
            for item in sale["items"]: cost+=latest_cost.get(item["product_id"],dec(item["price"]))*item["quantity"]
        for ret in self.returns:
            if ret.get("status")=="approved": cost-=latest_cost.get(ret["product_id"],dec(self.products[ret["product_id"]]["price"]))*int(ret["quantity"])
        return cost

    def gross_margin(self): return self.revenue()-self.cost_of_goods_sold()

    def returns_value(self): return sum((dec(r.get("refund", "0")) for r in self.returns if r.get("status")=="approved"),Decimal("0"))

    def revenue(self): return sum((dec(s["total"]) for s in self.sales if s["status"]=="completed"),Decimal("0"))-self.returns_value()

    def time_reports(self, period):
        grouped=defaultdict(lambda: dict(bills=0,gross_sales=Decimal(0),discounts=Decimal(0),net_sales=Decimal(0)))
        for sale in self.sales:
            if sale.get("status")!="completed": continue
            d=date.fromisoformat(sale["date"])
            if period=="daily": key=d.isoformat()
            elif period=="weekly": key=f"{d.isocalendar().year}-W{d.isocalendar().week:02d}"
            elif period=="monthly": key=d.strftime("%Y-%m")
            else: raise ValueError("period must be daily, weekly, or monthly")
            row=grouped[key]; row["bills"]+=1; row["gross_sales"]+=dec(sale["subtotal"]); row["discounts"]+=dec(sale["discount"]); row["net_sales"]+=dec(sale["total"])
        for row in grouped.values(): row["average_bill_value"]=row["net_sales"]/row["bills"] if row["bills"] else Decimal(0)
        # Allocate approved refunds to the original bill's time bucket.
        for ret in self.returns:
            sale=next((s for s in self.sales if s["id"]==ret["bill_id"]),None)
            if not sale or sale.get("status")!="completed": continue
            d=date.fromisoformat(sale["date"]); key=d.isoformat() if period=="daily" else f"{d.isocalendar().year}-W{d.isocalendar().week:02d}" if period=="weekly" else d.strftime("%Y-%m")
            if key in grouped: grouped[key]["net_sales"]-=dec(ret.get("refund","0"))
        for row in grouped.values(): row["average_bill_value"]=row["net_sales"]/row["bills"] if row["bills"] else Decimal(0)
        return [dict(period=k,**v) for k,v in sorted(grouped.items())]

    def supplier_analytics(self):
        result=[]
        for sid,supplier in self.suppliers.items():
            purchases=[p for p in self.purchases if p.get("supplier_id")==sid]
            result.append(dict(supplier_id=sid,supplier=supplier["name"],purchase_count=len(purchases),purchase_value=sum((dec(p["total"]) for p in purchases),Decimal(0)),products_supplied=len({i["product_id"] for p in purchases for i in p["items"]})))
        return sorted(result,key=lambda r:r["purchase_value"],reverse=True)

    def customer_analytics(self, customer_id=None):
        result=[]
        for cid,customer in self.customers.items():
            bills=[s for s in self.sales if s.get("customer_id")==cid and s.get("status")=="completed"]
            counts=defaultdict(int)
            for bill in bills:
                for item in bill["items"]: counts[item["product_id"]]+=item["quantity"]
            total=sum((dec(b["total"]) for b in bills),Decimal(0))-sum((dec(r.get("refund","0")) for r in self.returns if any(b["id"]==r["bill_id"] for b in bills)),Decimal(0))
            result.append(dict(customer_id=cid,customer=customer["name"],total_bills=len(bills),total_spending=total,average_bill_value=total/len(bills) if bills else Decimal(0),most_purchased_products=", ".join(self.products[p]["name"] for p,n in sorted(counts.items(),key=lambda x:-x[1])[:3])))
        if customer_id is not None: return [r for r in result if r["customer_id"]==customer_id]
        return result

    def category_analytics(self):
        result=defaultdict(lambda:dict(category="",revenue=Decimal(0),quantity_sold=0,inventory_value=Decimal(0),stock_units=0))
        cost_by_product={}
        for purchase in self.purchases:
            for item in purchase["items"]: cost_by_product[item["product_id"]]=dec(item["unit_cost"])
        for p in self.products.values():
            row=result[p["category"]]; row["category"]=p["category"]; row["stock_units"]+=int(p["quantity"]); row["inventory_value"]+=cost_by_product.get(p["id"],dec(p["price"]))*int(p["quantity"])
        for sale in self.sales:
            if sale.get("status")!="completed": continue
            subtotal=dec(sale["subtotal"])
            for item in sale["items"]:
                category=self.products.get(item["product_id"],{}).get("category","Unknown"); row=result[category]; row["category"]=category
                row["revenue"]+=dec(sale["total"])*dec(item["total"])/subtotal if subtotal else Decimal(0); row["quantity_sold"]+=item["quantity"]
        # Refunds reduce category revenue proportionally to the historical item value.
        for ret in self.returns:
            category=self.products.get(ret["product_id"],{}).get("category","Unknown"); result[category]["revenue"]-=dec(ret.get("refund","0"))
        return sorted(result.values(),key=lambda r:r["category"])

    def product_report(self):
        sold=defaultdict(int); revenue=defaultdict(lambda:Decimal(0))
        for s in self.sales:
            if s.get("status")!="completed": continue
            subtotal=dec(s["subtotal"])
            for i in s["items"]:
                sold[i["product_id"]]+=i["quantity"]
                revenue[i["product_id"]]+=dec(s["total"])*dec(i["total"])/subtotal if subtotal else Decimal(0)
        for r in self.returns: sold[r["product_id"]]-=int(r["quantity"]); revenue[r["product_id"]]-=dec(r.get("refund","0"))
        return [dict(product_id=p["id"],name=p["name"],category=p["category"],stock=p["quantity"],units_sold=sold[p["id"]],sales_revenue=money(revenue[p["id"]])) for p in self.products.values()]

    def report_rows(self, name):
        if name=="products": return self.product_report()
        if name=="suppliers": return self.supplier_analytics()
        if name=="customers": return self.customer_analytics()
        if name=="low_stock": return [dict(id=p["id"],name=p["name"],quantity=p["quantity"],reorder=p["reorder"]) for p in self.low_stock()]
        if name=="near_expiry": return [dict(id=p["id"],name=p["name"],quantity=p["quantity"],expiry=p["expiry"]) for p in self.near_expiry()]
        if name=="categories": return self.category_analytics()
        if name=="monthly_sales": return self.time_reports("monthly")
        raise ValueError("Unknown report")

    def export_report(self, name, directory="reports/exports"):
        rows=self.report_rows(name); path=Path(directory); path.mkdir(parents=True,exist_ok=True)
        filename=f"{name}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.csv"; target=path/filename
        fields=list(rows[0]) if rows else ["message"]
        with target.open("w",newline="",encoding="utf-8") as stream:
            writer=csv.DictWriter(stream,fieldnames=fields); writer.writeheader(); writer.writerows(rows) if rows else writer.writerow({"message":"No records"})
        return target
