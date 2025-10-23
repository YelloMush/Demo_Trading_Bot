# Binance Futures Trading Bot

This is a simple trading bot with a GUI for interacting with the Binance Futures Testnet.

## Features

-   Check USDT account balance.
-   Place Market orders.
-   Place Stop-Limit orders.
-   Logs all actions to the UI and a `trading_bot.log` file.

## Setup Instructions

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/YelloMush/Demo_Trading_Bot.git
    cd Demo_Trading_Bot
    ```

2.  **Install the required libraries:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Set up your API keys:**
    -   Create a file named `.env` in the root of the project.
    -   Add your Binance Testnet API keys to this file in the following format:
        ```
        API_KEY="YOUR_TESTNET_API_KEY_HERE"
        API_SECRET="YOUR_TESTNET_SECRET_KEY_HERE"
        ```

4.  **Run the application:**
    ```bash
    python your_script_name.py
    ```