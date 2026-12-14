import sqlite3
from pathlib import Path
import pandas as pd

def connect(path):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    con=sqlite3.connect(path)
    schema=Path(__file__).resolve().parents[1]/"database"/"schema.sql"
    con.executescript(schema.read_text(encoding="utf-8"))
    return con

def save_plan(path, plan):
    con=connect(path)
    con.execute("""INSERT INTO planning_decisions
    (service_date,item_id,meal_slot,forecast_units,recommended_units,manager_quantity,weather,event_flag,day_type,model_method)
    VALUES (?,?,?,?,?,?,?,?,?,?)""",
    tuple(plan[k] for k in ["service_date","item_id","meal_slot","forecast_units","recommended_units",
                            "manager_quantity","weather","event_flag","day_type","model_method"]))
    con.commit(); con.close()

def recent_plans(path):
    con=connect(path)
    df=pd.read_sql_query("SELECT * FROM planning_decisions ORDER BY id DESC LIMIT 30",con)
    con.close()
    return df
