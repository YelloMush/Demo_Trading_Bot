import sys
import os
import logging
from binance import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QFormLayout, 
    QLineEdit, QPushButton, QLabel, QTextEdit, QComboBox, QGroupBox
)
from PyQt6.QtGui import QFont

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("trading_bot.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

SIDE_BUY = 'BUY'
SIDE_SELL = 'SELL'
ORDER_TYPE_MARKET = 'MARKET'
ORDER_TYPE_STOP_LIMIT = 'STOP'
TIME_IN_FORCE_GTC = 'GTC'

class BasicBot:
    def __init__(self, api_key, api_secret, testnet=True):
        self.client = Client(api_key, api_secret)
        if testnet:
            self.client.API_URL = 'https://testnet.binancefuture.com/fapi'
            self.client.WAPI_URL = 'https://testnet.binancefuture.com/fapi'
            self.client.FUTURES_URL = 'https://testnet.binancefuture.com/fapi'

    def get_account_balance(self, asset='USDT'):
        return self.client.futures_account_balance()

    def place_market_order(self, symbol, side, quantity):
        return self.client.futures_create_order(
            symbol=symbol, side=side, type=ORDER_TYPE_MARKET, quantity=quantity)

    def place_stop_limit_order(self, symbol, side, quantity, price, stop_price):
        return self.client.futures_create_order(
            symbol=symbol, side=side, type=ORDER_TYPE_STOP_LIMIT,
            timeInForce=TIME_IN_FORCE_GTC, quantity=quantity, price=price, stopPrice=stop_price)

class TradingAppUI(QWidget):
    def __init__(self, bot_instance):
        super().__init__()
        self.bot = bot_instance
        self.initUI()

    def initUI(self):
        self.setWindowTitle('Binance Futures Trading Bot')
        self.setGeometry(100, 100, 500, 600)
        
        self.main_layout = QVBoxLayout()
        self.setLayout(self.main_layout)

        self.balance_group = QGroupBox("Account Balance")
        self.balance_layout = QFormLayout()
        self.balance_label = QLabel("Click 'Refresh' to get balance")
        self.balance_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        self.refresh_balance_button = QPushButton("Refresh Balance")
        self.refresh_balance_button.clicked.connect(self.update_balance)
        self.balance_layout.addRow(self.refresh_balance_button, self.balance_label)
        self.balance_group.setLayout(self.balance_layout)
        self.main_layout.addWidget(self.balance_group)

        self.market_order_group = QGroupBox("Place Market Order")
        self.market_order_layout = QFormLayout()
        self.market_symbol_input = QLineEdit("BTCUSDT")
        self.market_side_combo = QComboBox()
        self.market_side_combo.addItems(["BUY", "SELL"])
        self.market_quantity_input = QLineEdit("0.001")
        self.place_market_order_button = QPushButton("Place Market Order")
        self.place_market_order_button.clicked.connect(self.handle_market_order)
        self.market_order_layout.addRow("Symbol:", self.market_symbol_input)
        self.market_order_layout.addRow("Side:", self.market_side_combo)
        self.market_order_layout.addRow("Quantity:", self.market_quantity_input)
        self.market_order_layout.addRow(self.place_market_order_button)
        self.market_order_group.setLayout(self.market_order_layout)
        self.main_layout.addWidget(self.market_order_group)

        self.stop_limit_group = QGroupBox("Place Stop-Limit Order")
        self.stop_limit_layout = QFormLayout()
        self.sl_symbol_input = QLineEdit("BTCUSDT")
        self.sl_side_combo = QComboBox()
        self.sl_side_combo.addItems(["BUY", "SELL"])
        self.sl_quantity_input = QLineEdit("0.001")
        self.sl_price_input = QLineEdit("28000")
        self.sl_stop_price_input = QLineEdit("28500")
        self.place_sl_order_button = QPushButton("Place Stop-Limit Order")
        self.place_sl_order_button.clicked.connect(self.handle_stop_limit_order)
        self.stop_limit_layout.addRow("Symbol:", self.sl_symbol_input)
        self.stop_limit_layout.addRow("Side:", self.sl_side_combo)
        self.stop_limit_layout.addRow("Quantity:", self.sl_quantity_input)
        self.stop_limit_layout.addRow("Limit Price:", self.sl_price_input)
        self.stop_limit_layout.addRow("Stop Price:", self.sl_stop_price_input)
        self.stop_limit_layout.addRow(self.place_sl_order_button)
        self.stop_limit_group.setLayout(self.stop_limit_layout)
        self.main_layout.addWidget(self.stop_limit_group)

        self.log_box = QTextEdit()
        self.log_box.setReadOnly(True)
        self.log_box.setFont(QFont("Courier New", 9))
        self.main_layout.addWidget(QLabel("Status Log:"))
        self.main_layout.addWidget(self.log_box)

    def log_message(self, message):
        self.log_box.append(message)
        logger.info(message)

    def update_balance(self):
        try:
            self.log_message("Fetching account balance...")
            balances = self.bot.get_account_balance()
            usdt_balance = next((item for item in balances if item["asset"] == "USDT"), None)
            if usdt_balance:
                balance_str = f"{float(usdt_balance['balance']):.2f} USDT"
                self.balance_label.setText(balance_str)
                self.log_message(f"Balance updated: {balance_str}")
            else:
                self.log_message("USDT balance not found.")
        except Exception as e:
            self.log_message(f"ERROR fetching balance: {e}")

    def handle_market_order(self):
        try:
            symbol = self.market_symbol_input.text().upper()
            side = self.market_side_combo.currentText()
            quantity = float(self.market_quantity_input.text())
            self.log_message(f"Placing {side} market order for {quantity} {symbol}...")
            order = self.bot.place_market_order(symbol, side, quantity)
            self.log_message(f"SUCCESS: Market order placed. Order ID: {order['orderId']}")
        except ValueError:
            self.log_message("ERROR: Invalid quantity. Please enter a number.")
        except Exception as e:
            self.log_message(f"ERROR placing market order: {e}")

    def handle_stop_limit_order(self):
        try:
            symbol = self.sl_symbol_input.text().upper()
            side = self.sl_side_combo.currentText()
            quantity = float(self.sl_quantity_input.text())
            price = float(self.sl_price_input.text())
            stop_price = float(self.sl_stop_price_input.text())
            self.log_message(f"Placing {side} stop-limit order for {quantity} {symbol}...")
            order = self.bot.place_stop_limit_order(symbol, side, quantity, price, stop_price)
            self.log_message(f"SUCCESS: Stop-limit order placed. Order ID: {order['orderId']}")
        except ValueError:
            self.log_message("ERROR: Invalid number in one of the fields.")
        except Exception as e:
            self.log_message(f"ERROR placing stop-limit order: {e}")

if __name__ == '__main__':
    from dotenv import load_dotenv
    load_dotenv() 

    API_KEY = os.getenv("API_KEY")
    API_SECRET = os.getenv("API_SECRET")

    if not API_KEY or not API_SECRET:
        print("ERROR: API_KEY and API_SECRET not found in .env file.")
        sys.exit(1)
    
    trading_bot = BasicBot(api_key=API_KEY, api_secret=API_SECRET)
    
    app = QApplication(sys.argv)
    main_window = TradingAppUI(bot_instance=trading_bot)
    main_window.show()
    sys.exit(app.exec())