"""
ابزار حذف کندل در حال تشکیل (بسته‌نشده)

قرارداد: candles[0] = جدیدترین

چرا لازم است؟
  کندل جاری هنوز بسته نشده و close آن لحظه‌ای است. اگر وارد ATR/ZigZag/classify
  بشود، ممکن است یک شدو یا حرکت موقت پیوت را زودتر از موقع تأیید کند و بعد از
  بسته شدن کندل، پیوت ناپدید شود. با این تابع فقط کندل‌های بسته استفاده می‌شوند.
"""

from datetime import datetime, timezone


def _to_epoch(t):
    """epoch ثانیه (int/float) یا datetime را به epoch ثانیه تبدیل می‌کند."""
    if isinstance(t, datetime):
        if t.tzinfo is None:
            t = t.replace(tzinfo=timezone.utc)
        return t.timestamp()
    return float(t)


def drop_forming_candle(candles, tf_seconds=None, now=None, force_drop=None):
    """
    کندل در حال تشکیل را از ابتدای لیست حذف می‌کند.

    پارامترها:
        candles: لیست newest-first
        tf_seconds: طول تایم‌فریم به ثانیه (H1=3600). برای W1/MN1 اگر مطمئن نیستید
            از force_drop استفاده کنید، چون MN1 طول ثابت ندارد.
        now: زمان فعلی هم‌مرجع با candle['time'] (مثلاً زمان سرور MT5). اگر ندهید
            از UTC سیستم استفاده می‌شود؛ اگر time کندل‌ها زمان سرور بروکر است
            حتماً now را زمان سرور بدهید.
        force_drop: True  -> همیشه کندل اول حذف شود (دیتای لایو MT5 که pos=0 فرمینگ است)
                    False -> هیچ‌وقت حذف نشود (بک‌تست روی دیتای تاریخی)
                    None  -> با مقایسه‌ی زمان تصمیم گرفته می‌شود (نیازمند tf_seconds)

    خروجی: لیست جدید (کپی کم‌هزینه؛ لیست ورودی تغییر نمی‌کند)
    """
    if not candles:
        return candles

    if force_drop is True:
        return candles[1:]
    if force_drop is False:
        return candles

    if tf_seconds is None:
        raise ValueError("tf_seconds یا force_drop باید مشخص شود")

    if now is None:
        now = datetime.now(timezone.utc).timestamp()
    else:
        now = _to_epoch(now)

    open_time = _to_epoch(candles[0]['time'])
    if open_time + tf_seconds > now:   # کندل هنوز بسته نشده
        return candles[1:]
    return candles
