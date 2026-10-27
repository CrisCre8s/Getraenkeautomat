import sys
from pathlib import Path
import tkinter as tk
from tkinter import ttk

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = PROJECT_ROOT / "backend"
for path in (PROJECT_ROOT, BACKEND_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from frontend.customer_view import CustomerView
from frontend.technician_view import TechnicianLoginView, TechnicianView
from services.vending_service import VendingService


class VendingMachineApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Getränkeautomat")
        self.geometry("1100x720")
        self.minsize(900, 620)
        self.configure(bg="#f4f5f7")

        self.service = VendingService()
        self._setup_style()

        self.container = ttk.Frame(self)
        self.container.pack(fill="both", expand=True)
        self.container.rowconfigure(0, weight=1)
        self.container.columnconfigure(0, weight=1)

        self.customer_view = CustomerView(
            self.container,
            service=self.service,
            on_open_technician=self.show_technician_login,
        )
        self.customer_view.grid(row=0, column=0, sticky="nsew")
        self.login_view = None
        self.technician_view = None
        self.show_customer()

    def _setup_style(self) -> None:
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("TFrame", background="#f4f5f7")
        self.style.configure("TLabel", font=("Segoe UI", 14), background="#f4f5f7", foreground="#16202b")
        self.style.configure("Header.TLabel", font=("Segoe UI", 26, "bold"), background="#f4f5f7")
        self.style.configure("Section.TLabel", font=("Segoe UI", 16, "bold"), background="#f4f5f7")
        self.style.configure("Info.TLabel", font=("Segoe UI", 14), background="#e8ecff")
        self.style.configure("Amount.TLabel", font=("Segoe UI", 28, "bold"), background="#e8ecff")
        self.style.configure("Status.TLabel", font=("Segoe UI", 13), background="#f4f5f7")
        self.style.configure("TButton", font=("Segoe UI", 12, "bold"), padding=8)
        self.style.configure("Nav.TButton", font=("Segoe UI", 12, "bold"), padding=10)

    def _show(self, frame: ttk.Frame) -> None:
        frame.tkraise()

    def show_customer(self) -> None:
        self.customer_view.refresh()
        self._show(self.customer_view)

    def show_technician_login(self) -> None:
        if self.login_view is not None:
            self.login_view.destroy()
        self.login_view = TechnicianLoginView(
            self.container,
            on_success=self.show_technician,
            on_cancel=self.show_customer,
        )
        self.login_view.grid(row=0, column=0, sticky="nsew")
        self._show(self.login_view)

    def show_technician(self) -> None:
        if self.technician_view is not None:
            self.technician_view.destroy()
        self.technician_view = TechnicianView(
            self.container,
            on_back=self.show_customer,
        )
        self.technician_view.grid(row=0, column=0, sticky="nsew")
        self._show(self.technician_view)


if __name__ == "__main__":
    from database.db import init_db

    init_db()
    app = VendingMachineApp()
    app.mainloop()
