import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import app  # noqa: E402

ORDER = {"id": "ORD-1002", "customer": "C-2", "total": 136.5,     # ksztalt app-orders getOrder
         "items": [{"sku": "SKU-7", "qty": 1, "price": 120.0}, {"sku": "SKU-9", "qty": 3, "price": 5.5}]}


class AppTest(unittest.TestCase):
    def test_version(self):
        self.assertRegex(app.version(), r"^\d+\.\d+$")

    def test_get_invoice_pdf(self):
        inv = app.get_invoice_pdf(ORDER)
        self.assertEqual((inv["number"], inv["contentType"], inv["gross"]), ("FV/1002", "application/pdf", 167.9))
        self.assertIn(b"Brutto 167.90", inv["content"])


    def test_create_proforma(self):
        pf = app.create_proforma({**ORDER, "id": "ORD-1003"}, issued="2027-03-01")
        self.assertEqual((pf["number"], pf["gross"], pf["dueDate"]), ("PF/1003", 167.9, "2027-03-08"))


if __name__ == "__main__":
    unittest.main()
