# Simplified Binance Futures Trading Bot (USDT-M)

A clean, modular Python command-line application designed to place orders (Market, Limit, and Stop-Limit) on the **Binance Futures Testnet (USDT-M)**. It features structured logging, robust input validation, exception handling, and an enhanced interactive CLI UX.

---

## Features
- **Place Orders**: Supports `MARKET`, `LIMIT`, and `STOP_LIMIT` (Bonus) order types.
- **Both Sides**: Supports `BUY` and `SELL` operations.
- **Dual Mode CLI**:
  - **Direct CLI Mode**: Pass arguments for automated script integration.
  - **Interactive Wizard Mode (Bonus)**: Simply run without arguments for a beautifully guided selection flow.
- **Detailed Logging**: Every request, signed payload, and API response is logged to `trading_bot.log` with timestamps and logging levels.
- **Time Synchronization**: Automatically offsets local computer time with the Binance server time to avoid timestamp sync issues.
- **Robust Error Handling**: Gracefully handles network failures, validation errors, and Binance API errors.

---

## Project Structure
```text
trading_bot/
  bot/
    __init__.py
    client.py          # Binance REST client wrapper
    logging_config.py  # Structured file logging setup
    orders.py          # Order validation and execution logic
    validators.py      # Input validation logic
  cli.py               # CLI entry point (Direct & Interactive modes)
  requirements.txt     # Python package requirements
  .env.example         # Example environment variables template
  trading_bot.log      # API request & response logs (generated on run)
```

---

## Installation & Setup

1. **Clone or Extract** the project folder.
2. **Navigate** into the project directory:
   ```bash
   cd python
   ```
3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Configure API Keys**:
   - Register or log in to the [Binance Futures Testnet](https://testnet.binancefuture.com) and generate API credentials.
   - Copy `.env.example` to `.env`:
     ```bash
     copy .env.example .env
     ```
   - Edit `.env` and fill in your credentials:
     ```env
     BINANCE_API_KEY=your_testnet_api_key_here
     BINANCE_API_SECRET=your_testnet_api_secret_here
     ```

---

## Usage Examples

### 1. Interactive Mode (Enhanced CLI UX)
Simply run the script without order arguments to launch the wizard:
```bash
python cli.py
```

### 2. Direct CLI Mode (Arguments)

#### MARKET Order (BUY)
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

#### LIMIT Order (SELL)
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 68500
```

#### STOP_LIMIT Order (BUY) (Bonus)
```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.001 --price 69500 --stop-price 69400
```

### Options Reference
```text
Options:
  -s, --symbol TEXT              Trading symbol (e.g. BTCUSDT).
  -d, --side [BUY|SELL|buy|sell] Order side.
  -t, --type [MARKET|LIMIT|STOP_LIMIT|market|limit|stop_limit]
                                 Order type.
  -q, --quantity TEXT            Order quantity.
  -p, --price TEXT               Limit price (required for LIMIT & STOP_LIMIT).
  -sp, --stop-price TEXT         Stop trigger price (required for STOP_LIMIT).
  -k, --api-key TEXT             Binance Testnet API Key.
  -sec, --api-secret TEXT        Binance Testnet API Secret.
  -h, --help                     Show this message and exit.
```

---

## Assumptions & Design Choices
- **API Client**: Implemented direct REST requests rather than using `python-binance` to ensure transparency, exact logging control, lightweight footprint, and to prevent version conflicts.
- **Log Files**: All requests, payloads, signatures, and responses are outputted to `trading_bot.log`. The console output is kept clean and structured.
- **Time Sync**: Testnet APIs can reject requests if local clock drift is greater than the receive window. The client automatically queries `/fapi/v1/time` on start to calculate and apply a synchronization offset to all requests.
