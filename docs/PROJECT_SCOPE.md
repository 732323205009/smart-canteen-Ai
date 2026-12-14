# Project scope and module map

1. Demand forecast: item/meal-level prediction using date, weekday, month, event, day type and weather inputs.
2. Waste monitoring: prepared/sold/leftover reconciliation and trend visualization.
3. Weather/event adjustment: transparent planning assumptions entered by the manager.
4. Stock-out censoring: flagged stock-out rows excluded from model fitting to avoid treating censored sales as true demand.
5. Cost simulator: compares three preparation policies using unit cost and shortage penalty.
6. Explainability and override: recommendation reasons, demand range and manager-selected quantity.
7. Persistence: SQLite saves planning decisions locally.

Excluded: automatic food-safety judgement, automatic purchasing, live weather API, live college calendar integration.
