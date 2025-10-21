
from datetime import date
import jdatetime

_PERSIAN_DIGITS = str.maketrans('۰۱۲۳۴۵۶۷۸۹', '0123456789')

def _normalize(s: str) -> str:

    return s.translate(_PERSIAN_DIGITS).replace('-', '/').strip()

def parse_jalali_date(s: str) -> date:
    """
    ورودی مثل '1404/07/29' یا '۱۴۰۴-۰۷-۲۹' را می‌گیرد و date میلادی برمی‌گرداند.
    """
    s = _normalize(s)
    y, m, d = map(int, s.split('/'))
    g = jdatetime.date(y, m, d).togregorian()
    return date(g.year, g.month, g.day)
