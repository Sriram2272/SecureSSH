from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
import os

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), nullable=False)
    phone_number = Column(String(20))
    otp_method = Column(String(20), default='totp')
    totp_secret = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    public_keys = relationship('PublicKey', back_populates='user', cascade='all, delete-orphan')
    otp_codes = relationship('OTPCode', back_populates='user', cascade='all, delete-orphan')
    audit_logs = relationship('AuditLog', back_populates='user', cascade='all, delete-orphan')

class PublicKey(Base):
    __tablename__ = 'public_keys'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    key_data = Column(Text, nullable=False)
    key_type = Column(String(20))
    fingerprint = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship('User', back_populates='public_keys')

class OTPCode(Base):
    __tablename__ = 'otp_codes'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    code = Column(String(10), nullable=False)
    delivery_method = Column(String(20), nullable=False)
    used = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=False)
    
    user = relationship('User', back_populates='otp_codes')

class AuditLog(Base):
    __tablename__ = 'audit_logs'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=True)
    username = Column(String(50))
    action = Column(String(50), nullable=False)
    details = Column(Text)
    ip_address = Column(String(50))
    success = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship('User', back_populates='audit_logs')

def get_db_engine():
    db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'securessh.db')
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    return create_engine(f'sqlite:///{db_path}', echo=False)

def init_db():
    engine = get_db_engine()
    Base.metadata.create_all(engine)
    return engine

def get_session():
    engine = get_db_engine()
    Session = sessionmaker(bind=engine)
    return Session()
