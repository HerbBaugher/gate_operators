import tkinter as tk
from tkinter import ttk
from database_manager import DatabaseManager


class AccessoryManager:

    def __init__(self):
        self.db = DatabaseManager()

        self.win = tk.Toplevel()
        self.win.title("Accessories")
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
        self.accessory_type = ttk.Entry(form)
        self.compatibility = ttk.Entry(form)
        self.material = ttk.Entry(form)
        self.notes = tk.Text(form, height=4, width=45)

        ttk.Label(form, text="Name").grid(row=0)
        self.name.grid(row=0, column=1)

        ttk.Label(form, text="Desc").grid(row=1)
        self.desc.grid(row=1, column=1)

        ttk.Label(form, text="Price").grid(row=2)
        self.price.grid(row=2, column=1)

        ttk.Label(form, text="Accessory Type").grid(row=3)
        self.accessory_type.grid(row=3, column=1)

        ttk.Label(form, text="Compatibility").grid(row=4)
        self.compatibility.grid(row=4, column=1)

        ttk.Label(form, text="Material").grid(row=5)
        self.material.grid(row=5, column=1)

        ttk.Label(form, text="Notes").grid(row=6)
        self.notes.grid(row=6, column=1)

        ttk.Button(form, text="Save", command=self.save).grid(row=7, column=0)
        ttk.Button(form, text="Update", command=self.update).grid(row=7, column=1)

        self.listbox = tk.Listbox(self.win)
        self.listbox.pack(fill="both", expand=True)
        self.listbox.bind("<<ListboxSelect>>", self.select)

        ttk.Button(self.win, text="Delete", command=self.delete).pack()

    def _load(self):
        self.listbox.delete(0, tk.END)
        self.items = self.db.get_accessories()

        for i in self.items:
            self.listbox.insert(tk.END, f"{i[0]} - {i[1]}")

    def select(self, _):
        if not self.listbox.curselection():
            return

        i = self.listbox.curselection()[0]
        a = self.items[i]

        self.selected_id = a[0]
        self.name.delete(0, tk.END)
        self.name.insert(0, a[1])

        self.desc.delete(0, tk.END)
        self.desc.insert(0, a[2])

        self.price.delete(0, tk.END)
        self.price.insert(0, a[3])

        self.accessory_type.delete(0, tk.END)
        self.accessory_type.insert(0, a[4] if len(a) > 4 else "")

        self.compatibility.delete(0, tk.END)
        self.compatibility.insert(0, a[5] if len(a) > 5 else "")

        self.material.delete(0, tk.END)
        self.material.insert(0, a[6] if len(a) > 6 else "")

        self.notes.delete("1.0", tk.END)
        self.notes.insert("1.0", a[7] if len(a) > 7 else "")

    def save(self):
        self.db.add_accessory(
            self.name.get(),
            self.desc.get(),
            float(self.price.get()),
            self.accessory_type.get(),
            self.compatibility.get(),
            self.material.get(),
            self.notes.get("1.0", tk.END).strip(),
        )
        self._load()

    def update(self):
        if not self.selected_id:
            return

        self.db.update_accessory(
            self.selected_id,
            self.name.get(),
            self.desc.get(),
            float(self.price.get()),
            self.accessory_type.get(),
            self.compatibility.get(),
            self.material.get(),
            self.notes.get("1.0", tk.END).strip(),
        )
        self._load()

    def delete(self):
        if not self.listbox.curselection():
            return

        i = self.listbox.curselection()[0]
        self.db.delete_accessory(self.items[i][0])
        self._load()