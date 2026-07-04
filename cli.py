
import argparse

from bot.client import BinanceClient
from bot.orders import OrderManager
from bot.validators import (
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
)


def main():
    parser = argparse.ArgumentParser(
        description="Binance Futures Trading Bot"
    )

    parser.add_argument("--symbol", required=True, help="Trading symbol (e.g. BTCUSDT)")
    parser.add_argument("--side", help="BUY or SELL")
    parser.add_argument("--type", help="MARKET, LIMIT, or STOP_MARKET")
    parser.add_argument("--quantity", type=float, help="Order quantity")
    parser.add_argument("--price", type=float, help="Limit order price")
    parser.add_argument("--stop-price", type=float, help="Stop trigger price (required for STOP_MARKET)")
    parser.add_argument(
        "--check-price",
        action="store_true",
        help="Just show the current price for --symbol and exit (no order placed)",
    )

    args = parser.parse_args()

    try:
        symbol = validate_symbol(args.symbol)

        # --- Price check mode: just look up and exit ---
        if args.check_price:
            client = BinanceClient()
            current_price = client.get_current_price(symbol)
            print(f"\n{symbol} current price: {current_price} USDT")
            return

        # --- Normal order flow requires side/type/quantity ---
        if not args.side or not args.type or args.quantity is None:
            raise ValueError(
                "--side, --type, and --quantity are required unless using --check-price."
            )

        side = validate_side(args.side)
        order_type = validate_order_type(args.type)
        quantity = validate_quantity(args.quantity)

        manager = OrderManager()

        print("\n========== ORDER REQUEST ==========")
        print(f"Symbol   : {symbol}")
        print(f"Side     : {side}")
        print(f"Type     : {order_type}")
        print(f"Quantity : {quantity}")

        if order_type == "MARKET":
            response = manager.place_market_order(
                symbol,
                side,
                quantity,
            )

        elif order_type == "LIMIT":
            if args.price is None:
                raise ValueError("Price is required for LIMIT orders.")

            price = validate_price(args.price)
            print(f"Price    : {price}")

            response = manager.place_limit_order(
                symbol,
                side,
                quantity,
                price,
            )

        else:  # STOP_MARKET
            if args.stop_price is None:
                raise ValueError("Stop price is required for STOP_MARKET orders.")

            stop_price = validate_stop_price(args.stop_price)
            print(f"Stop Price : {stop_price}")

            response = manager.place_stop_market_order(
                symbol,
                side,
                quantity,
                stop_price,
            )

        print("\n========== ORDER RESPONSE ==========")
        order_id = response.get('orderId', response.get('algoId'))
        status = response.get('status', response.get('algoStatus'))
        executed_qty = response.get('executedQty', 'N/A (conditional order)')
        avg_price = response.get('avgPrice', 'N/A (conditional order)')

        print(f"Order ID      : {order_id}")
        print(f"Status        : {status}")
        print(f"Executed Qty  : {executed_qty}")
        print(f"Average Price : {avg_price}")

    except Exception as e:
        print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()