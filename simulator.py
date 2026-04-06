import random


class Simulator:
    def __init__(self, assets, initial_usdt):
        self.assets = {}

        for asset in assets:
            self.assets[asset] = {
                "usdt": float(initial_usdt),
                "coin": 0.0,
                "last_buy_price": None,
                "avg_price": None,
                "price": self.get_initial_price(asset)
            }

    def get_initial_price(self, asset):
        base_prices = {
            "BTC": 27000,
            "ETH": 1800,
            "SOL": 100,
            "BNB": 300,
            "ADA": 0.5
        }
        return float(base_prices.get(asset, 100))

    def update_price(self, asset):
        if asset not in self.assets:
            raise ValueError(f"Ativo inválido: {asset}")

        change = random.uniform(-0.02, 0.02)
        self.assets[asset]["price"] *= (1 + change)

        return self.assets[asset]["price"]

    def buy(self, asset, price, usdt_amount):
        if asset not in self.assets:
            raise ValueError(f"Ativo inválido: {asset}")

        if price <= 0:
            raise ValueError("Preço inválido para compra")

        if usdt_amount <= 0:
            raise ValueError("Valor de compra deve ser maior que zero")

        if self.assets[asset]["usdt"] < usdt_amount:
            print(f"⚠️ Saldo insuficiente para comprar {asset}")
            return 0.0

        quantity = usdt_amount / price

        self.assets[asset]["usdt"] -= usdt_amount
        self.assets[asset]["coin"] += quantity
        self.assets[asset]["last_buy_price"] = price

        print(f"🟢 BUY {asset} | {quantity:.6f} @ {price:.2f}")

        return quantity

    def sell(self, asset, price):
        if asset not in self.assets:
            raise ValueError(f"Ativo inválido: {asset}")

        if price <= 0:
            raise ValueError("Preço inválido para venda")

        coin = self.assets[asset]["coin"]

        if coin <= 0:
            print(f"⚠️ Nenhuma posição em {asset} para vender")
            return False

        usdt = coin * price

        self.assets[asset]["usdt"] += usdt
        self.assets[asset]["coin"] = 0.0

        print(f"🔴 SELL {asset} | {coin:.6f} @ {price:.2f}")

        return True