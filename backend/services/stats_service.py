from services.database_service import DatabaseService
from models.money_storage import format_euro


class StatsService:
    @staticmethod
    def get_summary() -> dict:
        sales = DatabaseService.get_sales()
        per_drink: dict[str, dict] = {}
        total_cents = 0
        for sale in sales:
            name = sale["drink_name"]
            entry = per_drink.setdefault(name, {"name": name, "count": 0, "revenue_cents": 0})
            entry["count"] += 1
            entry["revenue_cents"] += int(sale["price_cents"])
            total_cents += int(sale["price_cents"])

        ranking = sorted(per_drink.values(), key=lambda item: item["count"], reverse=True)
        return {
            "total_sales": len(sales),
            "total_revenue_cents": total_cents,
            "total_revenue_label": format_euro(total_cents),
            "per_drink": ranking,
            "recent": sales[:20],
        }
