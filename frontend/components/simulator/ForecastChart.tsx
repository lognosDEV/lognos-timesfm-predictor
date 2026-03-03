import React from "react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  Legend,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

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

type ForecastChartProps = {
  history: HistoryPoint[];
  forecast: ForecastPoint[];
  confidenceInterval: ConfidenceIntervalPoint[];
};

type ChartRow = {
  timestamp: string;
  historical?: number;
  predicted?: number;
  lower?: number;
  upper?: number;
};

export function ForecastChart({ history, forecast, confidenceInterval }: ForecastChartProps): JSX.Element {
  const byDate = new Map<string, ChartRow>();

  history.forEach((point) => {
    byDate.set(point.timestamp, {
      ...(byDate.get(point.timestamp) ?? { timestamp: point.timestamp }),
      historical: point.value,
    });
  });

  forecast.forEach((point) => {
    byDate.set(point.timestamp, {
      ...(byDate.get(point.timestamp) ?? { timestamp: point.timestamp }),
      predicted: point.predictedCost,
    });
  });

  confidenceInterval.forEach((point) => {
    byDate.set(point.timestamp, {
      ...(byDate.get(point.timestamp) ?? { timestamp: point.timestamp }),
      lower: point.lowerBound,
      upper: point.upperBound,
    });
  });

  const data = Array.from(byDate.values()).sort((a, b) => a.timestamp.localeCompare(b.timestamp));

  return (
    <div className="h-[420px] w-full rounded-lg border border-slate-200 bg-white p-4 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold text-slate-900">Forecast + 95% Confidence Interval</h2>
      <ResponsiveContainer width="100%" height="90%">
        <AreaChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="timestamp" />
          <YAxis />
          <Tooltip />
          <Legend />
          <Area type="monotone" dataKey="upper" stackId="ci" stroke="none" fill="#dbeafe" />
          <Area type="monotone" dataKey="lower" stackId="ci" stroke="none" fill="#ffffff" />
          <Line type="monotone" dataKey="historical" stroke="#334155" strokeWidth={2} dot={false} name="Historical" />
          <Line type="monotone" dataKey="predicted" stroke="#0f766e" strokeWidth={2} dot={false} name="Predicted" />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
