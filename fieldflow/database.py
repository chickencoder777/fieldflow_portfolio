import sqlite3
from pathlib import Path
from contextlib import contextmanager
from hashlib import pbkdf2_hmac

DB_PATH = Path(__file__).resolve().parent.parent / "fieldflow.db"
SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,username TEXT UNIQUE,full_name TEXT,role TEXT,password_hash TEXT,active INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS customers(id INTEGER PRIMARY KEY,name TEXT,contact TEXT,email TEXT);
CREATE TABLE IF NOT EXISTS sites(id INTEGER PRIMARY KEY,customer_id INTEGER REFERENCES customers(id),name TEXT,address TEXT,region TEXT);
CREATE TABLE IF NOT EXISTS assets(id INTEGER PRIMARY KEY,site_id INTEGER REFERENCES sites(id),asset_tag TEXT UNIQUE,name TEXT,category TEXT,status TEXT,last_service TEXT);
CREATE TABLE IF NOT EXISTS work_orders(id INTEGER PRIMARY KEY,title TEXT,description TEXT,site_id INTEGER REFERENCES sites(id),asset_id INTEGER REFERENCES assets(id),assigned_to INTEGER REFERENCES users(id),priority TEXT,status TEXT DEFAULT 'Open',source TEXT DEFAULT 'Manual',created_at TEXT DEFAULT CURRENT_TIMESTAMP,due_date TEXT);
CREATE TABLE IF NOT EXISTS inspections(id INTEGER PRIMARY KEY,asset_id INTEGER REFERENCES assets(id),inspector_id INTEGER REFERENCES users(id),result TEXT,notes TEXT,corrective_work_order_id INTEGER REFERENCES work_orders(id),created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS activity(id INTEGER PRIMARY KEY,message TEXT,created_at TEXT DEFAULT CURRENT_TIMESTAMP);
"""


def pw_hash(p):
    return pbkdf2_hmac("sha256", p.encode(), b"fieldflow-demo-salt", 180000).hex()


@contextmanager
def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    try:
        yield c
        c.commit()
    finally:
        c.close()


def init_db():
    with connect() as c:
        c.executescript(SCHEMA)
        if c.execute("SELECT COUNT(*) FROM users").fetchone()[0]:
            return
        for u, n, r in [
            ("admin", "Alex Morgan", "admin"),
            ("manager", "Morgan Lee", "manager"),
            ("tech", "Taylor Chen", "technician"),
            ("inspector", "Riley Patel", "inspector"),
        ]:
            c.execute(
                "INSERT INTO users(username,full_name,role,password_hash) VALUES(?,?,?,?)",
                (u, n, r, pw_hash("FieldFlow123!")),
            )
        c.executemany(
            "INSERT INTO customers(name,contact,email) VALUES(?,?,?)",
            [
                ("Northstar Foods", "Jamie Wilson", "jamie@northstar.example"),
                ("Cedar Ridge Properties", "Sam Rivera", "sam@cedarridge.example"),
                ("Westline Logistics", "Avery Brooks", "avery@westline.example"),
            ],
        )
        c.executemany(
            "INSERT INTO sites(customer_id,name,address,region) VALUES(?,?,?,?)",
            [
                (1, "Northstar - Plant 1", "100 Mill Road, Guelph, ON", "Southwest"),
                (2, "Cedar Ridge - Tower A", "22 King Street, Toronto, ON", "GTA"),
                (
                    3,
                    "Westline - Distribution Hub",
                    "8 Rail Avenue, Kitchener, ON",
                    "Southwest",
                ),
            ],
        )
        c.executemany(
            "INSERT INTO assets(site_id,asset_tag,name,category,status,last_service) VALUES(?,?,?,?,?,?)",
            [
                (
                    1,
                    "NS-PMP-014",
                    "Transfer Pump 14",
                    "Pumping",
                    "Operational",
                    "2026-10-15",
                ),
                (
                    1,
                    "NS-HVAC-003",
                    "Roof HVAC Unit",
                    "HVAC",
                    "Needs Service",
                    "2026-09-02",
                ),
                (
                    2,
                    "CR-LFT-002",
                    "Passenger Lift 2",
                    "Lifting",
                    "Operational",
                    "2026-11-21",
                ),
                (
                    3,
                    "WL-DOOR-008",
                    "Loading Door 8",
                    "Access",
                    "Operational",
                    "2026-11-02",
                ),
            ],
        )
        c.executemany(
            "INSERT INTO work_orders(title,description,site_id,asset_id,assigned_to,priority,status,due_date) VALUES(?,?,?,?,?,?,?,?)",
            [
                (
                    "Investigate pump vibration",
                    "Intermittent vibration reported during second shift.",
                    1,
                    1,
                    3,
                    "High",
                    "Open",
                    "2026-12-20",
                ),
                (
                    "Replace HVAC filter",
                    "Scheduled preventive maintenance.",
                    1,
                    2,
                    3,
                    "Medium",
                    "In Progress",
                    "2026-12-18",
                ),
                (
                    "Lift monthly check",
                    "Verify door sensors and emergency phone.",
                    2,
                    3,
                    3,
                    "Low",
                    "Completed",
                    "2026-12-10",
                ),
                (
                    "Inspect loading door",
                    "Door occasionally stops before fully closing.",
                    3,
                    4,
                    3,
                    "High",
                    "Open",
                    "2026-12-22",
                ),
            ],
        )
        c.execute(
            "INSERT INTO activity(message) VALUES('Demo environment initialized')"
        )
