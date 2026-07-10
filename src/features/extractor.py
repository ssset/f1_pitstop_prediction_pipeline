import json
import os
from pathlib import Path

import pandas as pd

from src.exceptions.extractor import ExtractorNotTrainedException
from src.features.base import BaseFeatureExtractor

class F1FeatureExtractor(BaseFeatureExtractor):
    def __init__(self, cat_features: list[str]):
        self._cat_features = cat_features
        self._deg_map = None
        self._tyre_map = None
    
    @property
    def cat_features(self) -> list[str]:
        return self._cat_features
    

    def save_state(self, path: Path | str) -> None:
        if self._deg_map is None or self._tyre_map is None:
            raise ExtractorNotTrainedException('Cannot save state. Extractor is not trained')

        state = {
            "deg_map": self._deg_map,
            "tyre_map": self._tyre_map
        }

        with open(path, 'w', encoding='utf-8') as f:
            json.dump(state, f, indent=4, ensure_ascii=False)

    def load_state(self, path: Path | str) -> None:
        if not os.path.exists(path):
            raise ExtractorNotTrainedException('Cannot load state. State was not saved.')
        
        with open(path, 'r', encoding='utf-8') as f:
            state = json.load(f)
        
        self._deg_map = state['deg_map']
        self._tyre_map = state['tyre_map']

    def transform(self, df: pd.DataFrame, is_train: bool = True) -> tuple[pd.DataFrame | None, pd.Series | None]:
        """
        Основной метод предобработки данных.
        Принимает сырой DataFrame, подготавливает фичи и делит на X, y, groups.
        """
        data = df.copy()
        data['stint_tyrelife_cluster'] = data['tyre_life'] / (data['stint'] + 1e-5)
        data['laps_left_in_race'] = data['lap_number'] / (data['race_progress'] + 1e-5)
        data['degradation_per_stint'] = data['cumulative_degradation'] / (data['stint'] + 1e-5)

        data['lap_since_pit'] = data.groupby(['driver', 'race', 'year'])['pit_stop'].transform(lambda x: x.groupby(x.cumsum()).cumcount())

        if is_train:
            self._deg_map = data.groupby('compound')['cumulative_degradation'].mean().to_dict()
            self._tyre_map = data.groupby('compound')['tyre_life'].mean().to_dict()
        
        if self._deg_map is None or self._tyre_map is None:
            raise ExtractorNotTrainedException('Extractor was not trained on train data!')
        
        data['deg_vs_compound'] =   data['cumulative_degradation'] - data['compound'].map(self._deg_map)
        data['tyre_vs_compound_avg'] = data['tyre_life'] - data['compound'].map(self._tyre_map)

        for cat in self._cat_features:
            if cat in data.columns:
                data[cat] = data[cat].astype(str).fillna('missing')
        
        groups = data['group_id'] if 'group_id' in data.columns else None

        if is_train:
            cols_to_drop = ['id', 'group_id', 'pit_next_lap']
            X = data.drop(columns=[c for c in data.columns if c in cols_to_drop])
            y = data['pit_next_lap']
            return X, y, groups
        else:
            cols_to_drop = ['id', 'group_id']
            X_test = data.drop(columns=[c for c in data.columns if c in cols_to_drop])
            return  X_test, None, groups