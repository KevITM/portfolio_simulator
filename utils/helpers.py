from datetime import datetime


def parse_date(date_str: str, fmt: str = "%Y-%m-%d") -> datetime:
    return datetime.strptime(date_str, fmt)


def format_currency(value: float, symbol: str = "$") -> str:
    return f"{symbol}{value:,.2f}"
