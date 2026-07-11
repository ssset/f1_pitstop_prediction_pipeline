from fastapi.testclient import TestClient
import pytest
from src.api.dependencies import get_pipeline
from src.api.main import app
from src.tests.mock import MockPipelineNoModel, MockPipelineSuccess

client = TestClient(app)


def test_predict_endpoint_returns_503_if_no_model():
    app.dependency_overrides[get_pipeline] = lambda: MockPipelineNoModel()
    fake_payload = {
        'driver': 'LEC',
        'year': 2022,
        'race': 'Monako',
        'lap_number': 4,
        'compound': 'SOFT',
        'current_lap': 2,
        'lap_time_s': 74.2,
        'position': 5,
        'stint': 3,
        'tyre_life': 4,
        'race_progress': 0.75,
        'cumulative_degradation': 0.065
    }

    response = client.post('app/v1/telemetry/predict', json=fake_payload)

    assert response.status_code == 503
    assert "Model is not load." in response.json()['detail']


def test_predict_endpoint_success():
    app.dependency_overrides[get_pipeline] = lambda: MockPipelineSuccess()

    fake_payload = {
        'driver': 'LEC', 'year': 2022, 'race': 'Monaco', 'lap_number': 4,
        'compound': 'SOFT', 'current_lap': 2, 'lap_time_s': 74.2, 'position': 5,
        'stint': 3, 'tyre_life': 4, 'race_progress': 0.75, 'cumulative_degradation': 0.065
    }
    response = client.post('app/v1/telemetry/predict', json=fake_payload)

    assert response.status_code == 200
    json_data = response.json()
    assert json_data['driver'] == 'LEC'
    assert json_data['pit_stop_probability'] == 0.1234

def predict_endpoint_validation_error():
    app.dependency_overrides[get_pipeline] = lambda: MockPipelineSuccess()
    bad_payload = {
        'driver': 'LEC',
        'year': "Not_year",  
        'race': 'Monaco',
        'lap_number': -10,   
    }
    response = client.post('app/v1/telemetry/predict', json=bad_payload)
    assert response.status_code == 422
    assert 'loc' in response.json()['detail'][0]

def test_train_model_success():
    app.dependency_overrides[get_pipeline] = lambda: MockPipelineSuccess()
    response = client.post('app/v1/telemetry/train')

    assert response.status_code == 202
    assert response.json()['status'] == 'Training started in background. Check the logs'

@pytest.fixture(autouse=True)
def cleanup():
    yield
    app.dependency_overrides.clear()