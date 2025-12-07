# Simple URL Shortener (Python + Flask)

## Project contents
- app.py : main Flask application
- templates/ : Jinja2 HTML templates (layout, index, 404, stats)
- urls.db : created on first run (SQLite DB)
- requirements.txt

## Setup & Run (local)
1. Create a virtualenv (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate   # on Windows use venv\Scripts\activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the app:
   ```bash
   python app.py
   ```
   Then open http://127.0.0.1:5000 in your browser.
4. To view stats for a short code visit `/stats/<code>`

## Notes & improvements
- This is a minimal demonstration. Production-ready improvements: better URL validation, user accounts, custom aliases, rate-limiting, and persistent DB like PostgreSQL.
- Change `app.secret_key` before deploying.
