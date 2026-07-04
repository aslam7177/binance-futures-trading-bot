# Binance Futures Trading Bot (Testnet / Demo Trading, USDT-M)

A simplified Python CLI application for placing MARKET, LIMIT, and
STOP_MARKET orders on Binance Futures Testnet, with input validation,
structured logging, and a clean separation between the API layer,
order logic, validation, and the CLI.

## Project Structure

```
binance_futures_trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py           # Binance API client wrapper
│   ├── orders.py           # Order placement logic (MARKET / LIMIT / STOP_MARKET)
│   ├── validators.py       # Input validation
│   └── logging_config.py   # Logging setup
├── logs/
│   └── trading_bot.log     # Real request/response/error log from testnet runs
├── tests/
│   ├── test_orders.py
│   └── test_validators.py
├── cli.py                  # CLI entry point (argparse)
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Setup

### 1. Create a Binance Futures Testnet / Demo Trading account

Binance migrated its Futures Testnet in August 2025. The classic
`testnet.binancefuture.com` web UI is being phased out; API access for
Futures Testnet now goes through **Binance's Demo Trading** environment:

- Web UI: https://demo.binance.com
- API base URL: `https://demo-fapi.binance.com` (used internally by
  `python-binance` when `testnet=True`)

> **Note on the assignment's stated base URL:** the task specifies
> `https://testnet.binancefuture.com`. As of Binance's 2025 migration,
> that endpoint is deprecated for new API key generation. This project
> uses the current Demo Trading API (`demo-fapi.binance.com`) via
> `python-binance`'s built-in `testnet=True` flag, since that is the
> endpoint that is actually functional today. This was a deliberate,
> verified decision — not an oversight.

To get API credentials:
1. Go to https://demo.binance.com and log in / create an account.
2. Navigate to **Account → API Management**.
3. Click **Create API**, choose **System generated** (HMAC), give it a
   label (e.g. `trading_bot`), and confirm.
4. Copy the **API Key** and **Secret Key** immediately — the secret is
   only shown once.
5. Make sure **Enable Futures** is checked under API restrictions.

### 2. Clone and install dependencies

```bash
git clone <this-repo-url>
cd binance_futures_trading_bot
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS/Linux
pip install -r requirements.txt
```

### 3. Configure credentials

```bash
cp .env.example .env
```

Edit `.env` and add your keys:

```
BINANCE_API_KEY=your_api_key_here
BINANCE_API_SECRET=your_api_secret_here
```

`.env` is git-ignored and should never be committed.

## Running the Bot

**Check current price (no order placed):**
```bash
python cli.py --symbol BTCUSDT --check-price
```

**Market order:**
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

**Limit order:**
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 70000
```

**Stop-market order (bonus order type):**
```bash
python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --stop-price 60000
```

The bot works with any correctly-formatted USDT-M futures symbol
(e.g. `BTCUSDT`, `ETHUSDT`, `SOLUSDT`), not just a fixed whitelist —
symbol *format* is validated locally; symbol *existence* is validated
by the Binance API itself when the order is submitted.

Each run prints:
- an order request summary (symbol, side, type, quantity, price/stop price)
- the order response (order ID, status, executed quantity, average price)
- a clear success or error message

All requests, responses, and errors are logged to `logs/trading_bot.log`.

## Running Tests

Unit tests cover input validation and order-placement logic. The
Binance client is mocked, so tests run instantly with no real network
calls or testnet credentials required:

```bash
python -m unittest discover -v tests
```

## Design Notes

- **`bot/validators.py`** — pure functions with no side effects, easy
  to unit test in isolation. Symbol validation checks format (uppercase
  alphanumeric, 5–20 characters) rather than a hardcoded list, so any
  valid Binance Futures symbol is accepted.
- **`bot/client.py`** — the only module that talks to Binance directly.
  Wraps `python-binance`'s `Client` with `testnet=True`, and exposes a
  `get_current_price()` helper for price lookups independent of order
  placement.
- **`bot/orders.py`** — `OrderManager` places MARKET, LIMIT, and
  STOP_MARKET orders, logging every request and response, and
  re-raising `BinanceAPIException` on API failures so the CLI can
  display a clean error message.
- **`bot/logging_config.py`** — a single file handler writes all
  request/response/error activity to `logs/trading_bot.log` for
  auditing.
- **`cli.py`** — the only layer responsible for argument parsing and
  user-facing output; all business logic lives in `bot/`.

## Assumptions and Observations

- **Base URL**: uses `python-binance`'s `testnet=True` flag, which
  currently points to Binance's Demo Trading API
  (`demo-fapi.binance.com`), replacing the deprecated
  `testnet.binancefuture.com` referenced in the original task
  description (see Setup section above for details).
- **Symbol validation**: any correctly-formatted symbol is accepted
  locally; actual existence/tradability is enforced by the Binance API.
- **MARKET order response timing**: the immediate API response after
  submitting a MARKET order often shows `status: NEW` and
  `executedQty: 0.0000`, since Binance's acknowledgment can arrive
  slightly before the fill confirmation. The order does execute
  correctly — this was verified by cross-checking Binance's Trade
  History UI, which showed real fills at real prices for every MARKET
  order placed. A production version of this bot would poll
  `futures_get_order()` shortly after submission to display accurate
  fill data.
- **STOP_MARKET response shape**: STOP_MARKET orders are routed through
  Binance's Algo Orders system rather than the standard order endpoint,
  so the response contains `algoId` / `algoStatus` instead of
  `orderId` / `status`. The CLI output handles both response shapes
  and labels `executedQty`/`avgPrice` as "N/A (conditional order)"
  when a stop order hasn't triggered yet, since no fill has occurred.
- **Minimum notional value**: Binance Futures rejects orders below a
  ~$20 USDT notional value (API error code `-4164`). This is a real
  exchange rule, not a bug — the bot surfaces it as a clean error
  message rather than crashing.
- **Bonus order type**: STOP_MARKET was chosen as the third order type
  since it builds naturally on the existing MARKET order logic and is
  commonly used for stop-loss risk management.
- **`--check-price`**: an added convenience flag (not required by the
  task) that lets a user check a symbol's current price before
  deciding whether/how to place an order.

## Known Limitations / Future Improvements

- MARKET and STOP_MARKET fill data (`executedQty`, `avgPrice`) reflects
  the initial API acknowledgment, not necessarily the final fill.
  Polling `futures_get_order()` after a short delay would give more
  accurate output.
- No automatic retry logic for transient network failures.
- Single-order-per-invocation by design; not an interactive/looping CLI.

## Sample Logs

`logs/trading_bot.log` contains real request/response entries from
testnet runs, including:
- MARKET orders (BTCUSDT, ETHUSDT)
- LIMIT orders (BTCUSDT)
- STOP_MARKET orders (BTCUSDT)
- A real API rejection (`-4164`, minimum notional value) demonstrating
  exception handling in action