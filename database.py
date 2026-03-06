import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, Vegetable, User, PriceReport, Subscription

DATABASE_URL = "sqlite:///prices.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    
    # 預植 10 種指標性蔬菜
    if session.query(Vegetable).count() == 0:
        default_vegs = [
            Vegetable(name="高麗菜", unit="台斤"),
            Vegetable(name="大白菜", unit="台斤"),
            Vegetable(name="青江菜", unit="台斤"),
            Vegetable(name="空心菜", unit="台斤"),
            Vegetable(name="雞蛋", unit="盒"),
            Vegetable(name="洋蔥", unit="台斤"),
            Vegetable(name="胡蘿蔔", unit="台斤"),
            Vegetable(name="大蒜", unit="台斤"),
            Vegetable(name="番茄", unit="台斤"),
            Vegetable(name="小黃瓜", unit="台斤")
        ]
        session.add_all(default_vegs)
        
    # 建立預設測試用戶 (模擬已登入)
    if session.query(User).filter_by(username="Guest").count() == 0:
        guest_user = User(username="Guest")
        session.add(guest_user)
        
    session.commit()
    session.close()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 常用操作封裝
def add_price_report(veg_id, price, location, reporter_id, lat=None, lon=None):
    db = SessionLocal()
    report = PriceReport(
        veg_id=veg_id,
        price=price,
        location=location,
        reporter_id=reporter_id,
        lat=lat,
        lon=lon
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    db.close()
    return report

def get_latest_reports(limit=100):
    db = SessionLocal()
    reports = db.query(PriceReport).order_by(PriceReport.created_at.desc()).limit(limit).all()
    db.close()
    return reports

def get_all_vegetables():
    db = SessionLocal()
    vegs = db.query(Vegetable).all()
    db.close()
    return vegs
