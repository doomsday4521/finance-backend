from sqlalchemy import Column,Integer,String,Float,DateTime,ForeignKey,Enum
from sqlalchemy.orm import relationship
from app.db.database import Base
import datetime
import enum

class RecordType(str, enum.Enum):
    income = "income"
    expense = "expense"

class User(Base):
    __tablename__ = "users"
    id = Column(Integer,primary_key=True,index=True)
    name = Column(String,nullable=False)
    role = Column(String,nullable=False)
    status = Column(String,default="active")
    records = relationship("Record",back_populates="owner")


class Record(Base):
    __tablename__ = "records"
    id = Column(Integer, primary_key=True, index=True)
    amount = Column(Float, nullable=False)
    type = Column(Enum(RecordType), nullable=False) 
    category = Column(String, nullable=False)
    date = Column(DateTime, default=datetime.datetime.utcnow, index=True)
    notes = Column(String, nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"),index=True)
    owner = relationship("User", back_populates="records")
    