from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class CausalInputs(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    managerial_quality: float = Field(alias="managerialQuality", ge=0.0, le=1.0)
    technical_complexity: float = Field(alias="technicalComplexity", ge=0.0, le=1.0)
    external_risk: float = Field(alias="externalRisk", ge=0.0, le=1.0)


class HistoricalPoint(BaseModel):
    timestamp: str
    value: float


class PredictionRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    project_id: str = Field(alias="projectId")
    horizon: int = Field(gt=0, le=512)
    causal_inputs: CausalInputs = Field(alias="causalInputs")
    history: list[HistoricalPoint] = Field(default_factory=list)


class ForecastPoint(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    timestamp: str
    predicted_cost: float = Field(alias="predictedCost")


class ConfidenceIntervalPoint(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    timestamp: str
    lower_bound: float = Field(alias="lowerBound")
    upper_bound: float = Field(alias="upperBound")


class PredictionResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    forecast: list[ForecastPoint]
    confidence_interval: list[ConfidenceIntervalPoint] = Field(alias="confidenceInterval")
    psf_state: int = Field(alias="psfState")
    psf_value: float = Field(alias="psfValue")
    bayesian_impact: str = Field(alias="bayesianImpact")
