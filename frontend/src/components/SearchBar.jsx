// Lightweight inline search bar — used wherever a standalone search input is needed.
import { useTranslation } from "react-i18next";

export default function SearchBar({ value, onChange, onSubmit }) {
  const { t } = useTranslation();
  return (
    <div className="flex gap-2">
      <input
        type="text"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onKeyDown={(e) => e.key === "Enter" && onSubmit?.()}
        placeholder={t("search.placeholder")}
        className="flex-1 border border-gray-300 rounded-lg px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400"
      />
      {onSubmit && (
        <button
          onClick={onSubmit}
          className="bg-blue-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-blue-700"
        >
          {t("search.button")}
        </button>
      )}
    </div>
  );
}
