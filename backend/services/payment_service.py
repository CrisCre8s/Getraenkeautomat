from models.money_storage import COIN_VALUES, coins_total


class PaymentService:
    @staticmethod
    def calculate_change(amount_cents: int, available: dict[int, int]) -> dict[int, int] | None:
        if amount_cents < 0:
            return None
        if amount_cents == 0:
            return {}

        dp: list[dict[int, int] | None] = [None] * (amount_cents + 1)
        dp[0] = {value: 0 for value in COIN_VALUES}

        for coin in sorted(available.keys(), reverse=True):
            quantity = available.get(coin, 0)
            if quantity <= 0 or coin > amount_cents:
                continue
            for _ in range(quantity):
                for total in range(amount_cents - coin, -1, -1):
                    current = dp[total]
                    if current is None or dp[total + coin] is not None:
                        continue
                    nxt = current.copy()
                    nxt[coin] += 1
                    dp[total + coin] = nxt

        result = dp[amount_cents]
        if result is None:
            return None
        return {value: qty for value, qty in result.items() if qty > 0}

    @staticmethod
    def can_make_change(amount_cents: int, available: dict[int, int]) -> bool:
        return PaymentService.calculate_change(amount_cents, available) is not None

    @staticmethod
    def inserted_total(coins: dict[int, int]) -> int:
        return coins_total(coins)
