def calc_r(direction: str, entry: float, sl: float, exit_price: float, risk_amount: float = 0.0):
    """
    محاسبه PnL و ریسک به ریوارد (R)
    """
    if entry == sl or entry == 0:
        return 0.0, 0.0
    
    risk_per_unit = abs(entry - sl)
    if risk_per_unit == 0:
        return 0.0, 0.0
    
    # محاسبه اختلاف قیمت نسبت به نقطه ورود
    pnl_per_unit = (exit_price - entry) if direction.lower() == "buy" else (entry - exit_price)
    
    # محاسبه مقدار PnL نهایی بر اساس میزان ریسک تعیین شده
    if sl and risk_amount:
        pnl = (pnl_per_unit / risk_per_unit) * risk_amount
    else:
        pnl = 0.0
        
    # محاسبه R
    r = pnl_per_unit / risk_per_unit
    
    return round(pnl, 2), round(r, 2)


def calc_rr(entry: float, sl: float, tp: float):
    """
    محاسبه نسبت RR برنامه‌ریزی شده
    """
    risk = abs(entry - sl)
    reward = abs(tp - entry)
    if risk == 0:
        return 0.0
    return round(reward / risk, 2)
