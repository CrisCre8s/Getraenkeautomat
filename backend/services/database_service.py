import sqlite3

from database.db import get_connection, transaction
from models.drink import Drink
from models.money_storage import COIN_VALUES, VaultState, empty_coin_map


class DatabaseService:
    @staticmethod
    def get_all_drinks() -> list[Drink]:
        with get_connection() as conn:
            rows = conn.execute(
                """
                SELECT id, name, price_cents, stock_quantity, max_stock
                FROM drinks
                ORDER BY id
                """
            ).fetchall()
        return [DatabaseService._drink_from_row(row) for row in rows]

    @staticmethod
    def get_drink(drink_id: int) -> Drink | None:
        with get_connection() as conn:
            row = conn.execute(
                """
                SELECT id, name, price_cents, stock_quantity, max_stock
                FROM drinks
                WHERE id = ?
                """,
                (drink_id,),
            ).fetchone()
        if row is None:
            return None
        return DatabaseService._drink_from_row(row)

    @staticmethod
    def _drink_from_row(row) -> Drink:
        return Drink(
            id=row["id"],
            name=row["name"],
            price_cents=row["price_cents"],
            stock_quantity=row["stock_quantity"],
            max_stock=row["max_stock"],
        )

    @staticmethod
    def add_stock(drink_id: int, amount: int) -> int:
        drink = DatabaseService.get_drink(drink_id)
        if drink is None or amount <= 0:
            return 0
        added = min(amount, drink.free_slots)
        if added == 0:
            return 0
        with get_connection() as conn:
            conn.execute(
                """
                UPDATE drinks
                SET stock_quantity = stock_quantity + ?
                WHERE id = ?
                """,
                (added, drink_id),
            )
        return added

    @staticmethod
    def set_max_stock(drink_id: int, max_stock: int) -> None:
        max_stock = max(1, max_stock)
        with get_connection() as conn:
            conn.execute(
                """
                UPDATE drinks
                SET max_stock = ?,
                    stock_quantity = MIN(stock_quantity, ?)
                WHERE id = ?
                """,
                (max_stock, max_stock, drink_id),
            )

    @staticmethod
    def set_stock(drink_id: int, stock: int) -> None:
        drink = DatabaseService.get_drink(drink_id)
        limit = drink.max_stock if drink else stock
        with get_connection() as conn:
            conn.execute(
                "UPDATE drinks SET stock_quantity = ? WHERE id = ?",
                (max(0, min(stock, limit)), drink_id),
            )

    @staticmethod
    def decrease_stock(drink_id: int, conn: sqlite3.Connection | None = None) -> bool:
        # Ohne übergebene Verbindung: eigene Transaktion öffnen.
        # Mit Verbindung: Teil einer größeren Transaktion (z. B. beim Kauf).
        if conn is None:
            with transaction() as conn:
                return DatabaseService.decrease_stock(drink_id, conn)
        cursor = conn.execute(
            """
            UPDATE drinks
            SET stock_quantity = stock_quantity - 1
            WHERE id = ? AND stock_quantity > 0
            """,
            (drink_id,),
        )
        return cursor.rowcount == 1

    @staticmethod
    def get_vault(table_name: str) -> VaultState:
        if table_name not in {"change_vault", "deposit_vault"}:
            raise ValueError("Ungültiges Geldfach")
        coins = empty_coin_map()
        with get_connection() as conn:
            rows = conn.execute(
                f"SELECT cents_value, quantity FROM {table_name}"
            ).fetchall()
        for row in rows:
            if row["cents_value"] in coins:
                coins[row["cents_value"]] = row["quantity"]
        return VaultState(coins=coins)

    @staticmethod
    def add_coins(
        table_name: str,
        coins: dict[int, int],
        conn: sqlite3.Connection | None = None,
    ) -> None:
        if table_name not in {"change_vault", "deposit_vault"}:
            raise ValueError("Ungültiges Geldfach")
        if conn is None:
            with transaction() as conn:
                return DatabaseService.add_coins(table_name, coins, conn)
        for value, quantity in coins.items():
            if value not in COIN_VALUES or quantity == 0:
                continue
            conn.execute(
                f"""
                UPDATE {table_name}
                SET quantity = quantity + ?
                WHERE cents_value = ?
                """,
                (quantity, value),
            )

    @staticmethod
    def remove_coins(
        table_name: str,
        coins: dict[int, int],
        conn: sqlite3.Connection | None = None,
    ) -> None:
        DatabaseService.add_coins(
            table_name,
            {value: -quantity for value, quantity in coins.items()},
            conn,
        )

    @staticmethod
    def empty_deposit_vault() -> VaultState:
        emptied = DatabaseService.get_vault("deposit_vault")
        with get_connection() as conn:
            conn.execute("UPDATE deposit_vault SET quantity = 0")
        return emptied

    @staticmethod
    def log_sale(drink: Drink, conn: sqlite3.Connection | None = None) -> None:
        if conn is None:
            with transaction() as conn:
                return DatabaseService.log_sale(drink, conn)
        conn.execute(
            """
            INSERT INTO sales_log (drink_id, drink_name, price_cents)
            VALUES (?, ?, ?)
            """,
            (drink.id, drink.name, drink.price_cents),
        )

    @staticmethod
    def get_sales() -> list[dict]:
        with get_connection() as conn:
            rows = conn.execute(
                """
                SELECT id, drink_id, drink_name, price_cents, sold_at
                FROM sales_log
                ORDER BY sold_at DESC, id DESC
                """
            ).fetchall()
        return [dict(row) for row in rows]

    @staticmethod
    def replace_drinks(drinks: list[dict]) -> None:
        with get_connection() as conn:
            conn.execute("PRAGMA foreign_keys = OFF")
            conn.execute("DELETE FROM drinks")
            for drink in drinks:
                conn.execute(
                    """
                    INSERT INTO drinks (id, name, price_cents, stock_quantity, max_stock)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        drink.get("id"),
                        drink["name"],
                        int(drink["price_cents"]),
                        int(drink.get("stock_quantity") or 0),
                        int(drink.get("max_stock") or 20),
                    ),
                )

    @staticmethod
    def replace_vault(table_name: str, coins: list[dict]) -> None:
        if table_name not in {"change_vault", "deposit_vault"}:
            raise ValueError("Ungültiges Geldfach")
        with get_connection() as conn:
            conn.execute(f"UPDATE {table_name} SET quantity = 0")
            for row in coins:
                conn.execute(
                    f"""
                    UPDATE {table_name}
                    SET quantity = ?
                    WHERE cents_value = ?
                    """,
                    (int(row["quantity"]), int(row["cents_value"])),
                )

    @staticmethod
    def replace_sales(sales: list[dict]) -> None:
        with get_connection() as conn:
            conn.execute("DELETE FROM sales_log")
            for sale in sales:
                conn.execute(
                    """
                    INSERT INTO sales_log (id, drink_id, drink_name, price_cents, sold_at)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        sale.get("id"),
                        sale["drink_id"],
                        sale["drink_name"],
                        int(sale["price_cents"]),
                        sale.get("sold_at"),
                    ),
                )
