from abc import ABC, abstractmethod
import pandas as pd

class BaseTelemetryRepository(ABC):
    """
    Абстрактный интерфейс для загрузки данных.
    """

    @abstractmethod
    def get_training_data(self) -> pd.DataFrame:
        """Выгрузка данных для обучения"""
        ...

    @abstractmethod
    def get_test_data(self) -> pd.DataFrame:
        """Выгрузка свежий данных для предсказаний пит-стопа"""
        ...

    @abstractmethod
    def get_driver_race_history(self, driver: str, race: str, year: int, current_lap: int) -> pd.DataFrame:
        """Получение истории кругов конкретного гонщика."""
        ...