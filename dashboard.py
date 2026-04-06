import streamlit as st
import sqlite3
import pandas as pd

st.set_page_config(page_title="CriptoBot", layout="wide")

st.title("🚀 CriptoBot Dashboard")

conn = sqlite3.connect("data/criptobot.db")

df = pd.read_sql_query("SELECT * FROM trades ORDER BY id ASC", conn)

if df.empty:
    st.warning("Nenhum trade ainda...")
else:
    st.subheader("📊 Histórico de Trades")
    st.dataframe(df)

    # =========================
    # 💰 CÁLCULOS
    # =========================

    total_usdt = 0
    total_crypto_value = 0
    total_invested = 0

    portfolio = {}

    for _, row in df.iterrows():
        asset = row["asset"]
        price = row["price"]
        amount = row["amount"]

        if asset not in portfolio:
            portfolio[asset] = {"coin": 0, "invested": 0}

        if row["type"] == "BUY":
            portfolio[asset]["coin"] += amount / price
            portfolio[asset]["invested"] += amount
            total_invested += amount
            total_usdt -= amount

        elif row["type"] == "SELL":
            coin = portfolio[asset]["coin"]
            value = coin * price
            total_usdt += value
            portfolio[asset]["coin"] = 0

    # valor atual das criptos
    for asset, data in portfolio.items():
        if data["coin"] > 0:
            last_price = df[df["asset"] == asset]["price"].iloc[-1]
            total_crypto_value += data["coin"] * last_price

    total_balance = total_usdt + total_crypto_value

    lucro = total_balance - total_invested

    # =========================
    # 📊 MÉTRICAS
    # =========================

    st.subheader("💰 Resumo da Carteira")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("💵 USDT Disponível", f"${total_usdt:.2f}")
    col2.metric("🪙 Em Cripto", f"${total_crypto_value:.2f}")
    col3.metric("💰 Total Carteira", f"${total_balance:.2f}")

    if lucro >= 0:
        col4.metric("📈 Lucro", f"+${lucro:.2f}")
    else:
        col4.metric("📉 Prejuízo", f"${lucro:.2f}")

    # =========================
    # 📈 GRÁFICO
    # =========================

    st.subheader("📉 Evolução de Preço")
    st.line_chart(df["price"])