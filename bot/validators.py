import re

def validate_symbol(symbol: str) -> str:
    """
    Validates trading symbol. Should be uppercase, alphanumeric (e.g. BTCUSDT).
    """
    if not symbol:
        raise ValueError("Symbol is required.")
    
    symbol_clean = symbol.strip().upper()
    if not re.match(r"^[A-Z0-9]{3,12}$", symbol_clean):
        raise ValueError(f"Invalid symbol format: '{symbol}'. Must be alphanumeric and 3-12 characters long.")
    
    return symbol_clean

def validate_side(side: str) -> str:
    """
    Validates side. Must be BUY or SELL.
    """
    if not side:
        raise ValueError("Order side is required.")
    
    side_clean = side.strip().upper()
    if side_clean not in ["BUY", "SELL"]:
        raise ValueError(f"Invalid side: '{side}'. Must be BUY or SELL.")
    
    return side_clean

def validate_order_type(order_type: str) -> str:
    """
    Validates order type. Must be MARKET, LIMIT, or STOP_LIMIT.
    """
    if not order_type:
        raise ValueError("Order type is required.")
    
    type_clean = order_type.strip().upper()
    if type_clean not in ["MARKET", "LIMIT", "STOP_LIMIT"]:
        raise ValueError(f"Invalid order type: '{order_type}'. Must be MARKET, LIMIT, or STOP_LIMIT.")
    
    return type_clean

def validate_quantity(quantity: str) -> float:
    """
    Validates quantity. Must be a positive float.
    """
    if not quantity:
        raise ValueError("Quantity is required.")
    
    try:
        qty_val = float(quantity)
    except ValueError:
        raise ValueError(f"Invalid quantity: '{quantity}'. Must be a valid number.")
    
    if qty_val <= 0:
        raise ValueError("Quantity must be greater than zero.")
    
    return qty_val

def validate_price(price: str, order_type: str) -> float:
    """
    Validates price. Must be a positive float. Required for LIMIT and STOP_LIMIT orders.
    """
    if order_type in ["LIMIT", "STOP_LIMIT"]:
        if not price:
            raise ValueError(f"Price is required for {order_type} orders.")
        
        try:
            price_val = float(price)
        except ValueError:
            raise ValueError(f"Invalid price: '{price}'. Must be a valid number.")
        
        if price_val <= 0:
            raise ValueError("Price must be greater than zero.")
        
        return price_val
    else:
        # For MARKET orders, price is not allowed/required
        if price is not None and str(price).strip() != "":
            raise ValueError("Price should not be specified for MARKET orders.")
        return None

def validate_stop_price(stop_price: str, order_type: str) -> float:
    """
    Validates stop price. Required for STOP_LIMIT orders.
    """
    if order_type == "STOP_LIMIT":
        if not stop_price:
            raise ValueError("Stop Price is required for STOP_LIMIT orders.")
        
        try:
            stop_val = float(stop_price)
        except ValueError:
            raise ValueError(f"Invalid stop price: '{stop_price}'. Must be a valid number.")
        
        if stop_val <= 0:
            raise ValueError("Stop price must be greater than zero.")
        
        return stop_val
    else:
        if stop_price is not None and str(stop_price).strip() != "":
            raise ValueError("Stop Price should only be specified for STOP_LIMIT orders.")
        return None
