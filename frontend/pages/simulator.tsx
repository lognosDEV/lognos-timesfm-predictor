import React, { useEffect, useMemo, useState } from "react";

import { CausalSliderPanel } from "../components/simulator/CausalSliderPanel";
import { ForecastChart } from "../components/simulator/ForecastChart";

type CausalInputs = {
  managerialQuality: number;
  technicalComplexity: number;
  externalRisk: number;
};

type HistoryPoint = {
  timestamp: string;
  value: number;
};

type ForecastPoint = {
  timestamp: string;
  predictedCost: number;
};

type ConfidenceIntervalPoint = {
  timestamp: string;
  lowerBound: number;
  upperBound: number;
};

type PredictionResponse = {
  forecast: ForecastPoint[];
  confidenceInterval: ConfidenceIntervalPoint[];
};

const defaultInputs: CausalInputs = {
  managerialQuality: 0.6,
  technicalComplexity: 0.5,
  externalRisk: 0.4,
};

function buildHistory(): HistoryPoint[] {
  const base = new Date("2025-01-06");
  return Array.from({ length: 24 }).map((_, idx) => {
    const pointDate = new Date(base);
    pointDate.setDate(pointDate.getDate() + idx * 7);
    return {
      timestamp: pointDate.toISOString().slice(0, 10),
      value: 95 + idx * 1.8 + Math.sin(idx / 3) * 2,
    };
  });
}

export default function SimulatorPage(): JSX.Element {
  const history = useMemo(buildHistory, []);

  const [causalInputs, setCausalInputs] = useState<CausalInputs>(defaultInputs);
  const [horizon, setHorizon] = useState<number>(12);
  const [forecast, setForecast] = useState<ForecastPoint[]>([]);
  const [confidenceInterval, setConfidenceInterval] = useState<ConfidenceIntervalPoint[]>([]);
  const [loading, setLoading] = useState<boolean>(false);
  const [errorToast, setErrorToast] = useState<string>("");

  useEffect(() => {
    let cancelled = false;

    async function requestPrediction(): Promise<void> {
      setLoading(true);
      setErrorToast("");
      try {
        const response = await fetch("/api/predict", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            projectId: "simulator-project",
            horizon,
            causalInputs,
            history,
          }),
        });

        if (!response.ok) {
          throw new Error(`Prediction request failed with ${response.status}`);
        }

        const payload: PredictionResponse = await response.json();
        if (!cancelled) {
          setForecast(payload.forecast);
          setConfidenceInterval(payload.confidenceInterval);
        }
      } catch {
        if (!cancelled) {
          setErrorToast("Prediction Failed");
          setForecast([]);
          setConfidenceInterval([]);
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    void requestPrediction();

    return () => {
      cancelled = true;
    };
  }, [causalInputs, horizon, history]);

  return (
    <main className="min-h-screen bg-slate-100 p-6">
      <div className="mx-auto flex w-full max-w-7xl flex-col gap-6 md:flex-row">
        <CausalSliderPanel
          values={causalInputs}
          onChange={setCausalInputs}
          horizon={horizon}
          onHorizonChange={setHorizon}
          loading={loading}
        />

        <section className="flex-1">
          {errorToast ? (
            <div className="mb-4 rounded border border-rose-200 bg-rose-50 px-4 py-3 text-sm font-medium text-rose-700" role="alert">
              {errorToast}
            </div>
          ) : null}

          <ForecastChart history={history} forecast={forecast} confidenceInterval={confidenceInterval} />
        </section>
      </div>
    </main>
  );
}
