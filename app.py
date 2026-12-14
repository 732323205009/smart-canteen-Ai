from pathlib import Path
import datetime
import streamlit as st
import pandas as pd
import plotly.express as px

from src.data_utils import load_data, validate_data, ITEM_NAMES
from src.forecasting import train_forecaster, predict_item
from src.planner import recommend_quantity, simulate_policies
from src.database import save_plan, recent_plans

ROOT = Path(__file__).parent
st.set_page_config(page_title="Smart Canteen AI", page_icon="🍽️", layout="wide")
st.markdown('<div class="hero"><div class="eyebrow">ML-05 · DEMAND FORECAST + DECISION ANALYTICS</div><h1>Smart Canteen AI</h1><p>Forecast demand. Plan preparation. Reduce avoidable food waste.</p></div>', unsafe_allow_html=True)
st.caption("Student prototype • Synthetic demo data • Manager decision-support (not an automated food-safety system)")

@st.cache_data
def get_data():
    return load_data(ROOT / "data" / "canteen_daily.csv")

try:
    df = get_data()
    issues = validate_data(df)
except Exception as e:
    st.error(f"Unable to load project data: {e}")
    st.stop()
if issues:
    st.error("Dataset validation needs attention:\n\n" + "\n".join(issues))
    st.stop()

st.sidebar.header("Tomorrow's planning")
items = sorted(df.item_id.astype(str).unique())
item = st.sidebar.selectbox("Menu item", items, format_func=lambda x: ITEM_NAMES.get(x, x))
meal = st.sidebar.selectbox("Meal slot", ["Breakfast", "Lunch", "Dinner"])
target_date = st.sidebar.date_input("Service date", datetime.date.today() + datetime.timedelta(days=1))
weather = st.sidebar.selectbox("Expected weather", ["Normal", "Rain", "Hot"])
event = st.sidebar.checkbox("College event / special programme")
day_type = st.sidebar.selectbox("Day type", ["Weekday", "Weekend", "Exam day", "Holiday"])
override = st.sidebar.number_input("Manager override (0 = accept recommendation)", min_value=0, max_value=10000, value=0, step=5)

total_days = df.service_date.nunique()
total_items = df.item_id.nunique()
a,b,c,d = st.columns(4)
a.metric("Historical service days", total_days)
b.metric("Menu items", total_items)
c.metric("Units sold", f"{int(df.units_sold.sum()):,}")
d.metric("Leftover units", f"{int(df.leftover_units.sum()):,}")

hist = df[(df.item_id.astype(str)==item) & (df.meal_slot==meal)].sort_values("service_date")
if hist.empty:
    st.warning("There is no history for this menu item and meal slot.")
    st.stop()

model, method, metrics = train_forecaster(df, item, meal)
forecast, low, high = predict_item(model, hist, target_date, meal, weather, event, day_type)
plan = recommend_quantity(forecast, hist, weather, event)
quantity = int(override) if override > 0 else plan["recommended"]

st.header("1 · Demand forecast and preparation recommendation")
x1,x2,x3,x4 = st.columns(4)
x1.metric("Predicted demand", f"{forecast:.0f} units")
x2.metric("Recommended preparation", f"{plan['recommended']} units")
x3.metric("Uncertainty range", f"{low:.0f}–{high:.0f}")
x4.metric("Final planning quantity", f"{quantity} units")
st.caption(f"Model: {method} · Time-ordered holdout MAE: {metrics['mae']:.2f} units")
with st.expander("Why did the system recommend this quantity?", expanded=True):
    for reason in plan["reasons"]:
        st.write("• " + reason)
if override:
    st.warning(f"Manager override is active: {quantity} units. The model recommendation remains {plan['recommended']} units.")

st.header("2 · Historical sales and waste")
recent = hist.tail(35)
fig = px.line(recent, x="service_date", y=["units_sold","leftover_units"], markers=True,
              labels={"value":"Units","service_date":"Service date","variable":"Measure"},
              title=f"{ITEM_NAMES.get(item,item)} · {meal}")
st.plotly_chart(fig, use_container_width=True)

st.header("3 · Stock-out and inventory checks")
stockouts = int(df.stockout_flag.astype(int).sum())
s1,s2 = st.columns(2)
s1.metric("Recorded stock-out observations", stockouts)
s2.metric("Rows with stock-out censoring", f"{stockouts} / {len(df)}")
st.info("When an item sells out, observed sales can be lower than true demand. Those censored rows are excluded from the model's direct sales-target training.")
latest = df.sort_values("service_date").iloc[-1]
st.success("Latest inventory reconciliation passed." if latest.units_prepared == latest.units_sold + latest.leftover_units else "Latest inventory reconciliation requires review.")

st.header("4 · Waste versus lost-sales cost simulator")
unit_cost = float(hist.unit_cost.median())
penalty = st.slider("Shortage penalty per missing unit (₹)", 0, 250, 35, 5)
safe_cap = st.slider("Manager-approved maximum preparation quantity", 10, 500, 250, 5)
sim = simulate_policies(forecast, quantity, unit_cost, penalty, safe_cap)
st.dataframe(sim, use_container_width=True, hide_index=True)
fig2 = px.bar(sim, x="policy", y="estimated_total_cost", title="Estimated combined cost by policy",
              labels={"policy":"Preparation policy","estimated_total_cost":"Estimated cost (₹)"})
st.plotly_chart(fig2, use_container_width=True)

if st.button("Save this planning decision", type="primary"):
    save_plan(ROOT / "database" / "smart_canteen.db", {
        "service_date": str(target_date), "item_id": item, "meal_slot": meal,
        "forecast_units": round(forecast,2), "recommended_units": plan["recommended"],
        "manager_quantity": quantity, "weather": weather, "event_flag": int(event),
        "day_type": day_type, "model_method": method
    })
    st.success("Planning decision saved to the local SQLite database.")

with st.expander("Recent saved planning decisions"):
    plans = recent_plans(ROOT / "database" / "smart_canteen.db")
    if plans.empty:
        st.write("No saved decisions yet.")
    else:
        st.dataframe(plans, use_container_width=True, hide_index=True)

with st.expander("Dataset preview and download"):
    st.dataframe(df.tail(100), use_container_width=True)
    st.download_button("Download source CSV", df.to_csv(index=False).encode(), "canteen_daily.csv", "text/csv")

st.header("5 · Limitations and responsible use")
st.write("The included dataset is synthetic for demonstration. Replace it with mentor-approved canteen records and preserve source/licensing details. Weather/event adjustments are transparent planning assumptions, not proven causal effects. The manager must set the safe preparation cap and shortage penalty. This software does not make food-safety decisions.")
