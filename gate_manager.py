import tkinter as tk
from tkinter import ttk
from database_manager import DatabaseManager


class GateManager:

    def __init__(self):
        self.db = DatabaseManager()

        self.win = tk.Toplevel()
        self.win.title("Gates")
        self.win.geometry("700x500")
        self.win.configure(bg="#111827")

        style = ttk.Style(self.win)
        style.theme_use("clam")
        style.configure("TFrame", background="#111827")
        style.configure("TLabel", background="#111827", foreground="#eff6ff")
        style.configure("TButton", background="#2563eb", foreground="#ffffff", padding=6)

        self.selected_id = None

        self._ui()
        self._load()

    def _ui(self):

        form = ttk.Frame(self.win)
        form.pack(fill="x")

        self.name = ttk.Entry(form, width=35)
        self.desc = ttk.Entry(form, width=45)
        self.price = ttk.Entry(form, width=35)
        self.operator_type = ttk.Entry(form)
        self.power_supply = ttk.Entry(form)
        self.max_weight = ttk.Entry(form)
        self.gate_length = ttk.Entry(form)
        self.speed = ttk.Entry(form)
        self.notes = tk.Text(form, height=4, width=45)

        ttk.Label(form, text="Name").grid(row=0, column=0)
        self.name.grid(row=0, column=1)

        ttk.Label(form, text="Desc").grid(row=1, column=0)
        self.desc.grid(row=1, column=1)

        ttk.Label(form, text="Price").grid(row=2, column=0)
        self.price.grid(row=2, column=1)

        ttk.Label(form, text="Operator Type").grid(row=3, column=0)
        self.operator_type.grid(row=3, column=1)

        ttk.Label(form, text="Power Supply").grid(row=4, column=0)
        self.power_supply.grid(row=4, column=1)

        ttk.Label(form, text="Max Weight").grid(row=5, column=0)
        self.max_weight.grid(row=5, column=1)

        ttk.Label(form, text="Gate Length").grid(row=6, column=0)
        self.gate_length.grid(row=6, column=1)

        ttk.Label(form, text="Speed").grid(row=7, column=0)
        self.speed.grid(row=7, column=1)

        ttk.Label(form, text="Notes").grid(row=8, column=0)
        self.notes.grid(row=8, column=1)

        ttk.Button(form, text="Save", command=self.save).grid(row=9, column=0)
        ttk.Button(form, text="Update", command=self.update).grid(row=9, column=1)

        self.listbox = tk.Listbox(self.win)
        self.listbox.pack(fill="both", expand=True)
        self.listbox.bind("<<ListboxSelect>>", self.select)

        ttk.Button(self.win, text="Delete", command=self.delete).pack()

    def _load(self):
        self.listbox.delete(0, tk.END)
        self.items = self.db.get_gates()

        for i in self.items:
            self.listbox.insert(tk.END, f"{i[0]} - {i[1]}")

    def select(self, _):
        if not self.listbox.curselection():
            return

        i = self.listbox.curselection()[0]
        g = self.items[i]

        self.selected_id = g[0]
        self.name.delete(0, tk.END)
        self.name.insert(0, g[1])

        self.desc.delete(0, tk.END)
        self.desc.insert(0, g[2])

        self.price.delete(0, tk.END)
        self.price.insert(0, g[3])

        self.operator_type.delete(0, tk.END)
        self.operator_type.insert(0, g[4] if len(g) > 4 else "")

        self.power_supply.delete(0, tk.END)
        self.power_supply.insert(0, g[5] if len(g) > 5 else "")

        self.max_weight.delete(0, tk.END)
        self.max_weight.insert(0, g[6] if len(g) > 6 else "")

        self.gate_length.delete(0, tk.END)
        self.gate_length.insert(0, g[7] if len(g) > 7 else "")

        self.speed.delete(0, tk.END)
        self.speed.insert(0, g[8] if len(g) > 8 else "")

        self.notes.delete("1.0", tk.END)
        self.notes.insert("1.0", g[9] if len(g) > 9 else "")

    def save(self):
        self.db.add_gate(
            self.name.get(),
            self.desc.get(),
            float(self.price.get()),
            self.operator_type.get(),
            self.power_supply.get(),
            self.max_weight.get(),
            self.gate_length.get(),
            self.speed.get(),
            self.notes.get("1.0", tk.END).strip(),
        )
        self._load()

    def update(self):
        if not self.selected_id:
            return

        self.db.update_gate(
            self.selected_id,
            self.name.get(),
            self.desc.get(),
            float(self.price.get()),
            self.operator_type.get(),
            self.power_supply.get(),
            self.max_weight.get(),
            self.gate_length.get(),
            self.speed.get(),
            self.notes.get("1.0", tk.END).strip(),
        )
        self._load()

    def delete(self):
        if not self.listbox.curselection():
            return

        i = self.listbox.curselection()[0]
        self.db.delete_gate(self.items[i][0])
        self._load()