from fastapi import HTTPException, status
from src.ioc import init_container
from src.pipeline.model_pipeline import F1ModelPipeline


CONTAINER = init_container()

def get_pipeline() -> F1ModelPipeline:
    pipeline = CONTAINER.resolve(F1ModelPipeline)
    if not pipeline:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                            detail='Pipeline container is not initialized')

    return pipeline