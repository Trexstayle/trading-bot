"""
موتور طبقه‌بندی پیوت Z-P-S
پورت DrawTrendLinesAndPivots از Pivot Trex.mq5

هر سه پیوت متوالی (P1, P2, P3) -> P2 طبقه‌بندی می‌شه:
  - l1pct     = فاصله P1->P2 به درصد ATR
  - l2pct     = فاصله P2->P3 به درصد ATR
  - has_close = آیا بین P2 و P3، close حداقل ۱۰۰٪ ATR از P2 فاصله گرفته؟

نکته: خروجی calculate_zigzag به ترتیب زمانی است (قدیمی -> جدید)،
ولی candles و atr_values به صورت newest-first هستند.

فیلتر کندلی (filter_single_candle_leg):
  پیوت حمایتی (Low) که لگ اولش فقط یک کندل صعودی است  -> حذف
  پیوت مقاومتی (High) که لگ اولش فقط یک کندل نزولی است -> حذف
"""


def _is_single_counter_candle_leg(P1, P2, candles, include_doji=False):
    """
    True اگر لگ اول (P1->P2) فقط یک کندل باشه و جهت اون کندل
    خلاف جهت لگ باشه:
      - P2 حمایتی (Low)   + کندل صعودی
      - P2 مقاومتی (High) + کندل نزولی
    include_doji=True یعنی دوجی (close == open) هم حذف بشه.
    """
    if P1['index'] != P2['index']:
        return False

    c = candles[P2['index']]
    if P2['is_high']:
        return c['close'] <= c['open'] if include_doji else c['close'] < c['open']
    return c['close'] >= c['open'] if include_doji else c['close'] > c['open']


def classify_pivots(pivots, candles, atr_values, max_scan=100,
                    filter_single_candle_leg=True, include_doji=False):
    """
    پارامترها:
        pivots: لیست پیوت‌ها از calculate_zigzag (قدیمی -> جدید)
        candles: لیست کندل‌ها (newest-first)
        atr_values: آرایه ATR (newest-first)
        max_scan: حداکثر تعداد triplet برای بررسی
        filter_single_candle_leg: فیلتر کندلی روشن/خاموش
        include_doji: دوجی هم در فیلتر حساب بشه

    خروجی: لیست دیکشنری‌ها با کلیدهای:
        pivot, type, l1pct, l2pct, has_close, atr, p3_is_candidate
    """
    classified = []
    cnt = len(pivots)
    if cnt < 3:
        return classified

    avail = cnt - 2
    to_proc = min(avail, max_scan)

    for i in range(to_proc):
        i3 = cnt - 1 - i      # جدیدترین
        i2 = i3 - 1           # وسط
        i1 = i2 - 1           # قدیمی‌تر
        if i1 < 0:
            break

        P1 = pivots[i1]
        P2 = pivots[i2]
        P3 = pivots[i3]

        # فیلتر کندلی: لگ اول تک‌کندلی و خلاف جهت
        if filter_single_candle_leg and _is_single_counter_candle_leg(
                P1, P2, candles, include_doji):
            continue

        atr_p = atr_values[P2['index']]
        if atr_p <= 1e-10:
            continue

        l1pct = (abs(P2['price'] - P1['price']) / atr_p) * 100.0
        l2pct = (abs(P3['price'] - P2['price']) / atr_p) * 100.0

        # has_close: بین P2 و P3، آیا close حداقل ۱۰۰٪ ATR از P2 فاصله گرفته؟
        has_close = False
        for bar in range(P2['index'], P3['index'] - 1, -1):
            pct = (abs(candles[bar]['close'] - P2['price']) / atr_p) * 100.0
            if pct >= 100.0:
                has_close = True
                break

        # بازه‌ها: c=[100,240)  m=[240,400)  t=>=400
        m1 = 240.0 <= l1pct < 400.0
        t1 = l1pct >= 400.0
        c2 = 100.0 <= l2pct < 240.0
        m2 = 240.0 <= l2pct < 400.0
        t2 = l2pct >= 400.0

        if m1 and c2 and has_close:
            ptype = 'Std'
        elif m1 and m2:
            ptype = 'Rev'
        elif m1 and t2:
            ptype = 'Trnd'
        elif t1 and c2 and has_close:
            ptype = 'Liq'
        else:
            continue

        classified.append({
            'pivot': P2,
            'type': ptype,
            'l1pct': round(l1pct, 2),
            'l2pct': round(l2pct, 2),
            'has_close': has_close,
            'atr': atr_p,
            # اگر True باشه، P3 هنوز تأیید نشده و طبقه‌بندی ممکنه تغییر کنه (repaint)
            'p3_is_candidate': bool(P3.get('is_candidate', False)),
        })

    return classified
