# Smart Canteen AI — VS Code project

**Project:** Smart Canteen Food Waste Planner (Cybernaut ML-05)  
**Purpose:** forecast next-service menu-item demand and recommend preparation quantities while comparing waste and stock-out costs.

## Folder contents and languages

- `app.py`, `src/*.py`: Python application, data validation, forecasting, planning, SQLite access.
- `database/schema.sql`: SQL schema for saved manager decisions.
- `assets/css/style.css`: optional CSS styling reference; Streamlit renders the UI.
- `data/canteen_daily.csv`: 630 synthetic demonstration records.
- `tests/test_project.py`: basic automated tests.
- JavaScript is not a separately authored project module; Plotly/Streamlit handle browser-side rendering.

## Windows setup

1. Install **Python 3.10–3.12 (64-bit)** and **Visual Studio Code**.
2. Download and extract the ZIP.
3. VS Code → File → Open Folder → select the extracted `Smart_Canteen_AI_Complete` folder (not an individual file).
4. VS Code → Terminal → New Terminal.
5. Run these commands one at a time:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

If PowerShell refuses activation, use Command Prompt terminal and run:
```bat
.venv\Scripts\activate.bat
```
Then continue with `python -m pip install --upgrade pip`, `pip install -r requirements.txt`, and `streamlit run app.py`.

**Simplest option:** double-click `run_windows.bat` from File Explorer. It creates the environment, installs dependencies and starts the app. Internet is required for first-time package installation.

## Tests

After installing dependencies:
```powershell
python -m unittest discover -s tests -v
```

## How this maps to the Cybernaut SRS

- FR-01: validates prepared = sold + leftovers when no other disposal is recorded.
- FR-02: uses a date/meal/item demand model; Random Forest when sufficient eligible history exists, otherwise a 7-observation median fallback.
- FR-03: excludes stock-out-censored rows from direct target training and applies a transparent preparation cap.
- FR-04: compares lean, balanced and manager-plan policies using waste cost and lost-sales penalty.
- FR-05: shows a demand uncertainty range and allows manager override.
- NFR-01: the app does not make food-safety decisions; the manager sets the preparation cap.
- NFR-02: cost assumptions are visible and editable in the dashboard.
- NFR-03: user can select day type and adjust for unusual calendar conditions.

## Important limitations

The supplied data is synthetic and only suitable for demonstrating the software. It is not evidence of real canteen demand or model accuracy. Replace it with mentor-approved data, keep raw records and source/licensing details, then repeat validation. Weather/event adjustments are explicit assumptions, not causal estimates. The uncertainty band is a simple historical spread, not a calibrated statistical prediction interval.

This is a runnable prototype, not a guarantee of zero errors on every computer. Compatibility, internet access, permissions and Python installation can affect setup.
