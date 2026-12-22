"""GreenBasket terminal application entry point."""
from datetime import date, timedelta
from decimal import Decimal
from storage import Storage
from services import Store, PRODUCT_FIELDS, SUPPLIER_FIELDS, CUSTOMER_FIELDS

def sample(store):
    if store.products or store.suppliers or store.customers: return
    suppliers=[("SUP01","Harvest Farms","555-0101","North Road","grains,fruits,vegetables"),("SUP02","Dairy Valley","555-0102","Milk Lane","dairy"),("SUP03","Pantry Wholesale","555-0103","Market Street","packaged foods"),("SUP04","Homewise Supply","555-0104","Oak Avenue","household essentials"),("SUP05","Fresh Fields","555-0105","Green Road","fruits,vegetables")]
    for i,n,c,a,cats in suppliers: store.suppliers[i]=dict(id=i,name=n,contact=c,address=a,categories=cats)
    customers=[("C001","Asha Patel","555-1001","gold"),("C002","Noah Kim","555-1002","silver"),("C003","Mia Chen","555-1003","none"),("C004","Liam Smith","555-1004","platinum"),("C005","Zara Ali","555-1005","silver"),("C006","Ethan Jones","555-1006","none"),("C007","Ivy Brown","555-1007","gold"),("C008","Leo Garcia","555-1008","none")]
    for i,n,c,m in customers: store.customers[i]=dict(id=i,name=n,contact=c,membership=m)
    data=[("Rice","Grains","kg","2.49",60,15,"SUP01",60),("Apples","Fruits","kg","3.20",30,10,"SUP05",3),("Bananas","Fruits","kg","1.80",22,8,"SUP05",30),("Carrots","Vegetables","kg","1.45",18,7,"SUP01",8),("Spinach","Vegetables","packet","2.10",6,8,"SUP01",2),("Milk","Dairy","litre","2.75",25,10,"SUP02",6),("Yogurt","Dairy","packet","1.60",12,5,"SUP02",20),("Cheddar","Dairy","kg","8.40",9,4,"SUP02",11),("Pasta","Packaged Foods","packet","1.25",45,12,"SUP03",90),("Tomato Sauce","Packaged Foods","jar","2.35",20,8,"SUP03",100),("Oats","Packaged Foods","packet","3.15",16,6,"SUP03",120),("Tea","Packaged Foods","box","4.50",4,6,"SUP03",180),("Dish Soap","Household Essentials","bottle","3.80",14,5,"SUP04",0),("Paper Towels","Household Essentials","roll","2.20",35,10,"SUP04",0),("Olive Oil","Packaged Foods","litre","9.90",7,4,"SUP03",240)]
    for n,c,u,p,q,r,s,days in data: store.products[n[:3].upper()+str(len(store.products)+1).zfill(2)]=dict(id=n[:3].upper()+str(len(store.products)+1).zfill(2),name=n,category=c,unit=u,price=p,quantity=str(q),reorder=str(r),expiry=(date.today()+timedelta(days=days)).isoformat() if days else "",supplier_id=s)
    store.persist()

def table(title, rows, columns):
    print("\n"+title+"\n"+"-"*90)
    if not rows: print("  No records."); return
    print(" | ".join(columns)); print("-"*90)
    for row in rows: print(" | ".join(str(row.get(c,""))[:24] for c in columns))

def ask(label): return input(label).strip()
def run():
    store=Store(Storage()); sample(store)
    while True:
        print("\n==================================================\n                  GREENBASKET\n        GROCERY STORE MANAGEMENT SYSTEM\n==================================================\n1 Products  2 Suppliers  3 Customers  4 Purchases  5 Sales & Billing\n6 Inventory  7 Analytics  8 Reports  9 Store Overview  10 Exit")
        try: choice=ask("Choice: ")
        except (EOFError,KeyboardInterrupt): print(); break
        try:
            if choice=="10": break
            if choice in ("1","2","3"):
                kind={"1":"products","2":"suppliers","3":"customers"}[choice]; fields={"products":PRODUCT_FIELDS,"suppliers":SUPPLIER_FIELDS,"customers":CUSTOMER_FIELDS}[kind]
                print("1 List  2 Add  3 Search  4 Update  5 Delete"); op=ask("Choice: ")
                coll=getattr(store,kind)
                if op=="1": table(kind.title(),list(coll.values()),fields)
                elif op=="2":
                    row={f:ask(f"{f}: ") for f in fields}; store.add(kind,row); print("Saved.")
                elif op=="3":
                    term=ask("Search: ").lower(); table("Results",[r for r in coll.values() if term in " ".join(map(str,r.values())).lower()],fields)
                elif op=="4":
                    ident=ask("ID: "); changes={f:ask(f"{f} (blank keeps current): ") for f in fields if f!="id"}; store.update(kind,ident,{k:v for k,v in changes.items() if v}); print("Updated.")
                elif op=="5":
                    ident=ask("ID to delete: ");
                    if ask("Confirm delete? (yes/no): ").lower()=="yes": store.delete(kind,ident); print("Deleted.")
            elif choice=="4":
                table("Products",list(store.products.values()),PRODUCT_FIELDS); supplier=ask("Supplier ID: "); lines=[]
                while True:
                    pid=ask("Product ID (blank to finish): ")
                    if not pid: break
                    lines.append((pid,int(ask("Quantity: ")),ask("Unit cost: ")))
                result=store.purchase(supplier,lines); print(f"Purchase {result['id']} recorded: ${result['total']}")
            elif choice=="5":
                print("1 Create bill  2 Cancel bill  3 Return item"); op=ask("Choice: ")
                if op=="1":
                    table("Saleable products",[p for p in store.products.values() if not p.get("expiry") or p["expiry"]>=date.today().isoformat()],PRODUCT_FIELDS); customer=ask("Customer ID: "); lines=[]
                    while True:
                        pid=ask("Product ID (blank to finish): ")
                        if not pid: break
                        lines.append((pid,int(ask("Quantity: "))))
                    bill=store.sale(customer,lines); print(f"Bill {bill['id']} | subtotal ${bill['subtotal']} | discount ${bill['discount']} | tax ${bill['tax']} | TOTAL ${bill['total']}")
                elif op=="2": store.cancel(ask("Bill ID: ")); print("Bill cancelled and stock restored.")
                elif op=="3": store.process_return(ask("Bill ID: "),ask("Product ID: "),int(ask("Quantity: ")),ask("Approve return? (yes/no): ").lower()=="yes"); print("Return approved and stock restored.")
            elif choice=="6":
                print("1 Current stock  2 Low stock  3 Near expiry  4 Movements  5 Inventory value"); op=ask("Choice: ")
                if op=="1": table("Stock",list(store.products.values()),PRODUCT_FIELDS)
                elif op=="2": table("Low stock",store.low_stock(),PRODUCT_FIELDS)
                elif op=="3": table("Near expiry",store.near_expiry(),PRODUCT_FIELDS)
                elif op=="4": table("Stock movements",store.movements,["date","product_id","type","quantity","reference"])
                elif op=="5": print("Inventory value: $",sum((Decimal(p["price"])*int(p["quantity"]) for p in store.products.values()),Decimal(0)))
            elif choice in ("7","8","9"):
                completed=[s for s in store.sales if s["status"]=="completed"]
                if choice=="7":
                    sold={p["id"]:0 for p in store.products.values()}
                    for s in completed:
                        for i in s["items"]: sold[i["product_id"]]+=i["quantity"]
                    print("1 Overview  2 Supplier rankings  3 Customer analytics  4 Category analytics  5 Daily sales  6 Weekly sales  7 Monthly sales"); sub=ask("Choice: ")
                    if sub=="2": table("Supplier purchase rankings",store.supplier_analytics(),["supplier_id","supplier","purchase_count","products_supplied","purchase_value"])
                    elif sub=="3":
                        cid=ask("Customer ID (blank for all): "); table("Customer analytics",store.customer_analytics(cid or None),["customer_id","customer","total_bills","total_spending","average_bill_value","most_purchased_products"])
                        if cid:
                            history=[s for s in store.sales if s.get("customer_id")==cid]; table("Customer billing history",history,["id","date","subtotal","discount","total","status"])
                    elif sub=="4":
                        cats=store.category_analytics(); table("Category analytics",cats,["category","revenue","quantity_sold","inventory_value","stock_units"])
                        if cats and max(c["revenue"] for c in cats)>0: print("Highest revenue category:",max(cats,key=lambda r:r["revenue"])["category"])
                        else: print("Highest revenue category: no recorded sales")
                    elif sub in ("5","6","7"):
                        period={"5":"daily","6":"weekly","7":"monthly"}[sub]; table(period.title()+" sales",store.time_reports(period),["period","bills","gross_sales","discounts","net_sales","average_bill_value"])
                    else:
                        print(f"Completed bills: {len(completed)} | Net sales after returns: ${store.revenue():.2f} | Purchase expenditure: ${store.purchase_expenditure():.2f} | Estimated gross margin: ${store.gross_margin():.2f} | Average bill: ${store.revenue()/len(completed):.2f}" if completed else f"Completed bills: 0 | Net sales: ${store.revenue():.2f}")
                    table("Top sellers",[dict(product_id=k,units=v) for k,v in sorted(sold.items(),key=lambda x:-x[1])[:3]],["product_id","units"])
                elif choice=="8":
                    names=["products","suppliers","customers","low_stock","near_expiry","categories","monthly_sales"]
                    print("Report export: "+", ".join(f"{i+1} {n}" for i,n in enumerate(names)))
                    index=int(ask("Export choice: "))-1; path=store.export_report(names[index]); print("CSV exported:",path)
                else:
                    print(f"Products {len(store.products)} | Suppliers {len(store.suppliers)} | Customers {len(store.customers)} | Low stock {len(store.low_stock())} | Near expiry {len(store.near_expiry())} | Bills {len(store.sales)} | Sales ${store.revenue():.2f}")
            else: print("Choose a menu number.")
        except (ValueError, KeyError, InvalidOperation if False else ValueError) as exc: print(f"Error: {exc}")
        except Exception as exc: print(f"Could not complete operation: {exc}")
if __name__=="__main__": run()
