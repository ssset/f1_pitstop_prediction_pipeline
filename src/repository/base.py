from abc import ABC, abstractmethod
import pandas as pd

class BaseTelemetryRepository(ABC):
    """
    Абстрактный интерфейс для загрузки данных.
    """

    @abstractmethod
    def get_training_data(self) -> pd.DataFrame:
        """Выгрузка данных для обучения"""
        pass

    @abstractmethod
    def get_test_data(self) -> pd.DataFrame:
        """Выгрузка свежий данных для предсказаний пит-стопа"""
        pass