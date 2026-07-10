from pydantic import BaseModel, Field


class TelemetryRequest(BaseModel):
    driver: str = Field(..., example='LEC', description='3-letter driver code.')
    race: str = Field(..., example='Monaco', description='name of the Grand Prix.')
    year: int = Field(..., example=2022, description='Year of the race.')
    lap_number: int = Field(..., example=20, ge=1, description='Last lap.')
    compound: str = Field(..., example='SOFT', description='Tire composition.')
    current_lap: int = Field(..., example=2, description='Current lap number.')
    lap_time_s: float = Field(..., example=75.3, description='Time of last lap.')
    position: int = Field(..., example=8, description='Current position in the race.')
    stint: int = Field(..., example=1, ge=1, description='Number of current stint.')
    tyre_life: int = Field(..., example=5, description='Age of tyres in laps.')
    race_progress: float = Field(..., example=0.25, ge=0.0, le=1.0, description='Race progress from 0 to 1.')
    cumulative_degradation: float = Field(..., example=0.085, description='Cumulative tyre degradation.')


class PredictionResponse(BaseModel):
    driver: str
    lap_number: int
    pit_stop_probability: float = Field(..., description='Probability of pit-stop on next lap.')
    status: str = Field('Success', description='Status of the request.')