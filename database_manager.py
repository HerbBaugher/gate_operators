import sqlite3
import os
from datetime import datetime


class DatabaseManager:
    _instance = None  # 🔥 singleton holder

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, db_path="gate_quotes.db"):

        # Prevent re-initializing multiple times
        if hasattr(self, "initialized"):
            return

        self.initialized = True

        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_path = db_path if os.path.isabs(db_path) else os.path.abspath(os.path.join(base_dir, db_path))

        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()

        self._create_tables()

    # ---------------- TABLES ----------------
    def _create_tables(self):

        self.cursor.executescript("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            phone TEXT,
            email TEXT,
            address TEXT,
            city TEXT,
            state TEXT,
            zip TEXT
        );

        CREATE TABLE IF NOT EXISTS gates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            description TEXT,
            price REAL,
            operator_type TEXT,
            power_supply TEXT,
            max_weight TEXT,
            gate_length TEXT,
            speed TEXT,
            notes TEXT
        );

        CREATE TABLE IF NOT EXISTS accessories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            description TEXT,
            price REAL,
            accessory_type TEXT,
            compatibility TEXT,
            material TEXT,
            notes TEXT
        );

        CREATE TABLE IF NOT EXISTS proposals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER,
            created_at TEXT,
            total REAL
        );

        CREATE TABLE IF NOT EXISTS proposal_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            proposal_id INTEGER,
            item_type TEXT,
            item_name TEXT,
            qty INTEGER,
            unit_price REAL,
            line_total REAL,
            item_ref_id INTEGER
        );
        """)

        self.conn.commit()
        self._migrate_schema()

    def _migrate_schema(self):
        self.cursor.executescript("""
        DROP TABLE IF EXISTS customers_new;
        CREATE TABLE customers_new (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            phone TEXT,
            email TEXT,
            address TEXT,
            city TEXT,
            state TEXT,
            zip TEXT
        );
        INSERT INTO customers_new (id, name, phone, email, address, city, state, zip)
        SELECT id, name, phone, email, address, '', '', '' FROM customers;
        DROP TABLE customers;
        ALTER TABLE customers_new RENAME TO customers;

        DROP TABLE IF EXISTS gates_new;
        CREATE TABLE gates_new (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            description TEXT,
            price REAL,
            operator_type TEXT,
            power_supply TEXT,
            max_weight TEXT,
            gate_length TEXT,
            speed TEXT,
            notes TEXT
        );
        INSERT INTO gates_new (id, name, description, price, operator_type, power_supply, max_weight, gate_length, speed, notes)
        SELECT id, name, description, price, '', '', '', '', '', '' FROM gates;
        DROP TABLE gates;
        ALTER TABLE gates_new RENAME TO gates;

        DROP TABLE IF EXISTS accessories_new;
        CREATE TABLE accessories_new (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            description TEXT,
            price REAL,
            accessory_type TEXT,
            compatibility TEXT,
            material TEXT,
            notes TEXT
        );
        INSERT INTO accessories_new (id, name, description, price, accessory_type, compatibility, material, notes)
        SELECT id, name, description, price, '', '', '', '' FROM accessories;
        DROP TABLE accessories;
        ALTER TABLE accessories_new RENAME TO accessories;

        """)
        # Ensure proposal_items has the reference column used by the PDF flow.
        cols = [row[1] for row in self.cursor.execute("PRAGMA table_info(proposal_items)")]
        if "item_ref_id" not in cols:
            self.cursor.execute("ALTER TABLE proposal_items ADD COLUMN item_ref_id INTEGER")
            self.cursor.execute("UPDATE proposal_items SET item_ref_id = 0 WHERE item_ref_id IS NULL")
        self.conn.commit()

    # ---------------- GENERIC HELPERS ----------------
    def fetch(self, table):
        return self.cursor.execute(f"SELECT * FROM {table}").fetchall()

    def delete(self, table, item_id):
        self.cursor.execute(f"DELETE FROM {table} WHERE id=?", (item_id,))
        self.conn.commit()

    # ---------------- CUSTOMERS ----------------
    def add_customer(self, n, p, e, a, city, state, zip_code):
        self.cursor.execute("""
        INSERT INTO customers VALUES (NULL,?,?,?,?,?,?,?)
        """, (n, p, e, a, city, state, zip_code))
        self.conn.commit()

    def update_customer(self, i, n, p, e, a, city, state, zip_code):
        self.cursor.execute("""
        UPDATE customers
        SET name=?, phone=?, email=?, address=?, city=?, state=?, zip=?
        WHERE id=?
        """, (n, p, e, a, city, state, zip_code, i))
        self.conn.commit()

    def get_customers(self):
        return self.fetch("customers")

    def delete_customer(self, i):
        self.delete("customers", i)

    # ---------------- GATES ----------------
    def add_gate(self, n, d, p, operator_type, power_supply, max_weight, gate_length, speed, notes):
        self.cursor.execute("""
        INSERT INTO gates VALUES (NULL,?,?,?,?,?,?,?,?,?)
        """, (n, d, p, operator_type, power_supply, max_weight, gate_length, speed, notes))

        self.conn.commit()

    def update_gate(self, i, n, d, p, operator_type, power_supply, max_weight, gate_length, speed, notes):
        self.cursor.execute("""
        UPDATE gates
        SET name=?, description=?, price=?, operator_type=?, power_supply=?, max_weight=?, gate_length=?, speed=?, notes=?
        WHERE id=?
        """, (n, d, p, operator_type, power_supply, max_weight, gate_length, speed, notes, i))
        self.conn.commit()

    def get_gates(self):
        return self.fetch("gates")

    def delete_gate(self, i):
        self.delete("gates", i)

    # ---------------- ACCESSORIES ----------------
    def add_accessory(self, n, d, p, accessory_type, compatibility, material, notes):
        self.cursor.execute("""
        INSERT INTO accessories VALUES (NULL,?,?,?,?,?,?,?)
        """, (n, d, p, accessory_type, compatibility, material, notes))
        self.conn.commit()

    def update_accessory(self, i, n, d, p, accessory_type, compatibility, material, notes):
        self.cursor.execute("""
        UPDATE accessories
        SET name=?, description=?, price=?, accessory_type=?, compatibility=?, material=?, notes=?
        WHERE id=?
        """, (n, d, p, accessory_type, compatibility, material, notes, i))
        self.conn.commit()

    def get_accessories(self):
        return self.fetch("accessories")

    def get_item_options(self):
        gates = self.cursor.execute("SELECT id, name, price FROM gates ORDER BY name").fetchall()
        accessories = self.cursor.execute("SELECT id, name, price FROM accessories ORDER BY name").fetchall()

        return {
            "gates": [f"{item_id} - {name} (${price:.2f})" for item_id, name, price in gates],
            "accessories": [f"{item_id} - {name} (${price:.2f})" for item_id, name, price in accessories],
        }

    def delete_accessory(self, i):
        self.delete("accessories", i)

    # ---------------- PROPOSALS ----------------
    def create_proposal(self, cid):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        self.cursor.execute("""
        INSERT INTO proposals (customer_id, created_at, total) VALUES (?, ?, 0)
        """, (cid, now))

        self.conn.commit()
        return self.cursor.lastrowid

    def add_item(self, pid, t, n, q, p):
        total = q * p

        item_ref_id = 0
        if t == "gate":
            row = self.cursor.execute("SELECT id FROM gates WHERE name=? LIMIT 1", (n,)).fetchone()
            if row:
                item_ref_id = row[0]
        elif t == "acc":
            row = self.cursor.execute("SELECT id FROM accessories WHERE name=? LIMIT 1", (n,)).fetchone()
            if row:
                item_ref_id = row[0]

        self.cursor.execute("""
        INSERT INTO proposal_items VALUES (NULL,?,?,?,?,?,?,?)
        """, (pid, t, n, q, p, total, item_ref_id))

        self.conn.commit()

    def get_proposal(self, pid):

        proposal = self.cursor.execute("""
        SELECT * FROM proposals WHERE id=?
        """, (pid,)).fetchone()

        items = self.cursor.execute("""
        SELECT item_type,item_name,qty,unit_price,line_total,item_ref_id
        FROM proposal_items WHERE proposal_id=?
        """, (pid,)).fetchall()

        customer = self.cursor.execute("""
        SELECT name,phone,email,address
        FROM customers WHERE id=?
        """, (proposal[1],)).fetchone()

        return proposal, customer, items

    def get_gate(self, item_id):
        return self.cursor.execute("""
        SELECT id,name,description,price,operator_type,power_supply,max_weight,gate_length,speed,notes
        FROM gates WHERE id=?
        """, (item_id,)).fetchone()

    def get_accessory(self, item_id):
        return self.cursor.execute("""
        SELECT id,name,description,price,accessory_type,compatibility,material,notes
        FROM accessories WHERE id=?
        """, (item_id,)).fetchone()