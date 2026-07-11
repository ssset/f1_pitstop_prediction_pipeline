import logging

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks

from src.api.dependencies import get_pipeline
from src.api.schemas.schemas import TelemetryRequest, PredictionResponse
from src.exceptions.database import DatabaseConnectionError
from src.exceptions.extractor import ExtractorNotTrainedException
from src.pipeline.model_pipeline import F1ModelPipeline

logger = logging.getLogger(__name__)

router = APIRouter(prefix='/telemetry', tags=['Telemetry'])

@router.post(
    "/predict",
    response_model=PredictionResponse,
    status_code=status.HTTP_200_OK,
    summary='Predict pitstop probability'
)
async def predict_pit_stop(
    telemetry_in: TelemetryRequest,
    pipeline:F1ModelPipeline = Depends(get_pipeline)):
    if not pipeline or pipeline.model is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail='Model is not load.'
        )
    try:
        current_lap_dict = telemetry_in.dict()
        probability = pipeline.predict_online(current_lap_dict)

        return PredictionResponse(
            driver=telemetry_in.driver,
            lap_number=telemetry_in.lap_number,
            pit_stop_probability=round(probability,4),
        )
    except DatabaseConnectionError as db_err:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f'DB error during request: {str(db_err)}'
        )
    except ExtractorNotTrainedException as ext_err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f'Feature extractor error: {ext_err}'
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f'An error occurred during your request: {e}'
        )
    

    
@router.post(
    "/train",
    status_code=status.HTTP_202_ACCEPTED,
    summary="Trigger model retraining in background"
)
async def train_model(
    background_tasks: BackgroundTasks,
    pipeline: F1ModelPipeline = Depends(get_pipeline)):
    if not pipeline:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail='Pipeline container is not initialized'
        )
    background_tasks.add_task(pipeline.run_training)

    return {'status': 'Training started in background. Check the logs'}