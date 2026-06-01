export default function TestBadge({ name, price }) {
  return (
    <span className="inline-flex items-center gap-1 bg-blue-100 text-blue-800 text-xs font-medium px-2 py-0.5 rounded-full">
      {name}
      {price != null && <span className="font-semibold">${Number(price).toFixed(0)}</span>}
    </span>
  );
}
