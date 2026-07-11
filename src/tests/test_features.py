import numpy as np
import pytest
from src.exceptions.extractor import ExtractorNotTrainedException
from src.features.extractor import F1FeatureExtractor
from src.tests.mock import sample_train_data
from src.ioc import init_container



container = init_container()

def test_extractor_calculates_features(sample_train_data):
    extractor = F1FeatureExtractor(cat_features=['compound'])
    X, y, groups = extractor.transform(sample_train_data, is_train=True)

    assert 'id' not in X.columns 
    assert 'group_id' not in X.columns
    assert 'pit_next_lap' not in X.columns

    assert y is not None
    assert groups is not None
    assert list(y) == [0, 1, 0, 0, 0]

    assert 'lap_since_pit' in X.columns
    assert extractor._deg_map is not None
    assert 'SOFT' in extractor._deg_map

def test_extractor_save_load_state_flow(sample_train_data, tmp_path):
    state_file = tmp_path / "extractor_state.json"
    extractor = F1FeatureExtractor(cat_features=['compound'])

    extractor.transform(sample_train_data, is_train=True)
    extractor.save_state(state_file)

    assert state_file.exists()

    extractor_test = F1FeatureExtractor(cat_features=['compound'])
    extractor_test.load_state(state_file)

    assert extractor_test._deg_map == extractor._deg_map

    X_test, y_test, groups = extractor_test.transform(sample_train_data, is_train=False)

    assert y_test is None
    assert 'deg_vs_compound' in X_test.columns


def test_extractor_raise_exception_if_not_trained(sample_train_data):
    extractor = F1FeatureExtractor(cat_features=['compound'])

    with pytest.raises(ExtractorNotTrainedException):
        extractor.transform(sample_train_data, is_train=False)
    
    with pytest.raises(ExtractorNotTrainedException):
        extractor.save_state("dummy_path.json")


def test_extractor_handles_missing_categorial(sample_train_data):
    sample_train_data.loc[0, 'compound'] = np.nan

    extractor = F1FeatureExtractor(cat_features=['compound'])
    X, _, _ = extractor.transform(sample_train_data, is_train=True)

    assert X.loc[0, 'compound'] == 'nan' or X.loc[0, 'compound'] == 'missing'