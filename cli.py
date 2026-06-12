import os
import sys
from typing import Optional
import click
from dotenv import load_dotenv

# Load env variables from .env if present
load_dotenv()

from bot.client import BinanceFuturesClient
from bot.orders import execute_order

# Set console encoding to UTF-8 for Windows if needed
if sys.platform.startswith("win"):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")

def get_api_credentials(api_key: Optional[str], api_secret: Optional[str]):
    """Retrieves API keys, prioritizing passed args, then env variables, then prompt."""
    key = api_key or os.getenv("BINANCE_API_KEY")
    secret = api_secret or os.getenv("BINANCE_API_SECRET")
    
    if not key or not secret:
        print("\n🔑 Binance Futures Testnet API credentials missing.")
        print("Please set BINANCE_API_KEY and BINANCE_API_SECRET in a .env file or environment.")
        
        # Interactive prompt fallback
        if not key:
            key = click.prompt("Enter your Binance Testnet API Key", type=str, hide_input=True)
        if not secret:
            secret = click.prompt("Enter your Binance Testnet API Secret", type=str, hide_input=True)
            
    return key, secret

def run_interactive_cli(api_key: str, api_secret: str):
    """Runs a beautiful interactive questionnaire flow for the user."""
    try:
        import questionary
        HAS_QUESTIONARY = True
    except ImportError:
        HAS_QUESTIONARY = False

    print("\n🚀 Starting Binance Futures Testnet Order Wizard (Interactive Mode)")
    print("-" * 60)

    if HAS_QUESTIONARY:
        symbol = questionary.text(
            "Enter Symbol (e.g. BTCUSDT, ETHUSDT):",
            default="BTCUSDT",
            validate=lambda text: len(text.strip()) > 0 or "Symbol cannot be empty"
        ).ask()
        
        side = questionary.select(
            "Select Order Side:",
            choices=["BUY", "SELL"]
        ).ask()
        
        order_type = questionary.select(
            "Select Order Type:",
            choices=["MARKET", "LIMIT", "STOP_LIMIT"]
        ).ask()
        
        quantity = questionary.text(
            "Enter Quantity:",
            validate=lambda text: len(text.strip()) > 0 or "Quantity is required"
        ).ask()
        
        price = None
        if order_type in ["LIMIT", "STOP_LIMIT"]:
            price = questionary.text(
                "Enter Limit Price:",
                validate=lambda text: len(text.strip()) > 0 or "Price is required for Limit/Stop-Limit orders"
            ).ask()
            
        stop_price = None
        if order_type == "STOP_LIMIT":
            stop_price = questionary.text(
                "Enter Stop Price (trigger price):",
                validate=lambda text: len(text.strip()) > 0 or "Stop Price is required for Stop-Limit orders"
            ).ask()
    else:
        # Fallback to standard Click prompts
        print("Note: Install 'questionary' for an enhanced interactive menu. Using standard prompts instead.")
        symbol = click.prompt("Enter Symbol (e.g., BTCUSDT)", default="BTCUSDT")
        side = click.prompt("Enter Side (BUY/SELL)", type=click.Choice(["BUY", "SELL"], case_sensitive=False))
        order_type = click.prompt("Enter Order Type (MARKET/LIMIT/STOP_LIMIT)", type=click.Choice(["MARKET", "LIMIT", "STOP_LIMIT"], case_sensitive=False))
        quantity = click.prompt("Enter Quantity", type=str)
        
        price = None
        if order_type.upper() in ["LIMIT", "STOP_LIMIT"]:
            price = click.prompt("Enter Limit Price", type=str)
            
        stop_price = None
        if order_type.upper() == "STOP_LIMIT":
            stop_price = click.prompt("Enter Stop Price", type=str)

    # Initialize client
    try:
        client = BinanceFuturesClient(api_key, api_secret)
    except Exception as e:
        print(f"\n❌ Client Initialization Failed: {e}", file=sys.stderr)
        return

    # Execute
    execute_order(
        client=client,
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
        stop_price=stop_price,
    )

@click.command(context_settings={"help_option_names": ["-h", "--help"]})
@click.option("--symbol", "-s", type=str, help="Trading symbol (e.g. BTCUSDT).")
@click.option("--side", "-d", type=click.Choice(["BUY", "SELL", "buy", "sell"]), help="Order side.")
@click.option("--type", "-t", "order_type", type=click.Choice(["MARKET", "LIMIT", "STOP_LIMIT", "market", "limit", "stop_limit"]), help="Order type.")
@click.option("--quantity", "-q", type=str, help="Order quantity.")
@click.option("--price", "-p", type=str, help="Limit price (required for LIMIT & STOP_LIMIT orders).")
@click.option("--stop-price", "-sp", type=str, help="Stop trigger price (required for STOP_LIMIT orders).")
@click.option("--api-key", "-k", type=str, help="Binance Testnet API Key.")
@click.option("--api-secret", "-sec", type=str, help="Binance Testnet API Secret.")
def main(
    symbol: Optional[str],
    side: Optional[str],
    order_type: Optional[str],
    quantity: Optional[str],
    price: Optional[str],
    stop_price: Optional[str],
    api_key: Optional[str],
    api_secret: Optional[str],
):
    """
    Binance Futures Testnet Trading Bot CLI.
    If no order arguments are specified, interactive wizard mode is launched automatically.
    """
    # 1. Resolve keys first
    try:
        resolved_key, resolved_secret = get_api_credentials(api_key, api_secret)
    except click.Abort:
        print("\nOperation cancelled by user.")
        sys.exit(1)
        
    if not resolved_key or not resolved_secret:
        print("\n❌ Error: API credentials are required to run this bot.", file=sys.stderr)
        sys.exit(1)

    # 2. Check if any order parameters were passed. If not, trigger interactive mode.
    has_any_arg = any(x is not None for x in [symbol, side, order_type, quantity, price, stop_price])
    
    if not has_any_arg:
        run_interactive_cli(resolved_key, resolved_secret)
        return

    # 3. Non-interactive CLI mode (direct arguments)
    # Ensure all required inputs for direct execution are present (validation handles details)
    try:
        client = BinanceFuturesClient(resolved_key, resolved_secret)
    except Exception as e:
        print(f"\n❌ Client Initialization Failed: {e}", file=sys.stderr)
        sys.exit(1)

    success = execute_order(
        client=client,
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
        stop_price=stop_price,
    )
    
    if not success:
        sys.exit(1)

if __name__ == "__main__":
    main()
