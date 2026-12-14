CREATE TABLE IF NOT EXISTS planning_decisions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    service_date TEXT NOT NULL,
    item_id TEXT NOT NULL,
    meal_slot TEXT NOT NULL,
    forecast_units REAL NOT NULL,
    recommended_units INTEGER NOT NULL,
    manager_quantity INTEGER NOT NULL,
    weather TEXT NOT NULL,
    event_flag INTEGER NOT NULL,
    day_type TEXT NOT NULL,
    model_method TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
