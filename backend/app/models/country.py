from sqlalchemy import Column, String, Integer
from .base import Base

class Country(Base):
    __tablename__ = 'countries'

    cca3 = Column(String(3), primary_key=True)
    cca2 = Column(String(2), nullable=False)
    name_en = Column(String, nullable=False)
    name_es = Column(String, nullable=False)
    capital_en = Column(String, nullable=True)
    region = Column(String, nullable=False)
    subregion = Column(String, nullable=True)
    population = Column(Integer, nullable=False)
    tier = Column(Integer, nullable=False)
    flag_png = Column(String, nullable=False)
