import pandas as pd

ITEM_NAMES = {"IDLI":"Idli","DOSA":"Dosa","MEALS":"Meals","PONGAL":"Pongal","POORI":"Poori"}
REQUIRED = ["service_date","meal_slot","item_id","units_prepared","units_sold","leftover_units",
            "price_band","event_flag","day_type","stockout_flag","unit_cost","weather"]

def load_data(path):
    df = pd.read_csv(path, parse_dates=["service_date"])
    return df

def validate_data(df):
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        return ["Missing columns: " + ", ".join(missing)]
    if df.empty:
        return ["Dataset is empty."]
    nums = ["units_prepared","units_sold","leftover_units","event_flag","stockout_flag","unit_cost"]
    for col in nums:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        if df[col].isna().any():
            return [f"Column {col} contains missing or non-numeric values."]
    if (df[["units_prepared","units_sold","leftover_units"]] < 0).any().any():
        return ["Unit quantities cannot be negative."]
    other = df["other_disposal_units"] if "other_disposal_units" in df else 0
    mismatch = (df.units_prepared != df.units_sold + df.leftover_units + other)
    if mismatch.any():
        return [f"Inventory reconciliation failed in {int(mismatch.sum())} row(s)."]
    return []
