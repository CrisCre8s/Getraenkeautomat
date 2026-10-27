from dataclasses import dataclass

COIN_VALUES = (10, 20, 50, 100, 200)

COIN_LABELS = {
    10: "10 Cent",
    20: "20 Cent",
    50: "50 Cent",
    100: "1 Euro",
    200: "2 Euro",
}


def format_euro(cents: int) -> str:
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}{cents // 100},{cents % 100:02d} €"


def empty_coin_map() -> dict[int, int]:
    return {value: 0 for value in COIN_VALUES}


def coins_total(coins: dict[int, int]) -> int:
    return sum(value * quantity for value, quantity in coins.items())


@dataclass
class VaultState:
    coins: dict[int, int]

    @property
    def total_cents(self) -> int:
        return coins_total(self.coins)
