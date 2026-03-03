# ARCH-SPEC: LOG-30 — TimesFM Predictive Engine (BEFM)

## Scope
- CREATE: `backend/app/models/bayesian.py` (BN definition and inference logic using pgmpy)
- CREATE: `backend/app/services/timesfm_service.py` (Vertex AI TimesFM integration and covariate mapping)
- CREATE: `backend/app/api/endpoints/predict.py` (FastAPI route for hybrid inference)
- CREATE: `backend/app/schemas/predict.py` (Pydantic models for PredictionRequest/Response)
- CREATE: `frontend/components/simulator/CausalSliderPanel.tsx` (Input sliders for risk factors)
- CREATE: `frontend/components/simulator/ForecastChart.tsx` (Recharts implementation for CI 95%)
- CREATE: `frontend/pages/simulator.tsx` (Main simulator page assembly)
- MODIFY: `backend/main.py` (Register prediction router)

## Logic
- **Layer 1: Bayesian Inference (`pgmpy`)**
  - Discrete Node States:
    - `managerial_quality`: {0: Low, 1: Medium, 2: High}
    - `technical_complexity`: {0: Low, 1: Medium, 2: High}
    - `external_risk`: {0: Low, 1: Medium, 2: High}
    - `performance_shift_factor` (PSF): {0: Negative (-20%), 1: Stable (0%), 2: Positive (+20%)}
  - Logic: Compute `P(PSF | managerial, technical, external)`; select state with maximum probability or weighted average.
- **Layer 2: TimesFM Integration**
  - Input: Historical time-series + PSF numerical value.
  - Covariate Mapping: Map PSF state to a constant dynamic covariate vector across the prediction horizon (e.g., PSF 'Negative' = -0.2).
  - Output: Mean forecast + 95% confidence interval bounds.
- **Frontend Sync**
  - Slider change triggers `POST /api/predict`.
  - Chart renders historical data + predicted mean + shaded area for [0.025, 0.975] quantiles.

## Constraints
- Python: Use `uv add pgmpy google-cloud-aiplatform`.
- Frontend: Use `npm install recharts`.
- Performance: BN inference + TimesFM call must return in < 2.0s.
- Numeric Precision: Use float64 for all PSF calculations to prevent rounding drift in long horizons.

## Tests
- [ ] BN Logic: Input {managerial: 0, technical: 2, external: 2} → PSF output should be 'Negative' (0).
- [ ] TimesFM Mapping: Verify PSF numerical scalar is correctly broadcasted to `dynamic_real_covariates` shape (horizon, 1).
- [ ] API Contract: `POST /predict` with sample `causalInputs` returns 200 OK with `forecast` and `confidenceInterval` arrays.
- [ ] Frontend Error: Display \"Prediction Failed\" toast if Vertex AI endpoint is unreachable.

## Boundary
- DO NOT modify: `infra/`, `docker-compose.yml`, or AlloyDB/BigQuery table schemas.
- DO NOT add: New authentication layers; use existing middleware.
- DO NOT modify: Pre-existing TimesFM base model weights (Zero-shot only).
