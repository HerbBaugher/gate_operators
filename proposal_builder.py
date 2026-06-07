import os
import subprocess
import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

from database_manager import DatabaseManager


class ProposalBuilder:

    def __init__(self):
        self.db = DatabaseManager()

        self.win = tk.Toplevel()
        self.win.title("Proposal Builder")
        self.win.geometry("1100x750")

        self.current = None
        self.cache = {}

        self.build_ui()

    # ---------------- UI ----------------
    def build_ui(self):

        style = ttk.Style(self.win)
        style.theme_use("default")

        LIGHT_BLUE = "#dbeeff"

        # Global background
        self.win.configure(bg=LIGHT_BLUE)

        # Frames, labels, notebook
        style.configure("TFrame", background=LIGHT_BLUE)
        style.configure("TLabel", background=LIGHT_BLUE, foreground="black")
        style.configure("TNotebook", background=LIGHT_BLUE)
        style.configure("TNotebook.Tab", background=LIGHT_BLUE, foreground="black")

        # Buttons
        style.configure("TButton", background=LIGHT_BLUE, foreground="black")
        style.map("TButton",
                  background=[("active", "#c7e3ff")],
                  foreground=[("active", "black")])

        # Combobox
        style.configure("TCombobox",
                        fieldbackground="white",
                        background=LIGHT_BLUE,
                        foreground="black")
        style.map("TCombobox",
                  fieldbackground=[("readonly", "white")],
                  foreground=[("readonly", "black")])

        # Spinbox
        style.configure("TSpinbox",
                        fieldbackground="white",
                        foreground="black",
                        background=LIGHT_BLUE)

        # ---------------- TOP BAR ----------------
        top = ttk.Frame(self.win)
        top.pack(fill="x")

        self.customer = ttk.Combobox(top, width=40, state="readonly")
        self.customer.pack(side="left")

        ttk.Button(top, text="Start", command=self.start).pack(side="left")
        ttk.Button(top, text="PDF", command=self.pdf).pack(side="left")

        self.load_customers()

        # ---------------- TABS ----------------
        self.tabs = ttk.Notebook(self.win)
        self.tabs.pack(fill="both", expand=True)

        self.gates = ttk.Frame(self.tabs)
        self.acc = ttk.Frame(self.tabs)

        self.tabs.add(self.gates, text="Gate Operators")
        self.tabs.add(self.acc, text="Accessories")

        self.build_selection_panel()
        self.load_item_options()

        # ---------------- LOG ----------------
        self.log = tk.Text(self.win, height=10, bg="white", fg="black")
        self.log.pack(fill="x")

    # ---------------- LOAD ----------------
    def load_customers(self):
        self.customers = self.db.get_customers()
        self.customer["values"] = [f"{c[0]} - {c[1]}" for c in self.customers]

    def build_selection_panel(self):
        # GATE ROW
        gate_row = ttk.Frame(self.gates, padding=10)
        gate_row.pack(fill="x")

        ttk.Label(gate_row, text="Gate Operator:", font=("Segoe UI", 10, "bold")).pack(side="left")
        self.gate_combo = ttk.Combobox(gate_row, width=55, state="readonly")
        self.gate_combo.pack(side="left", padx=(8, 8))

        ttk.Label(gate_row, text="Qty:").pack(side="left")
        self.gate_qty = ttk.Spinbox(gate_row, from_=1, to=100, width=5)
        self.gate_qty.set(1)
        self.gate_qty.pack(side="left", padx=(8, 8))

        ttk.Button(gate_row, text="Add Gate", command=lambda: self.add_selected("gate")).pack(side="left")

        # ACCESSORY ROW
        acc_row = ttk.Frame(self.acc, padding=10)
        acc_row.pack(fill="x")

        ttk.Label(acc_row, text="Accessory:", font=("Segoe UI", 10, "bold")).pack(side="left")
        self.acc_combo = ttk.Combobox(acc_row, width=55, state="readonly")
        self.acc_combo.pack(side="left", padx=(8, 8))

        ttk.Label(acc_row, text="Qty:").pack(side="left")
        self.acc_qty = ttk.Spinbox(acc_row, from_=1, to=100, width=5)
        self.acc_qty.set(1)
        self.acc_qty.pack(side="left", padx=(8, 8))

        ttk.Button(acc_row, text="Add Accessory", command=lambda: self.add_selected("acc")).pack(side="left")

    def load_item_options(self):
        options = self.db.get_item_options()
        self.gate_combo["values"] = options.get("gates", [])
        self.acc_combo["values"] = options.get("accessories", [])

    # ---------------- START ----------------
    def start(self):
        if not self.customer.get():
            return

        cid = int(self.customer.get().split(" - ")[0])
        self.current = self.db.create_proposal(cid)

        self.log.insert(tk.END, f"Proposal {self.current} started\n")

    # ---------------- ADD ----------------
    def add_selected(self, item_type):
        combo = self.gate_combo if item_type == "gate" else self.acc_combo
        qty_widget = self.gate_qty if item_type == "gate" else self.acc_qty

        selection = combo.get().strip()
        if not selection:
            messagebox.showinfo("Proposal", "Select an item from the dropdown before adding it.")
            return

        item_id = int(selection.split(" - ", 1)[0])

        if item_type == "gate":
            item = self.db.get_gate(item_id)
        else:
            item = self.db.get_accessory(item_id)

        if not item:
            messagebox.showinfo("Proposal", "The selected item could not be found in the database.")
            return

        name = item[1]
        price = item[3] if len(item) > 3 else 0
        qty = int(qty_widget.get()) if str(qty_widget.get()).strip() else 1

        self.add(item_type, name, qty, price, item_id)

    def add(self, t, n, q, p, ref_id):

        if not self.current:
            if not self.customer.get():
                messagebox.showinfo("Proposal", "Select a customer first, then click Add.")
                return
            cid = int(self.customer.get().split(" - ")[0])
            self.current = self.db.create_proposal(cid)
            self.log.insert(tk.END, f"Proposal {self.current} started\n")

        self.db.add_item(self.current, t, n, q, p, ref_id)

        self.log.insert(tk.END, f"{n} x{q}\n")

    # ---------------- PDF ----------------
    def pdf(self):

        if not self.current:
            return

        proposal, customer, items = self.db.get_proposal(self.current)

        file = filedialog.asksaveasfilename(defaultextension=".pdf")
        if not file:
            return

        doc = SimpleDocTemplate(file)
        styles = getSampleStyleSheet()

        story = []

        story.append(Paragraph("PROPOSAL", styles["Title"]))
        story.append(Spacer(1, 10))

        story.append(Paragraph(f"Customer: {customer[0]}", styles["Normal"]))
        story.append(Spacer(1, 10))

        data = [["Item", "Qty", "Price", "Total"]]

        total = 0

        for i in items:
            item_type = i[0]
            item_name = i[1]
            qty = i[2]
            unit_price = i[3]
            line_total = i[4]
            ref_id = i[5]

            details = []

            if item_type == "gate":
                gate = self.db.get_gate(ref_id)
                if gate:
                    details.append(f"Desc: {gate[2] or '-'}")
