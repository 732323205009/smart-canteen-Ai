import math
import pandas as pd

def recommend_quantity(forecast, history, weather, event):
    adjusted = float(forecast)
    reasons = [f"Base forecast: {forecast:.1f} units."]
    if event:
        adjusted *= 1.10
        reasons.append("Event uplift of 10% applied as a configurable planning assumption.")
    if weather == "Rain":
        adjusted *= .95
        reasons.append("Rain adjustment of -5% applied as a planning assumption.")
    elif weather == "Hot":
        adjusted *= 1.03
        reasons.append("Hot-weather adjustment of +3% applied as a planning assumption.")
    recent_median = float(history.units_sold.tail(7).median())
    cap = max(0, int(math.ceil(max(recent_median*1.5, adjusted*1.35))))
    qty = min(cap, max(0,int(math.ceil(adjusted))))
    reasons.append(f"Preparation cap derived from recent sales/forecast: {cap} units.")
    reasons.append("Manager should review and may override this recommendation.")
    return {"recommended":qty,"safe_cap":cap,"reasons":reasons}

def simulate_policies(forecast, chosen, unit_cost, penalty, safe_cap):
    demand = max(0,float(forecast))
    policies = [("Lean (90% forecast)",round(demand*.9)),("Balanced (forecast)",round(demand)),("Manager plan",chosen)]
    result=[]
    for name, prep in policies:
        prep=min(int(safe_cap),max(0,int(prep)))
        surplus=max(0,prep-demand); shortage=max(0,demand-prep)
        waste=surplus*float(unit_cost); lost=shortage*float(penalty)
        result.append({"policy":name,"prepared_units":prep,"estimated_surplus_units":round(surplus,1),
                       "estimated_shortage_units":round(shortage,1),"estimated_waste_cost":round(waste,2),
                       "estimated_lost_sales_cost":round(lost,2),"estimated_total_cost":round(waste+lost,2)})
    return pd.DataFrame(result)
