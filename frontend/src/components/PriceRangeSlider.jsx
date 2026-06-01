export default function PriceRangeSlider({ minVal, maxVal, onMinChange, onMaxChange, absMax = 500 }) {
  const minPct = Math.round((minVal / absMax) * 100);
  const maxPct = Math.round((maxVal / absMax) * 100);

  return (
    <div className="w-full">
      <div className="relative h-5 flex items-center my-1">
        <div className="absolute inset-x-0 h-1.5 rounded-full bg-gray-200" />
        <div
          className="absolute h-1.5 rounded-full bg-blue-500"
          style={{ left: `${minPct}%`, width: `${maxPct - minPct}%` }}
        />
        <input
          type="range"
          min={0}
          max={absMax}
          step={5}
          value={minVal}
          onChange={(e) => {
            const v = Math.min(Number(e.target.value), maxVal - 10);
            onMinChange(v);
          }}
          className="range-thumb absolute inset-x-0 h-0 appearance-none bg-transparent cursor-pointer"
          style={{ zIndex: minPct > maxPct - 5 ? 5 : 3 }}
        />
        <input
          type="range"
          min={0}
          max={absMax}
          step={5}
          value={maxVal}
          onChange={(e) => {
            const v = Math.max(Number(e.target.value), minVal + 10);
            onMaxChange(v);
          }}
          className="range-thumb absolute inset-x-0 h-0 appearance-none bg-transparent cursor-pointer"
          style={{ zIndex: minPct > maxPct - 5 ? 3 : 5 }}
        />
      </div>

      <div className="flex items-center gap-1.5 mt-2">
        <span className="text-xs text-gray-400">$</span>
        <input
          type="number"
          value={minVal}
          min={0}
          max={maxVal - 10}
          step={5}
          onChange={(e) => {
            const v = Math.max(0, Math.min(Number(e.target.value), maxVal - 10));
            if (!isNaN(v)) onMinChange(v);
          }}
          className="w-16 border border-gray-300 rounded-md px-2 py-1 text-center text-xs focus:outline-none focus:ring-2 focus:ring-blue-400"
        />
        <span className="text-gray-400 text-xs">–</span>
        <span className="text-xs text-gray-400">$</span>
        <input
          type="number"
          value={maxVal}
          min={minVal + 10}
          max={absMax}
          step={5}
          onChange={(e) => {
            const v = Math.min(absMax, Math.max(Number(e.target.value), minVal + 10));
            if (!isNaN(v)) onMaxChange(v);
          }}
          className="w-16 border border-gray-300 rounded-md px-2 py-1 text-center text-xs focus:outline-none focus:ring-2 focus:ring-blue-400"
        />
        <span className="text-xs text-gray-400">CAD</span>
      </div>
    </div>
  );
}
