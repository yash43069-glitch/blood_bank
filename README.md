# BloodBank Analytics Web App

A Streamlit web application connected to your existing MySQL blood bank database.

## Features included
- Dashboard overview and record-count KPIs
- Automatic discovery of your database tables
- Inventory table view and basic blood-group quantity chart when recognizable columns exist
- Donor and donation data views, plus monthly donation trend when a date column is present
- Hospital and request views, plus request-status chart when a status column exists
- Data Explorer with column types, text filtering and CSV export
- Read-only database access (the app does not insert, update or delete records)

## Setup (Windows / VS Code)

1. Extract the ZIP and open `BloodBankAnalytics_WebApp` in VS Code.
2. Ensure your MySQL Server is running and your database exists.
3. Create a virtual environment:

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

4. Install packages:

   ```bash
   pip install -r requirements.txt
   ```

5. Copy `.env.example` to `.env` and enter your actual MySQL credentials:

   ```env
   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=your_actual_password
   DB_NAME=BloodBankDB
   ```

   Make sure the filename is `.env`, not `.env.txt`. If your MySQL account has no password, leave `DB_PASSWORD=` blank only if that is how your local MySQL account is configured. Never share `.env` or commit it to GitHub.

6. Start the web app:

   ```bash
   streamlit run app.py
   ```

7. Open the local URL Streamlit prints (usually http://localhost:8501).

## Important schema note

The app discovers tables dynamically and uses cautious column-name matching for a few charts. It does not assume your exact column names or fabricate metrics. To build accurate compatibility, expiry, stock-alert and demand analysis, provide the `SHOW CREATE TABLE` output (or column lists) for all seven tables. Use fictional/test records when sharing schema examples; avoid sharing identifiable donor or patient data.

## Data safety

This starter app uses read-only SELECT operations. It displays data from your database, so do not expose it publicly or use real patient/donor personal data in a public demo. Use anonymized or synthetic data for portfolio screenshots.
