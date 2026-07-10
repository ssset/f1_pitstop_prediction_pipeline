from abc import ABC, abstractmethod
from pathlib import Path
import pandas as pd


class BaseFeatureExtractor(ABC):
    @property
    @abstractmethod
    def cat_features(self) -> list[str]:
        """Список категориальных признаков"""
        ...

    @abstractmethod
    def transform(self, df: pd.DataFrame, is_train: bool = True) -> tuple[pd.DataFrame | None, pd.Series | None]:
        """Метод трансформации данных"""
        ...
    
    @abstractmethod
    def save_state(self, path: Path | str) -> None:
        """Метод для сохранения состояния данных используемых для обучения."""
        ...
    
    @abstractmethod
    def load_state(self, path: Path | str) -> None:
        """Метод для загрузки сохраненных обучающих данных."""
        ...