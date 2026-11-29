"""
موتور ATR سفارشی Z-P-S
پیاده‌سازی منطق TrexCalculator.mqh

قرارداد: candles[0] = جدیدترین، candles[-1] = قدیمی‌ترین
"""

_RESUM_EVERY = 1000  # هر چند قدم، جمع غلتان از نو محاسبه می‌شه تا خطای شناور جمع نشه


def _true_range(candles):
    """محاسبه True Range برای هر کندل."""
    n = len(candles)
    tr = [0.0] * n
    for i in range(n):
        h = candles[i]['high']
        l = candles[i]['low']
        if i == n - 1:  # قدیمی‌ترین کندل، close قبلی نداریم
            tr[i] = h - l
        else:
            prev_close = candles[i + 1]['close']
            tr[i] = max(h - l, abs(h - prev_close), abs(l - prev_close))
    return tr


def _sma_atr(tr, period):
    """
    ATR به روش iATR متاتریدر: میانگین ساده‌ی TR در `period` کندل
    (خود کندل + قدیمی‌تر‌ها). پیچیدگی O(n) با جمع غلتان.
    """
    n = len(tr)
    atr = [0.0] * n
    if period <= 0 or n < period:
        return atr

    start = n - period
    s = sum(tr[start:n])
    atr[start] = s / period
    steps = 0
    for i in range(start - 1, -1, -1):
        steps += 1
        if steps % _RESUM_EVERY == 0:
            s = sum(tr[i:i + period])
        else:
            s += tr[i] - tr[i + period]
        atr[i] = s / period
    return atr


def custom_atr(candles, tf=None):
    """
    ATR سفارشی Z-P-S:
      - W1:  (ATR22*1.028 + ATR55 + ATR89 + ATR178*0.94) / 4
      - MN1: (ATR24*1.01  + ATR55*0.97 + ATR89*0.93) / 3
      - سایر TFها: (ATR55 + ATR89 + ATR264) / 3
      - fallback: ATR14 (وقتی کندل کافی برای فرمول اصلی نیست)
    """
    n = len(candles)
    tr = _true_range(candles)
    atr14 = _sma_atr(tr, 14)

    if tf == 'W1':
        a22 = _sma_atr(tr, 22)
        a55 = _sma_atr(tr, 55)
        a89 = _sma_atr(tr, 89)
        a178 = _sma_atr(tr, 178)
        result = [0.0] * n
        for i in range(n):
            if n > 178 + i and a22[i] > 0 and a55[i] > 0 and a89[i] > 0 and a178[i] > 0:
                result[i] = (a22[i] * 1.028 + a55[i] + a89[i] + a178[i] * 0.94) / 4.0
            else:
                result[i] = atr14[i]
        return result

    if tf == 'MN1':
        a24 = _sma_atr(tr, 24)
        a55 = _sma_atr(tr, 55)
        a89 = _sma_atr(tr, 89)
        result = [0.0] * n
        for i in range(n):
            if n > 89 + i and a24[i] > 0 and a55[i] > 0 and a89[i] > 0:
                result[i] = (a24[i] * 1.01 + a55[i] * 0.97 + a89[i] * 0.93) / 3.0
            else:
                result[i] = atr14[i]
        return result

    # حالت استاندارد (M5، M15، H1، ...)
    a55 = _sma_atr(tr, 55)
    a89 = _sma_atr(tr, 89)
    a264 = _sma_atr(tr, 264)
    result = [0.0] * n
    for i in range(n):
        if n > 264 + i and a55[i] > 0 and a89[i] > 0 and a264[i] > 0:
            result[i] = (a55[i] + a89[i] + a264[i]) / 3.0
        else:
            result[i] = atr14[i]
    return result
