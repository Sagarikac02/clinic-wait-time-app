# Clinic Wait Time – Version 1

A small local prototype using Python's standard library and SQLite. No third-party packages are required.

## Run
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Run: `python app.py`
4. Open `http://127.0.0.1:8000` in a browser.
5. Use the Staff demo controls to set clinic open/closed, queue count, and average minutes per patient.

## Run tests
`python -m unittest -v`

## Important limitations
- This is a learning/demo prototype, not a production healthcare system.
- The staff update endpoint has no login or authentication. Keep it on your own computer; do not expose it publicly.
- The wait estimate is a simple calculation: patients waiting × average minutes per patient. Real clinics need a better estimate based on service rates, appointment types, triage, and changing queue conditions.
- It does not store patient names or medical details.
- Clinic staff—not this software—must manage medical urgency and patient priority.
- Before real deployment, add authentication, HTTPS, access controls, audit logs, robust monitoring, backups, accessibility testing, and a clinically appropriate queue model.
