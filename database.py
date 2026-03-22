from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker
import datetime

engine = create_engine('sqlite:///cards.db', connect_args={"check_same_thread": False})
Base = declarative_base()
Session = sessionmaker(bind=engine)
session = Session()


class Card(Base):
    __tablename__ = 'cards'

    id = Column(Integer, primary_key=True)
    role = Column(String(50))
    title = Column(String(100))
    content = Column(Text)
    date_added = Column(DateTime, default=datetime.datetime.utcnow)

Base.metadata.create_all(engine)