from __future__ import annotations

import datetime as dt
import os
from dataclasses import dataclass

import numpy as np


@dataclass(slots=True)
class TimesFMForecast:
    mean: list[np.float64]
    lower: list[np.float64]
    upper: list[np.float64]
    covariates: list[list[float]]


class TimesFMService:
    """Vertex AI TimesFM wrapper with local fallback for dev/test."""

    def __init__(
        self,
        project: str | None = None,
        location: str | None = None,
        endpoint: str | None = None,
    ) -> None:
        self.project = project or os.getenv("VERTEX_PROJECT")
        self.location = location or os.getenv("VERTEX_LOCATION", "us-central1")
        self.endpoint = endpoint or os.getenv("TIMESFM_ENDPOINT")

    @staticmethod
    def build_dynamic_real_covariates(psf_value: float, horizon: int) -> list[list[float]]:
        scalar = np.float64(psf_value)
        cov = np.full((horizon, 1), scalar, dtype=np.float64)
        return cov.tolist()

    def forecast(
        self,
        history: list[float],
        horizon: int,
        psf_value: float,
        start_date: dt.date | None = None,
    ) -> TimesFMForecast:
        covariates = self.build_dynamic_real_covariates(psf_value=psf_value, horizon=horizon)

        # Local deterministic fallback keeps simulator operational when Vertex is unreachable.
        if not self.project or not self.endpoint:
            baseline = np.float64(history[-1] if history else 100.0)
            if len(history) > 1:
                trend = np.float64((history[-1] - history[0]) / max(len(history) - 1, 1))
            else:
                trend = np.float64(0.0)
            mean = []
            lower = []
            upper = []
            for step in range(1, horizon + 1):
                projected = baseline + (trend * np.float64(step))
                shifted = projected * (np.float64(1.0) + np.float64(psf_value))
                interval = abs(shifted) * np.float64(0.08)
                mean.append(np.float64(shifted))
                lower.append(np.float64(shifted - interval))
                upper.append(np.float64(shifted + interval))
            return TimesFMForecast(mean=mean, lower=lower, upper=upper, covariates=covariates)

        return self._vertex_forecast(
            history=history,
            horizon=horizon,
            covariates=covariates,
            start_date=start_date,
        )

    def _vertex_forecast(
        self,
        history: list[float],
        horizon: int,
        covariates: list[list[float]],
        start_date: dt.date | None,
    ) -> TimesFMForecast:
        from google.cloud import aiplatform

        if start_date is None:
            start_date = dt.date.today()

        aiplatform.init(project=self.project, location=self.location)
        endpoint_name = self.endpoint
        if endpoint_name is None:
            raise RuntimeError("TIMESFM_ENDPOINT is required for Vertex forecast")
        endpoint = aiplatform.Endpoint(endpoint_name=endpoint_name)

        instances = [
            {
                "input_timeseries": [np.float64(x).item() for x in history],
                "forecast_horizon": horizon,
                "dynamic_real_covariates": [[np.float64(v[0]).item()] for v in covariates],
                "frequency": "W",
                "start_timestamp": start_date.isoformat(),
            }
        ]

        prediction = endpoint.predict(instances=instances)
        payload = prediction.predictions[0]

        mean = [np.float64(v) for v in payload.get("mean", [])]
        lower = [np.float64(v) for v in payload.get("quantile_0.025", [])]
        upper = [np.float64(v) for v in payload.get("quantile_0.975", [])]

        # If endpoint only returns mean, synthesize CI for contract compatibility.
        if not lower or not upper:
            lower = [np.float64(v * 0.92) for v in mean]
            upper = [np.float64(v * 1.08) for v in mean]

        return TimesFMForecast(mean=mean, lower=lower, upper=upper, covariates=covariates)
