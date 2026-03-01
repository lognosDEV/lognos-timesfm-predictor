# Proposal: TimesFM-based Project Cost Variance Predictor

## 1. Objective
Develop a test application that visualizes project cost variance predictions. The app will compare:
1.  **Baseline BN Model:** The Bayesian Network (BN) approach proposed by Khodakarami & Abdi (2014), which models dependencies between cost items using causal factors.
2.  **TimesFM Model:** A complementary time-series foundation model (TimesFM) that predicts cost variances over time, conditioned on the same "causal factors" (exogenous variables) identified in the paper.

## 2. Research Foundation
- **Paper:** "Project cost risk analysis: A Bayesian networks approach for modeling dependencies between cost items" (Khodakarami & Abdi, 2014).
- **Core Methodology:** Integrating BN inference with traditional probabilistic risk analysis to handle common-cause correlations.
- **Key Variables:** Technology, productivity, economic conditions, market conditions, etc.

## 3. Implementation Strategy

### A. Data Synthesis
Since the original dataset is restricted/synthetic in the paper, we will:
- Reconstruct the "Simple Example" from Section 5 of the paper.
- Generate a synthetic time-series dataset ($N=100+$ steps) where cost items (e.g., Labor, Material, Equipment) are driven by shared latent factors (e.g., Inflation, Complexity).

### B. Bayesian Network (Baseline)
- Use a Python library (e.g., `pgmpy` or `pyMC`) to implement the BN described in the paper.
- Calculate the Joint Probability Distribution and resulting project cost PDF/CDF.

### C. TimesFM Predictor (New Approach)
- Use Google's `timesfm` (200M parameter foundation model).
- **Input:** Historical cost variance data.
- **Covariates:** Provide the "common causes" (e.g., Economic Index, Productivity metrics) as exogenous variables to the model.
- **Integration:** Deploy via BigQuery/AlloyDB as per the Google Cloud blog post for scalability.

### D. Visualization (Streamlit)
- Interactive dashboard to adjust "expert judgments" (causal factor states).
- Side-by-side comparison of the BN static distribution vs. TimesFM temporal prediction.
- Error/Variance metrics comparing both models against the "ground truth" synthetic data.

## 4. Proposed Stack
- **Language:** Python 3.11+
- **Forecasting:** Google `timesfm`
- **Probabilistic Modeling:** `pgmpy`
- **Backend:** Google Cloud (BigQuery/Vertex AI)
- **Frontend:** Streamlit

## 5. Next Steps
1.  Verify exact covariate support in the latest TimesFM release (Feb 2026).
2.  Define the schema for the synthetic dataset.
3.  Draft the BN graph structure based on Section 5.
