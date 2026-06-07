import tkinter as tk
from tkinter import ttk

from customer_manager import CustomerManager
from gate_manager import GateManager
from accessory_manager import AccessoryManager
from proposal_builder import ProposalBuilder


class App:

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Gate System")
        self.root.geometry("420x340")
        self.root.configure(bg="#0f172a")

        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TButton", background="#2563eb", foreground="#ffffff", padding=6)
        style.map("TButton", background=[("active", "#1d4ed8")])
        style.configure("TFrame", background="#0f172a")
        style.configure("TLabel", background="#0f172a", foreground="#e5eefb")

        ttk.Button(self.root, text="Customers", command=self.open_customers).pack(pady=10)
        ttk.Button(self.root, text="Gates", command=self.open_gates).pack(pady=10)
        ttk.Button(self.root, text="Accessories", command=self.open_accessories).pack(pady=10)
        ttk.Button(self.root, text="Proposal Builder", command=self.open_proposals).pack(pady=10)

        self.root.mainloop()

    def open_customers(self):
        CustomerManager()

    def open_gates(self):
        GateManager()

    def open_accessories(self):
        AccessoryManager()

    def open_proposals(self):
        ProposalBuilder()


if __name__ == "__main__":
    App()