# PTWTW Part Monitoring

Multi-user web app for PTW Taiwan to track:

- **Stock / Parts for Sale** -- consolidated stock (replaces the "TW stock" /
  "Hitachi Jig" / "Copy of KLA stock" sheets)
- **Repair Tracking** -- customer repair/exchange jobs in and out (replaces
  the "Repair Tracking List" and "Hitachi Parts In & Out" sheets)
- **Inventory Components** -- the electronic component cabinet/drawer catalog
  (replaces "Inventory_components.xlsx")

Everyone with an account can log in from their own PC on the LAN and add/edit
records in all three sections. It's a normal server + browser app: one
computer runs the server, everyone else just opens a URL.

## 1. Install (on the server PC, 192.168.213.33)

Requires Python 3.10+ (`python --version` to check; install from
python.org if missing, checking "Add python.exe to PATH" during setup).

1. Copy this whole folder onto that PC.
2. Double-click `run_server.bat`. First run creates a virtual environment
   and installs dependencies (needs internet access once, for pip) -- this
   takes a minute. It then starts the server and leaves the window open.
3. Leave that window running. Closing it stops the server for everyone.

To have it start automatically with Windows, create a shortcut to
`run_server.bat` in `shell:startup` (Win+R -> `shell:startup`).

## 2. Log in

From any PC on the same network, browse to:

    http://192.168.213.33:8080

Default account on first run:

- Username: `admin`
- Password: `changeme123`

**Log in as admin and change this password immediately** (via the
"Change your password" box on the dashboard), then use **Users** in the top
nav to create one account per person. Everyone can edit all three sections;
the "Admin" checkbox on a user only controls whether they can also manage
user accounts.

## 3. Bring in the existing spreadsheet data (optional, one-time)

To migrate the current data instead of starting empty, run once from the
server PC (with the venv active -- `run_server.bat` sets one up):

```bash
python import_excel.py "Parts Stock List JT-PTW TW.xlsx" "01_Repair Tracking List_2026.xlsx" "Inventory_components.xlsx"
```

This is a best-effort import of hand-maintained spreadsheets that mix
conventions across sheets -- **review the imported records in the app
afterwards**, especially Inventory Components (the source sheet is a
freeform cabinet/drawer grid, not a normal table). See the comments at the
top of `import_excel.py` for exactly what gets mapped from where.

Don't re-run it against the same database -- it doesn't de-duplicate. To
start over, stop the server and delete `instance/ptwtw.db`, then re-run.

## 4. Backups

Everything lives in one file: `instance/ptwtw.db`. Back this up regularly
(copy it to OneDrive/USB) -- there's no separate backup built in yet.

## Notes on what's *not* included

- No HTTPS/TLS -- fine for a trusted internal LAN, not for exposing this
  port to the internet.
- No per-field audit history -- each record only remembers who last edited
  it and when (`Updated` column), not a full change log.
- No email/notifications for repair due dates -- flagged as a possible
  follow-up, not built.

## Local development

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

Then open http://localhost:8080 (debug mode is on in `run.py`; use
`serve.py` for anything resembling production).
