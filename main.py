import ccxt
import time
import os
from decimal import Decimal

# 1. Configuration
# Replace with your actual API keys and secret
# For security, consider using environment variables instead of hardcoding
api_key = os.getenv('BINANCE_API_KEY', 'YOUR_API_KEY')
api_secret = os.getenv('BINANCE_API_SECRET', 'YOUR_API_SECRET')

# Initialize Binance exchange
exchange = ccxt.binance({
    'apiKey': api_key,
    'secret': api_secret,
    'enableRateLimit': True,
    # 'options': {'defaultType': 'future'} # Uncomment for futures trading
})

symbol = 'BTC/USDT'  # Trading pair
trade_size = 0.001  # Amount of BTC to buy/sell
profit_target_percent = Decimal('1.0')  # 1% profit target
stop_loss_percent = Decimal('0.5')    # 0.5% stop loss
check_interval = 60                  # Check price every 60 seconds

# State variable to track if we are currently in a trade
in_trade = False
entry_price = Decimal('0.0')

def get_current_price(symbol):
    """Fetches the current ticker price for a symbol."""
    try:
        ticker = exchange.fetch_ticker(symbol)
        return Decimal(str(ticker['last']))
    except Exception as e:
        print(f"Error fetching price: {e}")
        return None

def place_order(symbol, side, type, amount, price=None):
    """Places a trade order on the exchange."""
    try:
        if type == 'limit':
            order = exchange.create_limit_order(symbol, side, amount, price)
        elif type == 'market':
            order = exchange.create_market_order(symbol, side, amount)
        print(f"Order placed: {side.upper()} {amount} {symbol} @ {price if price else 'Market'}")
        return order
    except Exception as e:
        print(f"Error placing order: {e}")
        return None

# 2. Main Trading Loop
print(f"Starting CryptoBot for {symbol}...")
print(f"Press Ctrl+C to stop.")

try:
    while True:
        current_price = get_current_price(symbol)
        
        if current_price is None:
            time.sleep(check_interval)
            continue

        print(f"Current Price: {current_price:.2f}")

        # --- Strategy Logic ---

        # If not in a trade, look for an entry opportunity
        if not in_trade:
            # --- SIMPLE BUY SIGNAL EXAMPLE ---
            # Replace with your own technical analysis or signals
            # This is just a placeholder for demonstration
            
            # Example: Buy if the price dips below a certain arbitrary value
            # if current_price < Decimal('25000.0'): 
            
            # Example: Always buy on the first run for testing (uncomment to test)
            if True: 
                order = place_order(symbol, 'buy', 'market', trade_size)
                if order:
                    in_trade = True
                    entry_price = current_price
                    print(f"Entered trade at: {entry_price:.2f}")
            else:
                print("Waiting for buy signal...")

        # If in a trade, monitor for exit conditions (profit or stop loss)
        else:
            # Calculate price change percentage
            price_change_percent = ((current_price - entry_price) / entry_price) * 100
            print(f"Return: {price_change_percent:.2f}%")

            # Check for take profit
            if price_change_percent >= profit_target_percent:
                print("Take profit target reached.")
                order = place_order(symbol, 'sell', 'market', trade_size)
                if order:
                    in_trade = False
                    entry_price = Decimal('0.0')
                    print("Trade closed (Profit).")

            # Check for stop loss
            elif price_change_percent <= -stop_loss_percent:
                print("Stop loss triggered.")
                order = place_order(symbol, 'sell', 'market', trade_size)
                if order:
                    in_trade = False
                    entry_price = Decimal('0.0')
                    print("Trade closed (Stop Loss).")

        time.sleep(check_interval)

except KeyboardInterrupt:
    print("\nBot stopped by user.")
except Exception as e:
    print(f"\nAn unexpected error occurred: {e}")
    # Optionally, add notification logic here (e.g., send email, Telegram message)
finally:
    # Clean up or log final state
    print("Bot shutting down.")
    # Be careful with auto-selling on exit in a real bot
