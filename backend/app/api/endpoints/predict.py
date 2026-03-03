from __future__ import annotations

import datetime as dt

from fastapi import APIRouter, HTTPException

from backend.app.models.bayesian import ProjectBayesianEngine
from backend.app.schemas.predict import (
    ConfidenceIntervalPoint,
    ForecastPoint,
    PredictionRequest,
    PredictionResponse,
)
from backend.app.services.timesfm_service import TimesFMService

router = APIRouter(tags=["predict"])


@router.post("/predict", response_model=PredictionResponse)
@router.post("/api/predict", response_model=PredictionResponse)
def predict(payload: PredictionRequest) -> PredictionResponse:
    bn_engine = ProjectBayesianEngine()
    timesfm_service = TimesFMService()

    bn_result = bn_engine.from_slider_values(
        managerial_quality=payload.causal_inputs.managerial_quality,
        technical_complexity=payload.causal_inputs.technical_complexity,
        external_risk=payload.causal_inputs.external_risk,
    )

    history_values = [point.value for point in payload.history]

    try:
        forecast = timesfm_service.forecast(
            history=history_values,
            horizon=payload.horizon,
            psf_value=float(bn_result.psf_value),
        )
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=503, detail="TimesFM endpoint unavailable") from exc

    start_date = dt.date.today()
    forecast_points: list[ForecastPoint] = []
    ci_points: list[ConfidenceIntervalPoint] = []
    for idx, mean_value in enumerate(forecast.mean):
        forecast_date = start_date + dt.timedelta(weeks=idx + 1)
        timestamp = forecast_date.isoformat()
        forecast_points.append(
            ForecastPoint(
                timestamp=timestamp,
                predictedCost=float(mean_value),
            )
        )
        ci_points.append(
            ConfidenceIntervalPoint(
                timestamp=timestamp,
                lowerBound=float(forecast.lower[idx]),
                upperBound=float(forecast.upper[idx]),
            )
        )

    bayesian_impact = {
        0: "Negative performance shift inferred from causal factors",
        1: "Stable performance shift inferred from causal factors",
        2: "Positive performance shift inferred from causal factors",
    }[bn_result.psf_state]

    return PredictionResponse(
        forecast=forecast_points,
        confidenceInterval=ci_points,
        psfState=bn_result.psf_state,
        psfValue=float(bn_result.psf_value),
        bayesianImpact=bayesian_impact,
    )
