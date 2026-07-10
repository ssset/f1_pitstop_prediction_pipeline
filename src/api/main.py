import logging
from contextlib import asynccontextmanager
import os
from fastapi import FastAPI

from src.api.dependencies import CONTAINER
from src.api.routes.telemetry import router as telemetry_router
from src.config import Settings
from src.pipeline.model_pipeline import F1ModelPipeline

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:

        settings: Settings = CONTAINER.resolve(Settings)
        pipeline: F1ModelPipeline = CONTAINER.resolve(F1ModelPipeline)
        
        if os.path.exists(settings.MODEL_DUMP_PATH) and os.path.exists(settings.EXTRACTOR_STATE_PATH):
            pipeline.load_model(
                model_path=settings.MODEL_DUMP_PATH,
                extractor_path=settings.EXTRACTOR_STATE_PATH
            )
            logger.info("Model successfully loaded.")
        else:
            logger.warning('Model does not have weigth. Call "run_training" method.')
        yield
    except Exception as e:
        raise e
    finally:
        logger.info('Shutting down the application.')

app = FastAPI(title='F1 Pit-Stop prediction API', version='1.0.0', lifespan=lifespan)
app.include_router(telemetry_router, prefix='/app/v1')