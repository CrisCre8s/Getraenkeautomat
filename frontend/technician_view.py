import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path

from models.money_storage import COIN_LABELS, COIN_VALUES, format_euro
from services.database_service import DatabaseService
from services.export_service import ExportService
from services.stats_service import StatsService


TECHNICIAN_PIN = "1234"


class TechnicianLoginView(ttk.Frame):
    def __init__(self, master, on_success, on_cancel, **kwargs):
        super().__init__(master, **kwargs)
        self.on_success = on_success
        self.on_cancel = on_cancel
        self.pin = tk.StringVar()
        self._build()

    def _build(self) -> None:
        self.columnconfigure(0, weight=1)
        box = ttk.Frame(self, padding=24)
        box.grid(row=0, column=0, pady=40)
        ttk.Label(box, text="Techniker-Anmeldung", style="Header.TLabel").grid(
            row=0, column=0, columnspan=3, pady=(0, 16)
        )
        ttk.Label(box, text="PIN eingeben", style="Section.TLabel").grid(
            row=1, column=0, columnspan=3, sticky="w"
        )
        ttk.Entry(box, textvariable=self.pin, font=("Segoe UI", 20), show="*", width=12).grid(
            row=2, column=0, columnspan=3, pady=12, ipady=8
        )

        keys = ttk.Frame(box)
        keys.grid(row=3, column=0, columnspan=3)
        for index in range(1, 10):
            self._pin_button(keys, str(index), (index - 1) // 3, (index - 1) % 3)
        self._pin_button(keys, "0", 3, 1)
        tk.Button(
            keys,
            text="C",
            font=("Segoe UI", 16, "bold"),
            command=lambda: self.pin.set(""),
        ).grid(row=3, column=0, padx=4, pady=4, ipadx=18, ipady=10)
        tk.Button(
            keys,
            text="OK",
            font=("Segoe UI", 16, "bold"),
            bg="#27ae60",
            fg="white",
            command=self._submit,
        ).grid(row=3, column=2, padx=4, pady=4, ipadx=14, ipady=10)

        ttk.Button(box, text="Zurück zum Automaten", command=self.on_cancel).grid(
            row=4, column=0, columnspan=3, pady=(18, 0)
        )

    def _pin_button(self, parent, digit: str, row: int, column: int) -> None:
        tk.Button(
            parent,
            text=digit,
            font=("Segoe UI", 18, "bold"),
            width=4,
            command=lambda: self.pin.set(self.pin.get() + digit),
        ).grid(row=row, column=column, padx=4, pady=4, ipady=8)

    def _submit(self) -> None:
        if self.pin.get() == TECHNICIAN_PIN:
            self.on_success()
            return
        messagebox.showerror("Zugang verweigert", "Die PIN ist falsch.")
        self.pin.set("")


class TechnicianView(ttk.Frame):
    def __init__(self, master, on_back, **kwargs):
        super().__init__(master, **kwargs)
        self.on_back = on_back
        self._build()
        self.refresh()

    def _build(self) -> None:
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)

        header = ttk.Frame(self, padding=(16, 12))
        header.grid(row=0, column=0, columnspan=2, sticky="ew")
        header.columnconfigure(0, weight=1)
        ttk.Label(header, text="Techniker-Bereich", style="Header.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Button(header, text="Zurück zum Automaten", command=self.on_back).grid(
            row=0, column=1, sticky="e"
        )

        left = ttk.Frame(self, padding=12)
        left.grid(row=1, column=0, sticky="nsew")
        left.columnconfigure(0, weight=1)
        left.rowconfigure(1, weight=1)
        left.rowconfigure(3, weight=1)

        ttk.Label(left, text="Getränke auffüllen", style="Section.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        self.drinks_box = ttk.Frame(left)
        self.drinks_box.grid(row=1, column=0, sticky="nsew", pady=(8, 16))

        ttk.Label(left, text="Wechselgeld auffüllen", style="Section.TLabel").grid(
            row=2, column=0, sticky="w"
        )
        self.change_box = ttk.Frame(left)
        self.change_box.grid(row=3, column=0, sticky="nsew", pady=(8, 0))

        right = ttk.Frame(self, padding=12)
        right.grid(row=1, column=1, sticky="nsew")
        right.columnconfigure(0, weight=1)

        ttk.Label(right, text="Einzahlungsfach", style="Section.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        self.deposit_label = ttk.Label(right, text="", style="Info.TLabel", wraplength=420)
        self.deposit_label.grid(row=1, column=0, sticky="ew", pady=(6, 8))
        tk.Button(
            right,
            text="Einzahlungsfach leeren",
            font=("Segoe UI", 13, "bold"),
            bg="#8e44ad",
            fg="white",
            command=self._empty_deposit,
        ).grid(row=2, column=0, sticky="ew", ipady=10)

        ttk.Label(right, text="Verkaufsstatistik", style="Section.TLabel").grid(
            row=3, column=0, sticky="w", pady=(18, 0)
        )
        self.stats_text = tk.Text(right, height=12, font=("Segoe UI", 11), wrap="word")
        self.stats_text.grid(row=4, column=0, sticky="nsew", pady=(8, 12))
        right.rowconfigure(4, weight=1)

        files = ttk.Frame(right)
        files.grid(row=5, column=0, sticky="ew")
        files.columnconfigure((0, 1), weight=1)
        tk.Button(
            files,
            text="JSON exportieren",
            font=("Segoe UI", 12, "bold"),
            command=self._export_json,
        ).grid(row=0, column=0, sticky="ew", padx=3, pady=3, ipady=8)
        tk.Button(
            files,
            text="CSV exportieren",
            font=("Segoe UI", 12, "bold"),
            command=self._export_csv,
        ).grid(row=0, column=1, sticky="ew", padx=3, pady=3, ipady=8)
        tk.Button(
            files,
            text="JSON importieren",
            font=("Segoe UI", 12, "bold"),
            command=self._import_json,
        ).grid(row=1, column=0, sticky="ew", padx=3, pady=3, ipady=8)
        tk.Button(
            files,
            text="CSV importieren",
            font=("Segoe UI", 12, "bold"),
            command=self._import_csv,
        ).grid(row=1, column=1, sticky="ew", padx=3, pady=3, ipady=8)

    def refresh(self) -> None:
        for child in self.drinks_box.winfo_children():
            child.destroy()
        for drink in DatabaseService.get_all_drinks():
            row = ttk.Frame(self.drinks_box)
            row.pack(fill="x", pady=4)
            ttk.Label(
                row,
                text=(
                    f"{drink.name}  ·  {format_euro(drink.price_cents)}  ·  "
                    f"{drink.stock_quantity}/{drink.max_stock}"
                ),
                style="Info.TLabel",
            ).pack(side="left", fill="x", expand=True)
            tk.Button(
                row,
                text="Max +1",
                command=lambda d=drink: self._change_max_stock(d.id, d.max_stock + 1),
                width=7,
            ).pack(side="right", padx=2)
            tk.Button(
                row,
                text="Max -1",
                command=lambda d=drink: self._change_max_stock(d.id, d.max_stock - 1),
                width=7,
            ).pack(side="right", padx=2)
            tk.Button(row, text="+10", command=lambda d=drink.id: self._add_stock(d, 10), width=5).pack(
                side="right", padx=2
            )
            tk.Button(row, text="+5", command=lambda d=drink.id: self._add_stock(d, 5), width=5).pack(
                side="right", padx=2
            )
            tk.Button(row, text="+1", command=lambda d=drink.id: self._add_stock(d, 1), width=5).pack(
                side="right", padx=2
            )

        for child in self.change_box.winfo_children():
            child.destroy()
        change = DatabaseService.get_vault("change_vault")
        for value in COIN_VALUES:
            qty = change.coins.get(value, 0)
            row = ttk.Frame(self.change_box)
            row.pack(fill="x", pady=4)
            label = "leer" if qty == 0 else str(qty)
            ttk.Label(
                row,
                text=f"{COIN_LABELS[value]}  ·  {label}  ·  {format_euro(value * qty)}",
                style="Info.TLabel",
            ).pack(side="left", fill="x", expand=True)
            tk.Button(
                row,
                text="+10",
                command=lambda cents=value: self._add_change(cents, 10),
                width=5,
            ).pack(side="right", padx=2)
            tk.Button(
                row,
                text="+1",
                command=lambda cents=value: self._add_change(cents, 1),
                width=5,
            ).pack(side="right", padx=2)

        deposit = DatabaseService.get_vault("deposit_vault")
        parts = [
            f"{qty}× {COIN_LABELS[value]}"
            for value, qty in deposit.coins.items()
            if qty
        ]
        if parts:
            self.deposit_label.configure(
                text=f"{format_euro(deposit.total_cents)}  ({', '.join(parts)})"
            )
        else:
            self.deposit_label.configure(text="Das Einzahlungsfach ist leer.")

        stats = StatsService.get_summary()
        lines = [
            f"Verkäufe insgesamt: {stats['total_sales']}",
            f"Umsatz: {stats['total_revenue_label']}",
            "",
            "Pro Getränk:",
        ]
        if stats["per_drink"]:
            for item in stats["per_drink"]:
                lines.append(
                    f"  {item['name']}: {item['count']} Stück, {format_euro(item['revenue_cents'])}"
                )
        else:
            lines.append("  Noch keine Verkäufe.")
        self.stats_text.configure(state="normal")
        self.stats_text.delete("1.0", "end")
        self.stats_text.insert("1.0", "\n".join(lines))
        self.stats_text.configure(state="disabled")

    def _add_stock(self, drink_id: int, amount: int) -> None:
        added = DatabaseService.add_stock(drink_id, amount)
        if added == 0:
            messagebox.showinfo("Bestand voll", "Der maximale Bestand für dieses Getränk ist erreicht.")
        elif added < amount:
            messagebox.showinfo(
                "Teilweise aufgefüllt",
                f"Es konnten nur {added} Stück bis zum Maximalbestand aufgefüllt werden.",
            )
        self.refresh()

    def _change_max_stock(self, drink_id: int, max_stock: int) -> None:
        if max_stock < 1:
            messagebox.showinfo("Maximalbestand", "Der Maximalbestand muss mindestens 1 betragen.")
            return
        DatabaseService.set_max_stock(drink_id, max_stock)
        self.refresh()

    def _add_change(self, cents_value: int, amount: int) -> None:
        DatabaseService.add_coins("change_vault", {cents_value: amount})
        self.refresh()

    def _empty_deposit(self) -> None:
        emptied = DatabaseService.empty_deposit_vault()
        messagebox.showinfo(
            "Einzahlungsfach",
            f"{format_euro(emptied.total_cents)} wurden entnommen.\n"
            "Dieses Geld wird nicht ins Wechselgeld gemischt.",
        )
        self.refresh()

    def _export_json(self) -> None:
        path = filedialog.asksaveasfilename(
            title="JSON exportieren",
            defaultextension=".json",
            filetypes=[("JSON", "*.json")],
            initialfile="getraenkeautomat.json",
        )
        if not path:
            return
        ExportService.export_json(path)
        messagebox.showinfo("Export", f"Daten wurden nach {path} exportiert.")

    def _export_csv(self) -> None:
        folder = filedialog.askdirectory(title="Ordner für CSV-Export wählen")
        if not folder:
            return
        files = ExportService.export_csv(folder)
        names = ", ".join(path.name for path in files)
        messagebox.showinfo("Export", f"CSV-Dateien gespeichert: {names}")

    def _import_json(self) -> None:
        path = filedialog.askopenfilename(
            title="JSON importieren",
            filetypes=[("JSON", "*.json")],
        )
        if not path:
            return
        try:
            ExportService.import_json(path)
        except Exception as error:
            messagebox.showerror("Import fehlgeschlagen", str(error))
            return
        self.refresh()
        messagebox.showinfo("Import", f"{Path(path).name} wurde importiert.")

    def _import_csv(self) -> None:
        folder = filedialog.askdirectory(title="Ordner mit CSV-Dateien wählen")
        if not folder:
            return
        try:
            ExportService.import_csv(folder)
        except Exception as error:
            messagebox.showerror("Import fehlgeschlagen", str(error))
            return
        self.refresh()
        messagebox.showinfo("Import", "CSV-Dateien wurden importiert.")
