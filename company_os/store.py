import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


def encode(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False)


class Store:
    def __init__(self, path: Path):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS tasks(
          day TEXT, id TEXT, role TEXT, goal TEXT, needs TEXT, deps TEXT,
          status TEXT DEFAULT 'pending', error TEXT, PRIMARY KEY(day,id));
        CREATE TABLE IF NOT EXISTS artifacts(
          day TEXT, task TEXT, capability TEXT, body TEXT,
          PRIMARY KEY(day,task,capability));
        CREATE TABLE IF NOT EXISTS approvals(
          id TEXT PRIMARY KEY, day TEXT, task TEXT, action TEXT, payload TEXT,
          cost REAL, status TEXT, decision TEXT);
        CREATE TABLE IF NOT EXISTS trace(
          seq INTEGER PRIMARY KEY AUTOINCREMENT, day TEXT, task TEXT, role TEXT,
          event TEXT, detail TEXT, at TEXT);
        CREATE TABLE IF NOT EXISTS feedback(day TEXT PRIMARY KEY, body TEXT);
        """)
        self.db.commit()

    def add_task(self, day, task):
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO tasks(day,id,role,goal,needs,deps) VALUES(?,?,?,?,?,?)",
                            (day, task["id"], task["role"], task["goal"],
                             encode(task["needs"]), encode(task.get("depends_on", []))))

    def tasks(self, day):
        return [dict(r) | {"needs":json.loads(r["needs"]), "deps":json.loads(r["deps"])}
                for r in self.db.execute("SELECT * FROM tasks WHERE day=? ORDER BY rowid", (day,))]

    def task_status(self, day, task, status, error=None):
        with self.db:
            self.db.execute("UPDATE tasks SET status=?,error=? WHERE day=? AND id=?",
                            (status, error, day, task))

    def artifacts(self, day, task=None):
        sql = "SELECT * FROM artifacts WHERE day=?"
        params = [day]
        if task is not None:
            sql += " AND task=?"
            params.append(task)
        return [{"task":r["task"],"capability":r["capability"],"body":json.loads(r["body"])}
                for r in self.db.execute(sql+" ORDER BY rowid", params)]

    def artifact(self, day, task, capability, body):
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO artifacts VALUES(?,?,?,?)",
                            (day, task, capability, encode(body)))

    def trace(self, day, task, role, event, detail):
        with self.db:
            self.db.execute("INSERT INTO trace(day,task,role,event,detail,at) VALUES(?,?,?,?,?,?)",
                            (day, task, role, event, encode(detail), datetime.now(timezone.utc).isoformat()))

    def traces(self, day):
        return [dict(r)|{"detail":json.loads(r["detail"])}
                for r in self.db.execute("SELECT * FROM trace WHERE day=? ORDER BY seq",(day,))]

    def propose(self, day, task, action, payload, cost, budget):
        if not isinstance(cost, (int,float)) or not 0 <= cost <= budget:
            raise ValueError("action exceeds budget or invalid cost")
        key = f"{day}:{task}:{action}"
        with self.db:
            existing = self.db.execute("SELECT id FROM approvals WHERE id=?", (key,)).fetchone()
            if not existing:
                allocated = self.db.execute("SELECT COALESCE(SUM(cost),0) FROM approvals WHERE day=? AND status!='rejected'",(day,)).fetchone()[0]
                if allocated + cost > budget:
                    raise ValueError("daily budget exceeded")
                self.db.execute("INSERT INTO approvals VALUES(?,?,?,?,?,?,?,NULL)",
                                (key,day,task,action,encode(payload),cost,"pending"))
        return key

    def approvals(self, day):
        return [dict(r)|{"payload":json.loads(r["payload"])}
                for r in self.db.execute("SELECT * FROM approvals WHERE day=? ORDER BY rowid",(day,))]

    def decide(self, approval_id, approve):
        # Approval in this example can only execute a simulation, never a real side effect.
        with self.db:
            row = self.db.execute("SELECT * FROM approvals WHERE id=?",(approval_id,)).fetchone()
            if row is None or row["status"] != "pending":
                raise ValueError("approval not found or already decided")
            result = "simulated_executed" if approve else "rejected"
            self.db.execute("UPDATE approvals SET status=?,decision=? WHERE id=?",
                            (result,"operator approved simulation" if approve else "operator rejected",approval_id))
        self.trace(row["day"],row["task"],"operator","approval_decision",{"id":approval_id,"status":result})
        return result

    def save_feedback(self, day, body):
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO feedback VALUES(?,?)",(day,encode(body)))

    def previous_feedback(self, day):
        row = self.db.execute("SELECT body FROM feedback WHERE day < ? ORDER BY day DESC LIMIT 1",(day,)).fetchone()
        return json.loads(row["body"]) if row else {}
