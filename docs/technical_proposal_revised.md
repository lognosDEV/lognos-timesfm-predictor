# Technical Proposal: LOG-30 TimesFM Predictive Engine

## 1. Executive Summary
This proposal outlines the design for the Lognos TimesFM Predictor, a hybrid forecasting system that merges Google’s zero-shot time-series foundation model with a Bayesian Network (BN) framework inspired by the **Bu-Ali Sina University** research (Khodakarami & Abdi, 2014). The engine will provide probabilistic cost/schedule forecasts conditioned on qualitative risk factors (managerial, technical, and external) in addition to historical performance data.

---

## 2. Research Context

### 2.1 Google TimesFM (Foundation Model)
*   **Capabilities:** Zero-shot forecasting across diverse domains without retraining.
*   **Integration:** Leverages **BigQuery ML (AI.FORECAST)** and **AlloyDB** for high-performance operational forecasting.
*   **Latest (v2.5):** Supports context windows up to 15k points and **covariate support (XReg)**, which is critical for our complementary input model.

### 2.2 Bayesian EVM (Bu-Ali Sina University Paper)
*   **Concept:** Traditional Earned Value Management (EVM) is deterministic and backward-looking. The paper proposes using BNs to model causal relationships between project risks and performance indices (CPI/SPI).
*   **Key Factors:** Managerial quality, expert judgment, inflation, and technical complexity are modeled as parent nodes that influence the probability distribution of future costs.

---

## 3. Proposed Architecture: Bayesian-Enhanced Foundation Model (BEFM)

We propose a two-layer predictive engine:

### Layer 1: The Causal Bayesian Layer (Qualitative Inputs)
Analogous to the paper, this layer accepts "Managerial Factors," "Resource Availability," and "Market Volatility" as inputs.
*   **Implementation:** A discrete Bayesian Network that outputs a **Performance Shift Factor (PSF)**.
*   **Function:** Translates expert sentiment and external risks into a numeric multiplier for the forecast.

### Layer 2: The TimesFM Layer (Quantitative Forecast)
*   **Implementation:** TimesFM 2.5 hosted on **Vertex AI**, invoked via **AlloyDB `ai.forecast`**.
*   **Input:** Historical AC (Actual Cost), EV (Earned Value), and PV (Planned Value).
*   **Covariates:** The PSF from Layer 1 is passed as a dynamic covariate (XReg) to adjust the zero-shot trajectory based on local project conditions.

---

## 4. Backend Design (FastAPI)

### 4.1 Data Flow
1.  **Ingest:** Project time-series (Supabase) + User-defined risk sliders.
2.  **Inference (BN):** `ProjectBN` service calculates the posterior distribution of performance impact.
3.  **Predict (TimesFM):** `TimesFMEngine` sends the historical series + BN-derived covariates to the Vertex AI endpoint.
4.  **Validate:** `AI.EVALUATE` (BigQuery) runs backtesting on the last 20% of the project data to provide a "Confidence Score."

### 4.2 API Contract
```typescript
interface PredictionRequest {
  projectId: string;
  horizon: number; // e.g., 12 weeks
  causalInputs: {
    managerialQuality: number; // 0-1
    technicalComplexity: number;
    externalRisk: number;
  };
}

interface PredictionResponse {
  forecast: Array<{ timestamp: string; predictedCost: number; lowerBound: number; upperBound: number }>;
  bayesianImpact: string; // Explanation of how BN shifted the forecast
}
```

---

## 5. Frontend Design (Next.js & Tailwind)

### 5.1 "Predictive Simulator" UI
*   **Causal Slider Panel:** Left sidebar allowing users to adjust the "Bu-Ali Sina" factors (Managerial, Technical, External).
*   **Live Forecast Chart (Recharts):**
    *   *Solid Line:* Historical Cost.
    *   *Dashed Line:* Standard EVM Projection.
    *   *Shaded Area:* TimesFM-Bayesian 95% Confidence Interval.
*   **Anomaly Detection:** Visual markers for points where historical data deviates from the TimesFM "base" model, highlighting risk events.

---

## 6. Validation Plan
1.  **Backtesting:** Compare the BEFM against deterministic EVM on completed project datasets from the Lognos context library.
2.  **Sensitivity Analysis:** Verify that the TimesFM output correctly reacts to the Bayesian PSF (e.g., increasing 'External Risk' should widen the prediction interval).
3.  **Performance:** Monitor response times for the Vertex AI + BN inference loop to ensure <2s latency for the simulator UI.

---

## 7. Next Steps (Linear LOG-30)
1.  **[ ]** Setup Vertex AI Endpoint with TimesFM 2.5 (XReg enabled).
2.  **[ ]** Implement `engines/bayesian_net.py` using `pgmpy`.
3.  **[ ]** Build the "Causal Input" React component in the webapp.

**Status:** Awaiting architecture approval.
