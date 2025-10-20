from django import template
from datetime import date, datetime
import jdatetime

register = template.Library()

def _to_date(value):
    if isinstance(value, datetime):
        return value.date()
    return value

@register.filter
def jalali(value, fmt="%Y/%m/%d"):
    if not value:
        return ""
    d = _to_date(value)
    try:
        j = jdatetime.date.fromgregorian(date=d)
        return j.strftime(fmt)
    except Exception:
        return value
