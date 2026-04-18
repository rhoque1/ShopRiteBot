import re
from shopritebot.data.database import get_price_history

def parse_price(price_text: str) -> float | None:
    """Parse price string (e.g., '$8.48 avg/ea') to a float."""
    try:
        match = re.search(r'\$([\d.]+)', price_text)
        return float(match.group(1)) if match else None
    except (ValueError, AttributeError):
        return None

def clean_price_text(price_text: str | None) -> str:
    """Extract just the price portion from a string."""
    if not price_text:
        return "N/A"
    match = re.search(r'\$[\d.]+[^\s,]*(?:\s+(?:avg/ea|/lb|/oz|/g))?', price_text)
    return match.group(0).strip() if match else price_text

def normalize_unit_price(unit_price_text: str) -> float | None:
    """Convert any unit price to price per oz."""
    if not unit_price_text or unit_price_text == "N/A":
        return None
    try:
        match = re.search(r'\$([\d.]+)/(lb|oz|g)', unit_price_text)
        if not match:
            return None
        price = float(match.group(1))
        unit = match.group(2)
        if unit == "lb":
            return round(price / 16, 4)
        elif unit == "g":
            return round(price * 28.3495, 4)
        elif unit == "oz":
            return price
    except (ValueError, AttributeError):
        return None

def find_cheapest_items(items: list, top_n: int = 3) -> list:
    """Find the cheapest N items by package price."""
    valid_items = [item for item in items if item["price"] is not None and item["price"] > 1.0]
    return sorted(valid_items, key=lambda x: x["price"])[:top_n]

def analyze_price(product_name: str, current_price: float) -> str:
    history = get_price_history(product_name)
    if len(history) < 2:
        return "Not enough history to analyze yet"
    prices = [row[0] for row in history]
    avg = sum(prices) / len(prices)
    low = min(prices)
    if current_price <= low:
        return f"GREAT PRICE - this is the lowest we've seen (avg ${avg:.2f})"
    elif current_price <= avg:
        return f"GOOD PRICE - below average (avg ${avg:.2f}, low ${low:.2f})"
    else:
        return f"WAIT - above average (avg ${avg:.2f}, low ${low:.2f})"