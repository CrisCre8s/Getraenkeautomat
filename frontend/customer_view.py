import tkinter as tk
from tkinter import ttk

from models.money_storage import COIN_LABELS, COIN_VALUES, format_euro
from services.vending_service import PurchaseError, VendingService


class CustomerView(ttk.Frame):
    def __init__(self, master, service: VendingService, on_open_technician, **kwargs):
        super().__init__(master, **kwargs)
        self.service = service
        self.on_open_technician = on_open_technician
        self.drink_buttons: dict[int, tk.Button] = {}
        self._build()
        self.refresh()

    def _build(self) -> None:
        self.columnconfigure(0, weight=3)
        self.columnconfigure(1, weight=2)
        self.rowconfigure(1, weight=1)

        header = ttk.Frame(self, padding=(16, 12))
        header.grid(row=0, column=0, columnspan=2, sticky="ew")
        header.columnconfigure(0, weight=1)

        ttk.Label(header, text="Getränkeautomat", style="Header.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Button(
            header,
            text="Techniker",
            command=self.on_open_technician,
            style="Nav.TButton",
        ).grid(row=0, column=1, sticky="e")

        self.drink_frame = ttk.Frame(self, padding=12)
        self.drink_frame.grid(row=1, column=0, sticky="nsew")
        for index in range(2):
            self.drink_frame.columnconfigure(index, weight=1, uniform="drinks")
        for index in range(3):
            self.drink_frame.rowconfigure(index, weight=1, uniform="drinks")

        side = ttk.Frame(self, padding=12)
        side.grid(row=1, column=1, sticky="nsew")
        side.columnconfigure(0, weight=1)
        side.rowconfigure(6, weight=1)

        ttk.Label(side, text="Auswahl", style="Section.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        self.selection_label = ttk.Label(side, text="Kein Getränk gewählt", style="Info.TLabel")
        self.selection_label.grid(row=1, column=0, sticky="ew", pady=(4, 12))

        ttk.Label(side, text="Eingezahlt", style="Section.TLabel").grid(
            row=2, column=0, sticky="w"
        )
        self.amount_label = ttk.Label(side, text=format_euro(0), style="Amount.TLabel")
        self.amount_label.grid(row=3, column=0, sticky="ew", pady=(4, 12))

        self.limit_label = ttk.Label(side, text="", style="Status.TLabel")
        self.limit_label.grid(row=4, column=0, sticky="w", pady=(0, 8))

        coins = ttk.Frame(side)
        coins.grid(row=5, column=0, sticky="ew")
        for index in range(2):
            coins.columnconfigure(index, weight=1)
        self.coin_buttons: dict[int, tk.Button] = {}
        for index, value in enumerate(COIN_VALUES):
            button = tk.Button(
                coins,
                text=COIN_LABELS[value],
                font=("Segoe UI", 14, "bold"),
                bg="#2c3e50",
                fg="white",
                activebackground="#34495e",
                activeforeground="white",
                relief="flat",
                command=lambda cents=value: self._insert_coin(cents),
            )
            button.grid(row=index // 2, column=index % 2, padx=4, pady=4, sticky="nsew", ipady=12)
            self.coin_buttons[value] = button

        self.return_button = tk.Button(
            coins,
            text="Münzen zurück",
            font=("Segoe UI", 10, "bold"),
            bg="#c0392b",
            fg="white",
            activebackground="#922b21",
            activeforeground="white",
            relief="flat",
            command=self._return_coins,
        )
        self.return_button.grid(row=3, column=0, columnspan=2, padx=4, pady=(2, 4), sticky="ew", ipady=2)

        actions = ttk.Frame(side)
        actions.grid(row=6, column=0, sticky="ew", pady=(16, 0))
        actions.columnconfigure(0, weight=1)

        self.buy_button = tk.Button(
            actions,
            text="Kaufen",
            font=("Segoe UI", 16, "bold"),
            bg="#27ae60",
            fg="white",
            activebackground="#1e8449",
            activeforeground="white",
            relief="flat",
            command=self._buy,
        )
        self.buy_button.grid(row=0, column=0, sticky="ew", ipady=14)

        self.status_label = ttk.Label(
            self,
            text="Bitte ein Getränk wählen. Es kann nur ein Getränk gleichzeitig gekauft werden.",
            style="Status.TLabel",
            wraplength=900,
        )
        self.status_label.grid(row=2, column=0, columnspan=2, sticky="ew", padx=16, pady=(0, 12))

    def refresh(self) -> None:
        drinks = self.service.list_drinks()
        for child in self.drink_frame.winfo_children():
            child.destroy()
        self.drink_buttons.clear()

        selected = self.service.selected_drink_id
        for index, drink in enumerate(drinks[:6]):
            available = drink.is_available
            bg = "#1abc9c" if drink.id == selected else ("#3498db" if available else "#95a5a6")
            text = f"{drink.name}\n{format_euro(drink.price_cents)}\n"
            text += (
                f"Bestand: {drink.stock_quantity}/{drink.max_stock}"
                if available
                else "AUSVERKAUFT"
            )
            button = tk.Button(
                self.drink_frame,
                text=text,
                font=("Segoe UI", 16, "bold"),
                bg=bg,
                fg="white",
                activebackground=bg,
                activeforeground="white",
                disabledforeground="white",
                relief="flat",
                justify="center",
                command=lambda drink_id=drink.id: self._select_drink(drink_id),
            )
            if not available:
                button.configure(state="disabled")
            button.grid(
                row=index // 2,
                column=index % 2,
                padx=8,
                pady=8,
                sticky="nsew",
            )
            self.drink_buttons[drink.id] = button

        drink = self.service.get_selected_drink()
        if drink is None:
            self.selection_label.configure(text="Kein Getränk gewählt")
        else:
            self.selection_label.configure(
                text=f"{drink.name}  ·  {format_euro(drink.price_cents)}"
            )
        self._refresh_money()

    def _refresh_money(self) -> None:
        total = self.service.inserted_total()
        limit = self.service.insert_limit_cents()
        remaining = self.service.remaining_insert_cents()
        self.amount_label.configure(text=format_euro(total))
        self.limit_label.configure(
            text=f"Maximaler Einwurf: {format_euro(limit)}  ·  noch {format_euro(remaining)}"
        )
        for value, button in self.coin_buttons.items():
            allowed = self.service.can_insert_coin(value)
            button.configure(
                state="normal" if allowed else "disabled",
                bg="#2c3e50" if allowed else "#95a5a6",
            )

    def show_status(self, message: str) -> None:
        self.status_label.configure(text=message)

    def _select_drink(self, drink_id: int) -> None:
        try:
            drink = self.service.select_drink(drink_id)
        except PurchaseError as error:
            self.show_status(str(error))
            return
        self.refresh()
        self.show_status(f"{drink.name} ausgewählt. Bitte Münzen einwerfen und anschließend kaufen.")

    def _insert_coin(self, cents_value: int) -> None:
        try:
            total = self.service.insert_coin(cents_value)
        except PurchaseError as error:
            self.show_status(str(error))
            return
        self._refresh_money()
        self.show_status(f"{COIN_LABELS[cents_value]} eingeworfen. Aktuell: {format_euro(total)}")

    def _buy(self) -> None:
        try:
            result = self.service.purchase()
        except PurchaseError as error:
            self.show_status(str(error))
            return
        self.refresh()
        change_parts = [
            f"{qty}× {COIN_LABELS[value]}"
            for value, qty in sorted(result["change_coins"].items(), reverse=True)
        ]
        extra = f" Ausgegeben: {', '.join(change_parts)}." if change_parts else ""
        self.show_status(result["message"] + extra)

    def _return_coins(self) -> None:
        returned = self.service.return_inserted_coins()
        self.refresh()
        drink = self.service.get_selected_drink()
        kept = f" Auswahl {drink.name} bleibt bestehen." if drink else ""
        if not returned:
            self.show_status("Es wurden keine Münzen eingeworfen." + kept)
            return
        parts = [
            f"{qty}× {COIN_LABELS[value]}"
            for value, qty in sorted(returned.items(), reverse=True)
        ]
        self.show_status("Rückgabe: " + ", ".join(parts) + "." + kept)
