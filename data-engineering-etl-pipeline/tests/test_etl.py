import unittest
import pandas as pd
from src.etl import transform

class TestETLTransform(unittest.TestCase):
    def test_rejects_invalid_and_removes_duplicate_lines(self):
        rows = [
            ["A1","2025-01-01","C1","Customer","South","P1","Item","Office",2,10],
            ["A1","2025-01-01","C1","Customer","South","P1","Item","Office",2,10],
            ["A2","2025-01-02","C2","Customer 2","West","P2","Item 2","Tech",0,20],
        ]
        columns = ["order_id","order_date","customer_id","customer_name","region",
                   "product_id","product_name","category","quantity","unit_price"]
        clean, rejected, quality = transform(pd.DataFrame(rows, columns=columns))
        self.assertEqual(len(clean), 1)
        self.assertEqual(len(rejected), 1)
        self.assertEqual(quality["duplicate_rows_removed"], 1)
        self.assertEqual(float(clean.iloc[0]["revenue"]), 20.0)

if __name__ == "__main__":
    unittest.main()
