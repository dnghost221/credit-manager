import sqlite3
from datetime import datetime


class Database:
    def __init__(self, db_path="credit_manager.db"):
        self.path = db_path
        self._init()

    def _conn(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init(self):
        with self._conn() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS clients (
                    id      INTEGER PRIMARY KEY AUTOINCREMENT,
                    name    TEXT NOT NULL UNIQUE,
                    phone   TEXT NOT NULL,
                    address TEXT DEFAULT '',
                    note    TEXT DEFAULT '',
                    created TEXT DEFAULT (datetime('now'))
                );

                CREATE TABLE IF NOT EXISTS transactions (
                    id         INTEGER PRIMARY KEY AUTOINCREMENT,
                    client_id  INTEGER NOT NULL REFERENCES clients(id),
                    type       TEXT NOT NULL,      -- crédit | acompte | remboursement
                    amount     REAL NOT NULL,
                    products   TEXT DEFAULT '',
                    sms_sent   INTEGER DEFAULT 0,
                    date       TEXT DEFAULT (datetime('now','localtime'))
                );
            """)

    # ── Clients ────────────────────────────────────────────────────────────────
    def add_client(self, name, phone, address="", note=""):
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO clients (name, phone, address, note) VALUES (?,?,?,?)",
                (name, phone, address, note)
            )

    def update_client(self, client_id, name, phone, address="", note=""):
        with self._conn() as conn:
            conn.execute(
                "UPDATE clients SET name=?, phone=?, address=?, note=? WHERE id=?",
                (name, phone, address, note, client_id)
            )

    def get_clients(self, search=""):
        with self._conn() as conn:
            if search:
                rows = conn.execute(
                    "SELECT * FROM clients WHERE lower(name) LIKE ? OR phone LIKE ? ORDER BY name",
                    (f"%{search}%", f"%{search}%")
                ).fetchall()
            else:
                rows = conn.execute("SELECT * FROM clients ORDER BY name").fetchall()
        return [dict(r) for r in rows]

    def get_client_by_name(self, name):
        with self._conn() as conn:
            row = conn.execute("SELECT * FROM clients WHERE name=?", (name,)).fetchone()
        return dict(row) if row else None

    def get_client_by_id(self, cid):
        with self._conn() as conn:
            row = conn.execute("SELECT * FROM clients WHERE id=?", (cid,)).fetchone()
        return dict(row) if row else None

    # ── Transactions ──────────────────────────────────────────────────────────
    def add_transaction(self, client_id, tx_type, amount, products):
        with self._conn() as conn:
            cur = conn.execute(
                "INSERT INTO transactions (client_id, type, amount, products) VALUES (?,?,?,?)",
                (client_id, tx_type, amount, products)
            )
            return cur.lastrowid

    def mark_sms(self, tx_id, sent: bool):
        with self._conn() as conn:
            conn.execute("UPDATE transactions SET sms_sent=? WHERE id=?",
                         (1 if sent else 0, tx_id))

    def get_transactions(self, client_id=None):
        with self._conn() as conn:
            if client_id:
                rows = conn.execute("""
                    SELECT t.*, c.name AS client_name
                    FROM transactions t JOIN clients c ON t.client_id = c.id
                    WHERE t.client_id = ?
                    ORDER BY t.id DESC
                """, (client_id,)).fetchall()
            else:
                rows = conn.execute("""
                    SELECT t.*, c.name AS client_name
                    FROM transactions t JOIN clients c ON t.client_id = c.id
                    ORDER BY t.id DESC
                """).fetchall()
        return [dict(r) for r in rows]

    def get_transaction(self, tx_id):
        with self._conn() as conn:
            row = conn.execute("SELECT * FROM transactions WHERE id=?", (tx_id,)).fetchone()
        return dict(row) if row else None

    def get_balance(self, client_id):
        """Retourne le solde crédit restant dû (positif = doit de l'argent)."""
        with self._conn() as conn:
            row = conn.execute("""
                SELECT
                    COALESCE(SUM(CASE WHEN type IN ('crédit','acompte') THEN amount ELSE 0 END), 0) -
                    COALESCE(SUM(CASE WHEN type = 'remboursement' THEN amount ELSE 0 END), 0)
                    AS balance
                FROM transactions WHERE client_id = ?
            """, (client_id,)).fetchone()
        return row[0] if row else 0.0
