from database import init_db, add_price_report, SessionLocal
from models import User, Vegetable, Subscription, PriceReport
from logic import check_subscriptions, get_reports_as_df, filter_outliers

def test_full_flow():
    print("開始整合測試...")
    init_db()
    db = SessionLocal()
    
    # 1. 取得測試資料
    guest = db.query(User).filter_by(username="Guest").first()
    cabbage = db.query(Vegetable).filter_by(name="高麗菜").first()
    
    # 2. 設定訂閱：當高麗菜低於 30 元時通知
    print(f"設定訂閱：高麗菜目標價 30 元")
    sub = Subscription(user_id=guest.id, veg_id=cabbage.id, target_price=30.0)
    db.add(sub)
    db.commit()
    
    # 3. 模擬回報：報價 25 元
    print("模擬報價：高麗菜 25 元")
    add_price_report(cabbage.id, 25.0, "測試市場", guest.id)
    
    # 4. 驗證提醒邏輯
    matched = check_subscriptions(cabbage.id, 25.0)
    print(f"符合提醒的使用者: {matched}")
    assert "Guest" in matched
    
    # 5. 驗證異常值過濾
    print("新增極端報價：高麗菜 999 元")
    add_price_report(cabbage.id, 999.0, "黑心商家", guest.id)
    add_price_report(cabbage.id, 26.0, "市場 A", guest.id)
    add_price_report(cabbage.id, 24.0, "市場 B", guest.id)
    
    df = get_reports_as_df()
    clean_df = filter_outliers(df)
    
    print(f"原始資料筆數: {len(df)}")
    print(f"清洗後資料筆數: {len(clean_df)}")
    
    # 檢查 999 是否被濾除 (IQR 應該會濾掉它)
    has_outlier = 999.0 in clean_df['price'].values
    print(f"清洗後是否包含極端報價 999: {has_outlier}")
    assert has_outlier == False
    
    print("所有測試通過！")
    db.close()

if __name__ == "__main__":
    test_full_flow()
