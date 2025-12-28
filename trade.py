import ccxt
import pandas as pd
import time

# =========================
# CONFIG
# =========================
API_KEY = "YOUR_API_KEY"
API_SECRET = "YOUR_API_SECRET"

SYMBOL = "BTC/USDT"
TIMEFRAME = "1m"
TRADE_AMOUNT = 0.001  # BTC amount
SHORT_MA = 10
LONG_MA = 30

# =========================
# EXCHANGE SETUP
# =========================
exchange = ccxt.binance({
    "apiKey": API_KEY,
    "secret": API_SECRET,
    "enableRateLimit": True,
    "options": {
        "defaultType": "spot"
    }
})

# =========================
# FETCH MARKET DATA
# =========================
def fetch_data():
    bars = exchange.fetch_ohlcv(SYMBOL, timeframe=TIMEFRAME, limit=100)
    df = pd.DataFrame(bars, columns=[
        "timestamp", "open", "high", "low", "close", "volume"
    ])
    df["close"] = df["close"].astype(float)
    return df

# =========================
# STRATEGY LOGIC
# =========================
def apply_strategy(df):
    df["short_ma"] = df["close"].rolling(SHORT_MA).mean()
    df["long_ma"] = df["close"].rolling(LONG_MA).mean()

    if df["short_ma"].iloc[-1] > df["long_ma"].iloc[-1]:
        return "buy"
    elif df["short_ma"].iloc[-1] < df["long_ma"].iloc[-1]:
        return "sell"
    return "hold"

# =========================
# TRADE EXECUTION
# =========================
def place_trade(signal):
    try:
        if signal == "buy":
            order = exchange.create_market_buy_order(SYMBOL, TRADE_AMOUNT)
            print("BUY ORDER EXECUTED:", order)

        elif signal == "sell":
            order = exchange.create_market_sell_order(SYMBOL, TRADE_AMOUNT)
            print("SELL ORDER EXECUTED:", order)

    except Exception as e:
        print("Trade Error:", e)

# =========================
# MAIN LOOP
# =========================
print("Trading bot started...")
while True:
    df = fetch_data()
    signal = apply_strategy(df)
    print(f"Signal: {signal}")

    if signal in ["buy", "sell"]:
        place_trade(signal)

    time.sleep(60)
