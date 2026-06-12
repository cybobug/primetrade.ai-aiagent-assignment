import sys
from typing import Optional
from bot.client import BinanceFuturesClient, BinanceAPIError, BinanceNetworkError
from bot.validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    validate_stop_price,
)

def execute_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None,
    stop_price: Optional[str] = None,
) -> bool:
    """
    Validates the order parameters, prints a request summary, places the order via the client,
    and formats/displays the response. Returns True on success, False on failure.
    """
    try:
        # 1. Validation
        valid_symbol = validate_symbol(symbol)
        valid_side = validate_side(side)
        valid_type = validate_order_type(order_type)
        valid_quantity = validate_quantity(quantity)
        valid_price = validate_price(price, valid_type)
        valid_stop_price = validate_stop_price(stop_price, valid_type)
        
    except ValueError as e:
        print(f"\n❌ Validation Error: {e}", file=sys.stderr)
        return False

    # 2. Print Request Summary
    print("\n" + "="*50)
    print("📋 ORDER REQUEST SUMMARY")
    print("="*50)
    print(f"Symbol:     {valid_symbol}")
    print(f"Side:       {valid_side}")
    print(f"Type:       {valid_type}")
    print(f"Quantity:   {valid_quantity}")
    if valid_price is not None:
        print(f"Price:      {valid_price}")
    if valid_stop_price is not None:
        print(f"Stop Price: {valid_stop_price}")
    print("="*50)
    print("Sending order request to Binance Futures Testnet...")

    # 3. Call Client & Handle Response
    try:
        response = client.place_order(
            symbol=valid_symbol,
            side=valid_side,
            order_type=valid_type,
            quantity=valid_quantity,
            price=valid_price,
            stop_price=valid_stop_price,
        )
        
        # 4. Display Success details
        print("\n✅ ORDER PLACED SUCCESSFULLY!")
        print("="*50)
        print("📄 ORDER RESPONSE DETAILS")
        print("="*50)
        print(f"Order ID:      {response.get('orderId')}")
        print(f"Client Ord ID: {response.get('clientOrderId')}")
        print(f"Status:        {response.get('status')}")
        print(f"Orig Qty:      {response.get('origQty')}")
        print(f"Executed Qty:  {response.get('executedQty')}")
        
        # Determine average executed price if available
        avg_price = response.get('avgPrice')
        # Fallback to general price if avgPrice is not set or is '0.0000' for limit orders
        if not avg_price or float(avg_price) == 0.0:
            avg_price = response.get('price', 'N/A')
        print(f"Avg Price:     {avg_price}")
        
        print(f"Time in Force: {response.get('timeInForce')}")
        print(f"Working Type:  {response.get('workingType', 'N/A')}")
        print("="*50)
        return True

    except BinanceAPIError as e:
        print(f"\n❌ Order Placement Failed (API Error):", file=sys.stderr)
        print(f"  Error Code: {e.code}", file=sys.stderr)
        print(f"  Message:    {e.message}", file=sys.stderr)
        return False
        
    except BinanceNetworkError as e:
        print(f"\n❌ Order Placement Failed (Network Error): {e}", file=sys.stderr)
        return False
        
    except Exception as e:
        print(f"\n❌ Unexpected Error occurred: {e}", file=sys.stderr)
        return False
