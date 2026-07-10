from sqlalchemy import Column, Integer, String, Float
from src.database.connection import Base


class TelemetryMixin(Base):
    """Базовая ORM модель"""
    __abstract__ = True
    id = Column(Integer, primary_key=True, index=True)

    driver = Column(String, nullable=False)
    compound = Column(String, nullable=False)
    race = Column(String, nullable=False)
    year = Column(Integer, nullable=False)

    # Числовые и вещественные признаки
    stint = Column(Integer, nullable=False)
    tyre_life = Column(Float, nullable=False)
    position = Column(Integer, nullable=False)
    lap_number = Column(Integer, nullable=False)
    pit_stop = Column(Integer, nullable=False)
    lap_time_s = Column(Float, nullable=False)
    lap_time_delta = Column(Float, nullable=False)
    cumulative_degradation = Column(Float, nullable=False)
    race_progress = Column(Float, nullable=False)
    position_change = Column(Float, nullable=True)

class TrainTelemetryORM(TelemetryMixin):
    """ORM-модель для тренировочных данных гонок"""
    __tablename__ = 'train_telemetry'

    #Целевая переменная
    pit_next_lap = Column(Float, nullable=False)


class TestTelemetryORM(TelemetryMixin):
    """ORM-модель для тестовых данных"""
    __tablename__ = 'test_telemetry'




  