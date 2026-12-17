from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from pydantic import BaseModel, Field
from typing import Optional
from pathlib import Path
from .database import init_db, connect, pw_hash


app = FastAPI(title="FieldFlow API", version="1.0")
app.add_middleware(
    SessionMiddleware, secret_key="local-demo-secret-change-before-deployment"
)
BASE = Path(__file__).resolve().parent
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")


@app.on_event("startup")
def startup():
    init_db()


def user(req):
    u = req.session.get("user")
    if not u:
        raise HTTPException(401, "Authentication required")
    return u


def roles(u, *allowed):
    if u["role"] not in allowed:
        raise HTTPException(403, "You do not have permission to perform this action")


def rowlist(cur):
    return [dict(x) for x in cur.fetchall()]


class Login(BaseModel):
    username: str
    password: str


class Order(BaseModel):
    title: str = Field(min_length=4, max_length=120)
    description: str = Field(min_length=5, max_length=1000)
    site_id: int
    asset_id: Optional[int] = None
    assigned_to: Optional[int] = None
    priority: str = "Medium"
    due_date: Optional[str] = None


class Status(BaseModel):
    status: str


class Inspection(BaseModel):
    asset_id: int
    result: str
    notes: str = Field(min_length=3, max_length=1000)


@app.get("/", response_class=HTMLResponse)
def home():
    return (BASE / "static/index.html").read_text()


@app.post("/api/login")
def login(b: Login, req: Request):
    with connect() as c:
        r = c.execute(
            "SELECT * FROM users WHERE username=? AND active=1", (b.username,)
        ).fetchone()
        if not r or pw_hash(b.password) != r["password_hash"]:
            raise HTTPException(401, "Invalid username or password")
        req.session["user"] = {
            "id": r["id"],
            "username": r["username"],
            "name": r["full_name"],
            "role": r["role"],
        }
        return {"user": req.session["user"]}


@app.post("/api/logout")
def logout(req: Request):
    req.session.clear()
    return {"ok": True}


@app.get("/api/me")
def me(req: Request):
    return {"user": user(req)}


@app.get("/api/dashboard")
def dashboard(req: Request):
    user(req)
    with connect() as c:
        d = {
            s.lower()
            .replace(" ", "_"): c.execute(
                "SELECT COUNT(*) FROM work_orders WHERE status=?", (s,)
            )
            .fetchone()[0]
            for s in ["Open", "In Progress", "Completed"]
        }
        d["assets"] = c.execute("SELECT COUNT(*) FROM assets").fetchone()[0]
        d["failed_inspections"] = c.execute(
            "SELECT COUNT(*) FROM inspections WHERE result='Failed'"
        ).fetchone()[0]
        return {
            "counts": d,
            "activity": rowlist(
                c.execute(
                    "SELECT message,created_at FROM activity ORDER BY id DESC LIMIT 6"
                )
            ),
        }


@app.get("/api/work-orders")
def work_orders(req: Request, mine: bool = False):
    u = user(req)
    sql = """SELECT w.*,s.name site_name,a.asset_tag,u.full_name assignee FROM work_orders w JOIN sites s ON s.id=w.site_id LEFT JOIN assets a ON a.id=w.asset_id LEFT JOIN users u ON u.id=w.assigned_to"""
    params = ()
    if mine or u["role"] == "technician":
        sql += " WHERE w.assigned_to=?"
        params = (u["id"],)
    with connect() as c:
        return rowlist(c.execute(sql + " ORDER BY w.id DESC", params))


@app.post("/api/work-orders")
def create_order(b: Order, req: Request):
    u = user(req)
    roles(u, "admin", "manager")
    if b.priority not in ["Low", "Medium", "High", "Critical"]:
        raise HTTPException(422, "Invalid priority")
    with connect() as c:
        if not c.execute("SELECT id FROM sites WHERE id=?", (b.site_id,)).fetchone():
            raise HTTPException(404, "Site not found")
        if (
            b.asset_id
            and not c.execute(
                "SELECT id FROM assets WHERE id=? AND site_id=?",
                (b.asset_id, b.site_id),
            ).fetchone()
        ):
            raise HTTPException(422, "Asset must belong to selected site")
        if (
            b.assigned_to
            and not c.execute(
                "SELECT id FROM users WHERE id=? AND role='technician' AND active=1",
                (b.assigned_to,),
            ).fetchone()
        ):
            raise HTTPException(422, "Assignee must be an active technician")
        cur = c.execute(
            "INSERT INTO work_orders(title,description,site_id,asset_id,assigned_to,priority,due_date) VALUES(?,?,?,?,?,?,?)",
            (
                b.title,
                b.description,
                b.site_id,
                b.asset_id,
                b.assigned_to,
                b.priority,
                b.due_date,
            ),
        )
        c.execute(
            "INSERT INTO activity(message) VALUES(?)",
            (f"Work order #{cur.lastrowid} created by {u['name']}",),
        )
        return {"id": cur.lastrowid, "message": "Work order created"}


@app.patch("/api/work-orders/{oid}/status")
def update_order(oid: int, b: Status, req: Request):
    u = user(req)
    if b.status not in ["Open", "In Progress", "On Hold", "Completed"]:
        raise HTTPException(422, "Invalid status")
    with connect() as c:
        r = c.execute("SELECT * FROM work_orders WHERE id=?", (oid,)).fetchone()
        if not r:
            raise HTTPException(404, "Work order not found")
        if u["role"] == "technician" and r["assigned_to"] != u["id"]:
            raise HTTPException(403, "Technicians may only update assigned work")
        roles(u, "admin", "manager", "technician")
        c.execute("UPDATE work_orders SET status=? WHERE id=?", (b.status, oid))
        c.execute(
            "INSERT INTO activity(message) VALUES(?)",
            (f"Work order #{oid} moved to {b.status}",),
        )
        return {"id": oid, "status": b.status}


@app.get("/api/inspections")
def inspections(req: Request):
    user(req)
    with connect() as c:
        return rowlist(
            c.execute(
                "SELECT i.*,a.asset_tag,a.name asset_name,u.full_name inspector FROM inspections i JOIN assets a ON a.id=i.asset_id JOIN users u ON u.id=i.inspector_id ORDER BY i.id DESC"
            )
        )


@app.post("/api/inspections")
def add_inspection(b: Inspection, req: Request):
    u = user(req)
    roles(u, "admin", "manager", "inspector")
    if b.result not in ["Passed", "Failed", "Needs Follow-up"]:
        raise HTTPException(422, "Invalid inspection result")
    with connect() as c:
        a = c.execute("SELECT * FROM assets WHERE id=?", (b.asset_id,)).fetchone()
        if not a:
            raise HTTPException(404, "Asset not found")
        wid = None
        if b.result == "Failed":
            cur = c.execute(
                "INSERT INTO work_orders(title,description,site_id,asset_id,priority,status,source) VALUES(?,?,?,?,?,'Open','Inspection')",
                (
                    f"Corrective action: {a['name']}",
                    b.notes,
                    a["site_id"],
                    a["id"],
                    "High",
                ),
            )
            wid = cur.lastrowid
            c.execute("UPDATE assets SET status='Needs Service' WHERE id=?", (a["id"],))
            c.execute(
                "INSERT INTO activity(message) VALUES(?)",
                (f"Failed inspection generated work order #{wid}",),
            )
        cur = c.execute(
            "INSERT INTO inspections(asset_id,inspector_id,result,notes,corrective_work_order_id) VALUES(?,?,?,?,?)",
            (b.asset_id, u["id"], b.result, b.notes, wid),
        )
        c.execute(
            "INSERT INTO activity(message) VALUES(?)",
            (f"{b.result} inspection recorded for {a['asset_tag']}",),
        )
        return {"id": cur.lastrowid, "corrective_work_order_id": wid}


@app.get("/api/assets")
def assets(req: Request, q: str = ""):
    user(req)
    with connect() as c:
        return rowlist(
            c.execute(
                """SELECT a.*,s.name site_name,c.name customer_name FROM assets a JOIN sites s ON s.id=a.site_id JOIN customers c ON c.id=s.customer_id WHERE a.asset_tag LIKE ? OR a.name LIKE ? OR c.name LIKE ? ORDER BY a.id""",
                (f"%{q}%", f"%{q}%", f"%{q}%"),
            )
        )


@app.get("/api/customers")
def customers(req: Request):
    user(req)
    with connect() as c:
        return rowlist(c.execute("SELECT * FROM customers ORDER BY name"))


@app.get("/api/sites")
def sites(req: Request):
    user(req)
    with connect() as c:
        return rowlist(
            c.execute(
                "SELECT s.*,c.name customer_name FROM sites s JOIN customers c ON c.id=s.customer_id ORDER BY s.name"
            )
        )


@app.get("/api/reports")
def reports(req: Request):
    u = user(req)
    roles(u, "admin", "manager")
    with connect() as c:
        return {
            "by_priority": rowlist(
                c.execute(
                    "SELECT priority,COUNT(*) total FROM work_orders GROUP BY priority"
                )
            ),
            "by_status": rowlist(
                c.execute(
                    "SELECT status,COUNT(*) total FROM work_orders GROUP BY status"
                )
            ),
            "inspections": rowlist(
                c.execute(
                    "SELECT result,COUNT(*) total FROM inspections GROUP BY result"
                )
            ),
        }


@app.get("/api/technicians")
def technicians(req: Request):
    roles(user(req), "admin", "manager")
    with connect() as c:
        return rowlist(
            c.execute(
                "SELECT id,full_name FROM users WHERE role='technician' AND active=1 ORDER BY full_name"
            )
        )


@app.get("/api/users")
def users(req: Request):
    roles(user(req), "admin")
    with connect() as c:
        return rowlist(
            c.execute("SELECT id,username,full_name,role,active FROM users ORDER BY id")
        )
