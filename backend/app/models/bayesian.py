from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

PSF_STATE_TO_VALUE: dict[int, np.float64] = {
    0: np.float64(-0.2),
    1: np.float64(0.0),
    2: np.float64(0.2),
}


@dataclass(slots=True)
class BayesianResult:
    psf_state: int
    psf_value: np.float64
    probabilities: list[np.float64]


class ProjectBayesianEngine:
    """Bayesian engine for PSF inference from causal slider states."""

    def __init__(self) -> None:
        self._model: Any | None = None
        self._inference: Any | None = None
        self._init_pgmpy_model()

    def _init_pgmpy_model(self) -> None:
        try:
            from pgmpy.factors.discrete import TabularCPD
            from pgmpy.inference.ExactInference import VariableElimination
            from pgmpy.models import BayesianNetwork
        except Exception:  # noqa: BLE001
            return

        model = BayesianNetwork(
            [
                ("managerial_quality", "performance_shift_factor"),
                ("technical_complexity", "performance_shift_factor"),
                ("external_risk", "performance_shift_factor"),
            ]
        )

        managerial_cpd = TabularCPD("managerial_quality", 3, [[1 / 3], [1 / 3], [1 / 3]])
        technical_cpd = TabularCPD("technical_complexity", 3, [[1 / 3], [1 / 3], [1 / 3]])
        external_cpd = TabularCPD("external_risk", 3, [[1 / 3], [1 / 3], [1 / 3]])

        values: list[list[np.float64]] = [[], [], []]
        for managerial in range(3):
            for technical in range(3):
                for external in range(3):
                    probs = self._manual_probabilities(
                        managerial_state=managerial,
                        technical_state=technical,
                        external_state=external,
                    )
                    values[0].append(np.float64(probs[0]))
                    values[1].append(np.float64(probs[1]))
                    values[2].append(np.float64(probs[2]))

        psf_cpd = TabularCPD(
            variable="performance_shift_factor",
            variable_card=3,
            values=values,
            evidence=["managerial_quality", "technical_complexity", "external_risk"],
            evidence_card=[3, 3, 3],
        )

        model.add_cpds(managerial_cpd, technical_cpd, external_cpd, psf_cpd)
        if model.check_model():
            self._model = model
            self._inference = VariableElimination(model)

    def infer_psf(
        self, managerial_state: int, technical_state: int, external_state: int
    ) -> BayesianResult:
        if self._inference is not None:
            query = self._inference.query(
                variables=["performance_shift_factor"],
                evidence={
                    "managerial_quality": managerial_state,
                    "technical_complexity": technical_state,
                    "external_risk": external_state,
                },
                show_progress=False,
            )
            probabilities = np.asarray(query.values, dtype=np.float64)
        else:
            probabilities = self._manual_probabilities(
                managerial_state=managerial_state,
                technical_state=technical_state,
                external_state=external_state,
            )

        psf_state = int(np.argmax(probabilities))
        psf_value = PSF_STATE_TO_VALUE[psf_state]
        return BayesianResult(
            psf_state=psf_state,
            psf_value=psf_value,
            probabilities=[np.float64(prob) for prob in probabilities],
        )

    @staticmethod
    def slider_to_state(value: float, invert: bool = False) -> int:
        bounded = min(max(value, 0.0), 1.0)
        if bounded < (1 / 3):
            state = 0
        elif bounded < (2 / 3):
            state = 1
        else:
            state = 2

        # Managerial quality is protective (high quality => lower risk state).
        return 2 - state if invert else state

    def from_slider_values(
        self, managerial_quality: float, technical_complexity: float, external_risk: float
    ) -> BayesianResult:
        managerial_state = self.slider_to_state(managerial_quality, invert=True)
        technical_state = self.slider_to_state(technical_complexity)
        external_state = self.slider_to_state(external_risk)
        return self.infer_psf(
            managerial_state=managerial_state,
            technical_state=technical_state,
            external_state=external_state,
        )

    @staticmethod
    def _manual_probabilities(
        managerial_state: int, technical_state: int, external_state: int
    ) -> np.ndarray[Any, np.dtype[np.float64]]:
        risk_score = np.float64(technical_state + external_state + (2 - managerial_state))
        if risk_score <= 2.0:
            return np.asarray([0.05, 0.15, 0.80], dtype=np.float64)
        if risk_score <= 4.0:
            return np.asarray([0.15, 0.70, 0.15], dtype=np.float64)
        return np.asarray([0.80, 0.15, 0.05], dtype=np.float64)
