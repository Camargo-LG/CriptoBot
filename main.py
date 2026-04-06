import time
from config import (
    ASSETS,
    INITIAL_USDT,
    TRADE_AMOUNT,
    CHECK_INTERVAL,
    MIN_USDT_BALANCE,
    USE_AI,
    VERBOSE
)
from simulator import Simulator
from agent import TradingAgent
from database import create_tables, save_trade


def recalculate_avg_price(current_coin, current_avg_price, bought_quantity, bought_price):
    if bought_quantity <= 0:
        return current_avg_price

    if current_coin <= 0 or current_avg_price is None:
        return bought_price

    total_cost_before = current_coin * current_avg_price
    new_cost = bought_quantity * bought_price
    new_total_coin = current_coin + bought_quantity

    if new_total_coin <= 0:
        return None

    return (total_cost_before + new_cost) / new_total_coin


def main():
    create_tables()

    bot = Simulator(ASSETS, INITIAL_USDT)
    agent = TradingAgent() if USE_AI else None

    print("\n🚀 CRIPTOBOT (SIMULAÇÃO + IA)\n")

    try:
        while True:
            for asset in ASSETS:
                data = bot.assets[asset]
                price = bot.update_price(asset)

                if price is None or price <= 0:
                    print(f"\n⚠️ {asset} | preço inválido: {price}")
                    print("-" * 40)
                    continue

                if VERBOSE:
                    print(f"\n📊 {asset} | Preço: {price:.2f}")
                    print(f"USDT: {data['usdt']:.2f} | COIN: {data['coin']:.6f}")
                    print(f"AVG_PRICE: {data['avg_price']} | LAST_BUY: {data['last_buy_price']}")

                if USE_AI and agent is not None:
                    action, reason = agent.decide(asset, price, data)
                else:
                    action, reason = "HOLD", "IA desativada"

                print(f"🤖 Decisão: {action}")
                print(f"💡 Motivo: {reason}")

                if action == "BUY" and data["usdt"] < max(TRADE_AMOUNT, MIN_USDT_BALANCE):
                    print("⚠️ Compra ignorada: saldo insuficiente ou abaixo do mínimo.")
                    print("-" * 40)
                    continue

                if action == "BUY":
                    previous_coin = data["coin"]
                    previous_avg_price = data["avg_price"]

                    quantity_bought = bot.buy(asset, price, TRADE_AMOUNT)

                    if quantity_bought and quantity_bought > 0:
                        data["avg_price"] = recalculate_avg_price(
                            current_coin=previous_coin,
                            current_avg_price=previous_avg_price,
                            bought_quantity=quantity_bought,
                            bought_price=price
                        )

                        save_trade(
                            asset=asset,
                            trade_type="BUY",
                            price=price,
                            quantity=quantity_bought
                        )

                        print(f"✅ Compra executada | Qtd: {quantity_bought:.6f}")
                        print(f"📌 Novo preço médio: {data['avg_price']:.6f}")
                    else:
                        print("⚠️ Compra não executada pelo simulador.")

                elif action == "SELL":
                    if data["coin"] > 0:
                        quantity_sold = data["coin"]
                        avg_price = data["avg_price"]

                        success = bot.sell(asset, price)

                        if success:
                            save_trade(
                                asset=asset,
                                trade_type="SELL",
                                price=price,
                                quantity=quantity_sold,
                                avg_price=avg_price
                            )

                            data["avg_price"] = None
                            data["last_buy_price"] = None

                            print(f"✅ Venda executada | Qtd: {quantity_sold:.6f}")

                            if avg_price is not None:
                                pnl = (price - avg_price) * quantity_sold
                                print(f"💰 PnL da operação: {pnl:.2f} USDT")
                        else:
                            print("⚠️ Venda falhou no simulador.")
                    else:
                        print("⚠️ Venda ignorada: nenhuma moeda em carteira.")

                else:
                    print("⏸️ Nenhuma operação executada.")

                print("-" * 40)

            time.sleep(CHECK_INTERVAL)

    except KeyboardInterrupt:
        print("\n🛑 Simulação encerrada pelo usuário.")


if __name__ == "__main__":
    main()