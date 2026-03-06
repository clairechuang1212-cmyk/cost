from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    role = Column(String(20), default='user')  # user, admin
    created_at = Column(DateTime, default=datetime.utcnow)

    reports = relationship("PriceReport", back_populates="reporter")
    subscriptions = relationship("Subscription", back_populates="user")

class Vegetable(Base):
    __tablename__ = 'vegetables'
    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False)
    unit = Column(String(20), nullable=False)  # 如：台斤, 顆, 盒

    reports = relationship("PriceReport", back_populates="vegetable")
    subscriptions = relationship("Subscription", back_populates="vegetable")

class PriceReport(Base):
    __tablename__ = 'price_reports'
    id = Column(Integer, primary_key=True)
    veg_id = Column(Integer, ForeignKey('vegetables.id'), nullable=False)
    price = Column(Float, nullable=False)
    location = Column(String(100), nullable=False)
    lat = Column(Float)
    lon = Column(Float)
    reporter_id = Column(Integer, ForeignKey('users.id'))
    created_at = Column(DateTime, default=datetime.utcnow)

    vegetable = relationship("Vegetable", back_populates="reports")
    reporter = relationship("User", back_populates="reports")

class Subscription(Base):
    __tablename__ = 'subscriptions'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    veg_id = Column(Integer, ForeignKey('vegetables.id'), nullable=False)
    target_price = Column(Float, nullable=False)

    user = relationship("User", back_populates="subscriptions")
    vegetable = relationship("Vegetable", back_populates="subscriptions")
