from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
from django import template
import os

register = template.Library()


def _get_php_rate() -> Decimal:
    raw = os.environ.get('EXCHANGE_RATE_PHP', '56')
    try:
        rate = Decimal(raw)
        if rate <= 0:
            return Decimal('56')
        return rate
    except (InvalidOperation, TypeError):
        return Decimal('56')


def _to_decimal(value) -> Decimal:
    if isinstance(value, Decimal):
        return value
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError):
        return Decimal('0')


@register.filter(name='currency_php')
def currency_php(value) -> str:
    amount = _to_decimal(value)
    rate = _get_php_rate()
    php = (amount * rate).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    # Format with thousands separators
    formatted = f"{php:,.2f}"
    return f"₱{formatted}"
