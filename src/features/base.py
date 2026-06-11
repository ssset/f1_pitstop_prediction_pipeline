from abc import ABC, abstractmethod
import pandas as pd


class BaseFeatureExtractor(ABC):
    @property
    @abstractmethod
    def cat_features(self) -> list[str]:
        """Список категориальных признаков"""
        pass

    @abstractmethod
    def transform(self, df: pd.DataFrame, is_train: bool = True) -> tuple[pd.DataFrame | None, pd.Series | None]:
        """Метод трансформации данных"""
        pass
