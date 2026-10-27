from dataclasses import dataclass


@dataclass
class Drink:
    id: int
    name: str
    price_cents: int
    stock_quantity: int
    max_stock: int

    @property
    def is_available(self) -> bool:
        return self.stock_quantity > 0

    @property
    def is_full(self) -> bool:
        return self.stock_quantity >= self.max_stock

    @property
    def free_slots(self) -> int:
        return max(0, self.max_stock - self.stock_quantity)
