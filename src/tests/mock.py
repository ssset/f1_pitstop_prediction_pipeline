
from dataclasses import dataclass

import pandas as pd
import pytest


class MockPipelineNoModel:
    model = None


class MockPipelineSuccess:
    model = 'catboost_loaded_model_sub'

    def predict_online(self, data: dict) -> float:
        return 0.1234
    
    def run_training(self) -> None:
        pass
    

@pytest.fixture
def sample_train_data():
    return pd.DataFrame({
        'driver': ['LEC', 'LEC', 'LEC', 'VER', 'VER'],
        'race': ['Monaco', 'Monaco', 'Monaco', 'Monaco', 'Monaco'],
        'year': [2022, 2022, 2022, 2022, 2022],
        'lap_number': [1, 2, 3, 1, 2],
        'race_progress': [0.1, 0.2, 0.3, 0.1, 0.2],
        'stint': [1, 1, 1, 1, 1],
        'tyre_life': [1, 2, 3, 1, 2],
        'cumulative_degradation': [0.01, 0.02, 0.03, 0.015, 0.025],
        'compound': ['SOFT', 'SOFT', 'SOFT', 'MEDIUM', 'MEDIUM'],
        'pit_stop': [0, 0, 1, 0, 0],  # Леклер поехал на пит на 3-м круге
        'pit_next_lap': [0, 1, 0, 0, 0],
        'group_id': [1, 1, 1, 2, 2],
        'id': [10, 11, 12, 13, 14]
    })