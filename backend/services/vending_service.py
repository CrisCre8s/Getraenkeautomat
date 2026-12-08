from database.db import transaction
from models.drink import Drink
from models.money_storage import COIN_VALUES, coins_total, empty_coin_map, format_euro
from services.database_service import DatabaseService
from services.payment_service import PaymentService


INSERT_OVERPAY_CENTS = 200


class PurchaseError(Exception):
    pass


class VendingService:
    def __init__(self) -> None:
        self.selected_drink_id: int | None = None
        self.inserted_coins = empty_coin_map()

    def list_drinks(self) -> list[Drink]:
        return DatabaseService.get_all_drinks()

    def get_selected_drink(self) -> Drink | None:
        if self.selected_drink_id is None:
            return None
        return DatabaseService.get_drink(self.selected_drink_id)

    def select_drink(self, drink_id: int) -> Drink:
        drink = DatabaseService.get_drink(drink_id)
        if drink is None:
            raise PurchaseError("Getränk wurde nicht gefunden.")
        if not drink.is_available:
            raise PurchaseError(f"{drink.name} ist ausverkauft.")
        self.selected_drink_id = drink.id
        return drink

    def insert_limit_cents(self) -> int:
        prices = [drink.price_cents for drink in self.list_drinks()]
        highest = max(prices) if prices else 0
        return highest + INSERT_OVERPAY_CENTS

    def remaining_insert_cents(self) -> int:
        return max(0, self.insert_limit_cents() - self.inserted_total())

    def can_insert_coin(self, cents_value: int) -> bool:
        if cents_value not in COIN_VALUES:
            return False
        return cents_value <= self.remaining_insert_cents()

    def insert_coin(self, cents_value: int) -> int:
        if cents_value not in COIN_VALUES:
            raise PurchaseError("Diese Münze wird nicht akzeptiert.")
        if not self.can_insert_coin(cents_value):
            raise PurchaseError(
                f"Es können höchstens {format_euro(self.insert_limit_cents())} "
                "eingeworfen werden (teuerstes Getränk + 2,00 €)."
            )
        self.inserted_coins[cents_value] += 1
        return self.inserted_total()

    def inserted_total(self) -> int:
        return coins_total(self.inserted_coins)

    def return_inserted_coins(self) -> dict[int, int]:
        returned = {value: qty for value, qty in self.inserted_coins.items() if qty}
        self.inserted_coins = empty_coin_map()
        return returned

    def cancel(self) -> dict[int, int]:
        returned = self.return_inserted_coins()
        self.selected_drink_id = None
        return returned

    def purchase(self) -> dict:
        drink = self.get_selected_drink()
        if drink is None:
            raise PurchaseError("Bitte zuerst ein Getränk auswählen.")
        if not drink.is_available:
            raise PurchaseError(f"{drink.name} ist ausverkauft.")

        paid = self.inserted_total()
        if paid < drink.price_cents:
            missing = drink.price_cents - paid
            raise PurchaseError(f"Es fehlen noch {format_euro(missing)}.")

        change_amount = paid - drink.price_cents
        change_vault = DatabaseService.get_vault("change_vault")
        change_coins = PaymentService.calculate_change(change_amount, change_vault.coins)
        if change_coins is None:
            raise PurchaseError(
                "Kein passendes Wechselgeld vorhanden. Bitte Vorgang abbrechen "
                "oder eine andere Münze einwerfen."
            )

        # Alle Buchungen des Kaufs laufen in EINER Transaktion:
        # Entweder wird alles gespeichert oder bei einem Fehler nichts.
        with transaction() as conn:
            if not DatabaseService.decrease_stock(drink.id, conn):
                raise PurchaseError(f"{drink.name} ist ausverkauft.")
            DatabaseService.add_coins("deposit_vault", self.inserted_coins, conn)
            DatabaseService.remove_coins("change_vault", change_coins, conn)
            DatabaseService.log_sale(drink, conn)

        result = {
            "drink": drink,
            "paid_cents": paid,
            "change_cents": change_amount,
            "change_coins": change_coins,
            "message": (
                f"{drink.name} ausgegeben. "
                f"Wechselgeld: {format_euro(change_amount)}."
                if change_amount
                else f"{drink.name} ausgegeben. Kein Wechselgeld."
            ),
        }
        self.inserted_coins = empty_coin_map()
        self.selected_drink_id = None
        return result
