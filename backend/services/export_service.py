import csv
import json
from pathlib import Path

from services.database_service import DatabaseService
from models.money_storage import COIN_VALUES


class ExportService:
    @staticmethod
    def dump_all() -> dict:
        drinks = [
            {
                "id": drink.id,
                "name": drink.name,
                "price_cents": drink.price_cents,
                "stock_quantity": drink.stock_quantity,
                "max_stock": drink.max_stock,
            }
            for drink in DatabaseService.get_all_drinks()
        ]
        change = [
            {"cents_value": value, "quantity": qty}
            for value, qty in DatabaseService.get_vault("change_vault").coins.items()
        ]
        deposit = [
            {"cents_value": value, "quantity": qty}
            for value, qty in DatabaseService.get_vault("deposit_vault").coins.items()
        ]
        return {
            "drinks": drinks,
            "change_vault": change,
            "deposit_vault": deposit,
            "sales_log": DatabaseService.get_sales(),
        }

    @staticmethod
    def export_json(path: str | Path) -> None:
        target = Path(path)
        target.write_text(
            json.dumps(ExportService.dump_all(), indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    @staticmethod
    def export_csv(directory: str | Path) -> list[Path]:
        folder = Path(directory)
        folder.mkdir(parents=True, exist_ok=True)
        data = ExportService.dump_all()
        written: list[Path] = []

        drinks_path = folder / "drinks.csv"
        with drinks_path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(
                file,
                fieldnames=["id", "name", "price_cents", "stock_quantity", "max_stock"],
            )
            writer.writeheader()
            writer.writerows(data["drinks"])
        written.append(drinks_path)

        for name in ("change_vault", "deposit_vault"):
            path = folder / f"{name}.csv"
            with path.open("w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=["cents_value", "quantity"])
                writer.writeheader()
                writer.writerows(data[name])
            written.append(path)

        sales_path = folder / "sales_log.csv"
        with sales_path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(
                file,
                fieldnames=["id", "drink_id", "drink_name", "price_cents", "sold_at"],
            )
            writer.writeheader()
            writer.writerows(data["sales_log"])
        written.append(sales_path)
        return written

    @staticmethod
    def import_json(path: str | Path) -> None:
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        ExportService._import_payload(payload)

    @staticmethod
    def import_csv(directory: str | Path) -> None:
        folder = Path(directory)
        payload: dict = {}

        drinks_file = folder / "drinks.csv"
        if drinks_file.exists():
            with drinks_file.open(newline="", encoding="utf-8") as file:
                payload["drinks"] = list(csv.DictReader(file))

        for name in ("change_vault", "deposit_vault"):
            vault_file = folder / f"{name}.csv"
            if vault_file.exists():
                with vault_file.open(newline="", encoding="utf-8") as file:
                    payload[name] = list(csv.DictReader(file))

        sales_file = folder / "sales_log.csv"
        if sales_file.exists():
            with sales_file.open(newline="", encoding="utf-8") as file:
                payload["sales_log"] = list(csv.DictReader(file))

        ExportService._import_payload(payload)

    @staticmethod
    def _import_payload(payload: dict) -> None:
        if "drinks" in payload:
            DatabaseService.replace_drinks(payload["drinks"])
        if "change_vault" in payload:
            DatabaseService.replace_vault("change_vault", payload["change_vault"])
        if "deposit_vault" in payload:
            DatabaseService.replace_vault("deposit_vault", payload["deposit_vault"])
        if "sales_log" in payload:
            DatabaseService.replace_sales(payload["sales_log"])

        from database.db import get_connection

        with get_connection() as conn:
            for value in COIN_VALUES:
                conn.execute(
                    "INSERT OR IGNORE INTO change_vault (cents_value, quantity) VALUES (?, 0)",
                    (value,),
                )
                conn.execute(
                    "INSERT OR IGNORE INTO deposit_vault (cents_value, quantity) VALUES (?, 0)",
                    (value,),
                )
