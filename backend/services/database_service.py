from backend.database.db import get_connection

class DatabaseService:
    @staticmethod
    def get_all_drinks():
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM getraenke")
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    @staticmethod
    def add_drink(name: str, price: float, stock: int):
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO getraenke (name, price, stock) VALUES (?, ?, ?)")
            return cursor.lastrowid

    @staticmethod
    def update_stock(drink_id: int, new_stock: int):
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE getraenke SET bestand = ? WHERE id = ?", 
                (new_stock, drink_id)
            )