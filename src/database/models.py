from sqlalchemy import Column, Integer, String, Float
from src.database.connection import Base

class TrainTelemetryORM(Base):
    """ORM-модель для тренировочных данных гонок"""
    __tablename__ = 'train_telemetry'

    id = Column(Integer, primary_key=True, index=True)

    #Категориальные признаки
    driver = Column(String, nullable=False)
    compound = Column(String, nullable=False)
    race = Column(String, nullable=False)
    year = Column(Integer, nullable=False)

    #Числовые и вещественные признаки
    stint = Column(Integer, nullable=False)
    tyre_life = Column(Float, nullable=False)
    position = Column(Integer, nullable=False)
    lap_number = Column(Integer, nullable=False)
    pit_stop = Column(Integer, nullable=False)
    lap_time_s = Column(Float, nullable=False)
    lap_time_delta = Column(Float, nullable=False)
    cumulative_degradation = Column(Float, nullable=False)
    race_progress = Column(Float, nullable=False)
    position_change = Column(Float, nullable=None)

    #Целевая переменная
    pit_next_lap = Column(Integer, nullable=False)


class TestTelemetryORM(Base):
    """ORM-модель для тестовых данных"""
    __tablename__ = 'test_telemetry'

    id = Column(Integer, primary_key=True, index=True)

    driver = Column(String, nullable=False)
    compound = Column(String, nullable=False)
    race = Column(String, nullable=False)
    year = Column(Integer, nullable=False)

    stint = Column(Integer, nullable=False)
    tyre_life = Column(Float, nullable=False)
    position = Column(Integer, nullable=False)
    lap_number = Column(Integer, nullable=False)
    pit_stop = Column(Integer, nullable=False)
    lap_time_s = Column(Float, nullable=False)
    lap_time_delta = Column(Float, nullable=False)
    cumulative_degradation = Column(Float, nullable=False)
    race_progress = Column(Float, nullable=False)
    position_change = Column(Float, nullable=None)




  