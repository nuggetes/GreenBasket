import tempfile
import unittest
import csv
from decimal import Decimal
from datetime import date, timedelta
from storage import Storage
from services import Store

class GreenBasketTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.store=Store(Storage(self.tmp.name))
        self.store.add("suppliers",dict(id="S1",name="Farm",contact="1",address="Road",categories="Produce"))
        self.store.add("customers",dict(id="C1",name="Member",contact="2",membership="gold"))
        self.store.add("products",dict(id="A1",name="Apple",category="Fruit",unit="kg",price="2.00",quantity="5",reorder="1",expiry=(date.today()+timedelta(days=30)).isoformat(),supplier_id="S1"))
    def tearDown(self): self.tmp.cleanup()
    def test_duplicate_and_update(self):
        with self.assertRaises(ValueError): self.store.add("products",dict(id="A1"))
        self.store.update("products","A1",{"price":"3.00"}); self.assertEqual(self.store.products["A1"]["price"],"3.00")
    def test_purchase_sale_and_return(self):
        self.store.purchase("S1",[("A1",2,"1.00")]); self.assertEqual(self.store.products["A1"]["quantity"],"7")
        bill=self.store.sale("C1",[("A1",2)]); self.assertEqual(self.store.products["A1"]["quantity"],"5")
        self.store.process_return(bill["id"],"A1",2,True); self.assertEqual(self.store.products["A1"]["quantity"],"7")
        with self.assertRaises(ValueError): self.store.process_return(bill["id"],"A1",2,True)
    def test_reject_insufficient_and_expired(self):
        with self.assertRaises(ValueError): self.store.sale("C1",[("A1",99)])
        self.store.products["A1"]["expiry"]=(date.today()-timedelta(days=1)).isoformat()
        with self.assertRaises(ValueError): self.store.sale("C1",[("A1",1)])
    def test_cancel_excluded_and_persistence(self):
        bill=self.store.sale("C1",[("A1",1)]); self.store.cancel(bill["id"]); self.assertEqual(self.store.revenue(),0)
        loaded=Store(Storage(self.tmp.name)); self.assertEqual(loaded.sales[0]["status"],"cancelled")
    def test_dependencies_prevent_delete(self):
        self.store.purchase("S1",[("A1",1,"1")])
        with self.assertRaises(ValueError): self.store.delete("products","A1")

    def test_analytics_and_reports(self):
        self.store.purchase("S1",[("A1",4,"1.00")])
        bill=self.store.sale("C1",[("A1",2)])
        self.assertEqual(self.store.supplier_analytics()[0]["purchase_value"],4)
        customer=self.store.customer_analytics("C1")[0]
        self.assertEqual(customer["total_bills"],1); self.assertIn("Apple",customer["most_purchased_products"])
        category=self.store.category_analytics()[0]
        self.assertEqual(category["quantity_sold"],2); self.assertEqual(category["inventory_value"],7)
        for period in ("daily","weekly","monthly"):
            rows=self.store.time_reports(period); self.assertEqual(rows[0]["bills"],1); self.assertEqual(rows[0]["gross_sales"],4)
        for report in ("products","suppliers","customers","low_stock","near_expiry","categories","monthly_sales"):
            path=self.store.export_report(report,self.tmp.name+"/exports")
            with open(path,encoding="utf-8") as f: self.assertTrue(list(csv.reader(f)))
        self.assertEqual(self.store.product_report()[0]["units_sold"],2)

    def test_return_and_cancel_adjust_revenue_and_empty_analytics(self):
        self.assertEqual(self.store.time_reports("daily"),[])
        self.assertEqual(self.store.customer_analytics("C1")[0]["average_bill_value"],0)
        bill=self.store.sale("C1",[("A1",2)]); original=self.store.revenue()
        self.store.process_return(bill["id"],"A1",2,True)
        self.assertEqual(self.store.revenue(),original-Decimal("3.91"))
        self.assertEqual(self.store.product_report()[0]["units_sold"],0)
        other=self.store.sale("C1",[("A1",1)]); self.store.cancel(other["id"])
        self.assertEqual(self.store.revenue(),original-Decimal("3.91"))

if __name__=="__main__": unittest.main()
