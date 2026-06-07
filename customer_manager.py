import tkinter as tk
from tkinter import ttk
from database_manager import DatabaseManager


class CustomerManager:

    def __init__(self):
        self.db = DatabaseManager()

        self.win = tk.Toplevel()
        self.win.title("Customers")
        self.win.geometry("700x500")
        self.win.configure(bg="#0f172a")

        style = ttk.Style(self.win)
        style.theme_use("clam")
        style.configure("TFrame", background="#0f172a")
        style.configure("TLabel", background="#0f172a", foreground="#e5eefb")
        style.configure("TButton", background="#2563eb", foreground="#ffffff", padding=6)

        self.selected_id = None

        self._build_ui()
        self._load()

    # ---------------- UI ----------------
    def _build_ui(self):

        form = ttk.Frame(self.win)
        form.pack(fill="x", padx=10, pady=10)

        self.name = ttk.Entry(form, width=35)
        self.phone = ttk.Entry(form, width=35)
        self.email = ttk.Entry(form, width=35)
        self.address = ttk.Entry(form, width=35)
        self.city = ttk.Entry(form, width=35)
        self.state = ttk.Entry(form, width=35)
        self.zip_code = ttk.Entry(form, width=35)

        ttk.Label(form, text="Name").grid(row=0, column=0)
        self.name.grid(row=0, column=1)

        ttk.Label(form, text="Phone").grid(row=1, column=0)
        self.phone.grid(row=1, column=1)

        ttk.Label(form, text="Email").grid(row=2, column=0)
        self.email.grid(row=2, column=1)

        ttk.Label(form, text="Address").grid(row=3, column=0)
        self.address.grid(row=3, column=1)

        ttk.Label(form, text="City").grid(row=4, column=0)
        self.city.grid(row=4, column=1)

        ttk.Label(form, text="State").grid(row=5, column=0)
        self.state.grid(row=5, column=1)

        ttk.Label(form, text="ZIP").grid(row=6, column=0)
        self.zip_code.grid(row=6, column=1)

        ttk.Button(form, text="Save", command=self.save).grid(row=7, column=0)
        ttk.Button(form, text="Update", command=self.update).grid(row=7, column=1)

        # LIST
        self.listbox = tk.Listbox(self.win)
        self.listbox.pack(fill="both", expand=True)
        self.listbox.bind("<<ListboxSelect>>", self.select)

        ttk.Button(self.win, text="Delete", command=self.delete).pack(pady=5)

    # ---------------- LOAD ----------------
    def _load(self):
        self.listbox.delete(0, tk.END)
        self.customers = self.db.get_customers()

        for c in self.customers:
            self.listbox.insert(tk.END, f"{c[0]} - {c[1]}")

    # ---------------- SELECT ----------------
    def select(self, _):
        if not self.listbox.curselection():
            return

        i = self.listbox.curselection()[0]
        c = self.customers[i]

        self.selected_id = c[0]

        self.name.delete(0, tk.END)
        self.name.insert(0, c[1])

        self.phone.delete(0, tk.END)
        self.phone.insert(0, c[2])

        self.email.delete(0, tk.END)
        self.email.insert(0, c[3])

        self.address.delete(0, tk.END)
        self.address.insert(0, c[4])

        self.city.delete(0, tk.END)
        self.city.insert(0, c[5] if len(c) > 5 else "")

        self.state.delete(0, tk.END)
        self.state.insert(0, c[6] if len(c) > 6 else "")

        self.zip_code.delete(0, tk.END)
        self.zip_code.insert(0, c[7] if len(c) > 7 else "")


    # ---------------- SAVE ----------------
    def save(self):
        self.db.add_customer(
            self.name.get(),
            self.phone.get(),
            self.email.get(),
            self.address.get(),
            self.city.get(),
            self.state.get(),
            self.zip_code.get(),
        )
        self._load()

    # ---------------- UPDATE ----------------
    def update(self):
        if not self.selected_id:
            return

        self.db.update_customer(
            self.selected_id,
            self.name.get(),
            self.phone.get(),
            self.email.get(),
            self.address.get(),
            self.city.get(),
            self.state.get(),
            self.zip_code.get(),
        )
        self._load()

    # ---------------- DELETE ----------------
    def delete(self):
        if not self.listbox.curselection():
            return

        i = self.listbox.curselection()[0]
        cid = self.customers[i][0]

        self.db.delete_customer(cid)
        self._load()