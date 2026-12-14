import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

NUM = ["weekday","month","event_flag"]
CAT = ["meal_slot","day_type","weather"]

def build_model():
    prep = ColumnTransformer([
        ("numeric", SimpleImputer(strategy="median"), NUM),
        ("category", Pipeline([("fill",SimpleImputer(strategy="most_frequent")),
                               ("encode",OneHotEncoder(handle_unknown="ignore"))]), CAT)
    ])
    return Pipeline([("prep",prep),("rf",RandomForestRegressor(
        n_estimators=160, max_depth=8, min_samples_leaf=2, random_state=42, n_jobs=-1))])

def train_forecaster(df, item, meal):
    rows = df[(df.item_id.astype(str)==str(item)) & (df.meal_slot==meal)].copy()
    rows = rows[rows.stockout_flag.astype(int)==0].sort_values("service_date")
    if len(rows) < 10:
        class MedianBaseline:
            def predict(self, X):
                return np.array([float(rows.units_sold.tail(7).median())])
        return MedianBaseline(), "7-observation median fallback (limited data)", {"mae": 0.0}
    rows["weekday"] = rows.service_date.dt.weekday
    rows["month"] = rows.service_date.dt.month
    X, y = rows[NUM+CAT], rows.units_sold.astype(float)
    cut = max(1, int(len(rows)*0.8))
    model = build_model()
    model.fit(X.iloc[:cut], y.iloc[:cut])
    mae = float(mean_absolute_error(y.iloc[cut:], model.predict(X.iloc[cut:]))) if cut < len(rows) else 0.0
    model.fit(X, y)
    return model, "Random Forest regression", {"mae":mae}

def predict_item(model, history, date, meal, weather, event, day_type):
    date = pd.Timestamp(date)
    x = pd.DataFrame([{"weekday":date.weekday(),"month":date.month,"event_flag":int(event),
                       "meal_slot":meal,"day_type":day_type,"weather":weather}])
    value = max(0.0, float(model.predict(x)[0]))
    spread = max(3.0, float(history.units_sold.std(ddof=0)) if len(history)>1 else value*.15)
    return value, max(0.0,value-1.28*spread), value+1.28*spread
