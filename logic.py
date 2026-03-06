import pandas as pd
from database import SessionLocal
from models import PriceReport, Vegetable, Subscription

def get_reports_as_df():
    db = SessionLocal()
    reports = db.query(PriceReport).all()
    if not reports:
        return pd.DataFrame()
    
    data = []
    for r in reports:
        data.append({
            "id": r.id,
            "veg_name": r.vegetable.name,
            "price": r.price,
            "location": r.location,
            "created_at": r.created_at,
            "lat": r.lat,
            "lon": r.lon
        })
    db.close()
    return pd.DataFrame(data)

def filter_outliers(df):
    """
    使用四分位距 (IQR) 算法排除極端報價。
    """
    if df.empty:
        return df
    
    def group_filter(group):
        if len(group) < 3:
            return group
        Q1 = group['price'].quantile(0.25)
        Q3 = group['price'].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        return group[(group['price'] >= lower_bound) & (group['price'] <= upper_bound)]

    filtered_df = df.groupby('veg_name', group_keys=False).apply(group_filter)
    return filtered_df

def get_summary_stats(df):
    if df.empty:
        return None
    
    stats = df.groupby('veg_name').agg({
        'price': ['mean', 'min', 'max', 'count']
    }).reset_index()
    stats.columns = ['蔬菜名稱', '平均價格', '最低價', '最高價', '回報次數']
    return stats

def check_subscriptions(veg_id, current_price):
    """
    檢查是否有訂閱符合低價條件。
    回傳符合的使用者清單（模擬通知）。
    """
    db = SessionLocal()
    subs = db.query(Subscription).filter(
        Subscription.veg_id == veg_id,
        Subscription.target_price >= current_price
    ).all()
    
    matched_users = [s.user.username for s in subs]
    db.close()
    return matched_users
