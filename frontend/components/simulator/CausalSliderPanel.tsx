import React from "react";

type CausalInputs = {
  managerialQuality: number;
  technicalComplexity: number;
  externalRisk: number;
};

type CausalSliderPanelProps = {
  values: CausalInputs;
  onChange: (next: CausalInputs) => void;
  horizon: number;
  onHorizonChange: (horizon: number) => void;
  loading: boolean;
};

const sliders: Array<{ key: keyof CausalInputs; label: string }> = [
  { key: "managerialQuality", label: "Managerial Quality" },
  { key: "technicalComplexity", label: "Technical Complexity" },
  { key: "externalRisk", label: "External Risk" },
];

export function CausalSliderPanel({
  values,
  onChange,
  horizon,
  onHorizonChange,
  loading,
}: CausalSliderPanelProps): JSX.Element {
  return (
    <aside className="w-full rounded-lg border border-slate-200 bg-white p-4 shadow-sm md:w-80">
      <h2 className="text-lg font-semibold text-slate-900">Causal Inputs</h2>
      <p className="mt-1 text-sm text-slate-500">Adjust risk drivers to update the TimesFM forecast.</p>

      <div className="mt-4 space-y-4">
        {sliders.map((slider) => (
          <label key={slider.key} className="block">
            <span className="mb-1 block text-sm font-medium text-slate-700">{slider.label}</span>
            <input
              type="range"
              min={0}
              max={1}
              step={0.01}
              value={values[slider.key]}
              onChange={(event) => {
                const nextValue = Number(event.target.value);
                onChange({ ...values, [slider.key]: nextValue });
              }}
              className="w-full"
              disabled={loading}
            />
            <span className="text-xs text-slate-500">{values[slider.key].toFixed(2)}</span>
          </label>
        ))}

        <label className="block">
          <span className="mb-1 block text-sm font-medium text-slate-700">Forecast Horizon (weeks)</span>
          <input
            type="number"
            min={1}
            max={52}
            value={horizon}
            onChange={(event) => onHorizonChange(Number(event.target.value))}
            className="w-full rounded border border-slate-300 px-3 py-2"
            disabled={loading}
          />
        </label>
      </div>
    </aside>
  );
}
