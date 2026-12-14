import sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.data_utils import load_data, validate_data
from src.planner import simulate_policies, recommend_quantity

class ProjectTests(unittest.TestCase):
    def test_demo_data_reconciles(self):
        df=load_data(ROOT/"data"/"canteen_daily.csv")
        self.assertEqual(validate_data(df),[])
    def test_three_cost_policies(self):
        out=simulate_policies(100,95,20,30,200)
        self.assertEqual(len(out),3)
        self.assertTrue((out.estimated_total_cost>=0).all())
    def test_recommendation_nonnegative(self):
        df=load_data(ROOT/"data"/"canteen_daily.csv")
        hist=df[(df.item_id=="IDLI")&(df.meal_slot=="Breakfast")]
        self.assertGreaterEqual(recommend_quantity(100,hist,"Normal",False)["recommended"],0)

if __name__=="__main__":
    unittest.main()
