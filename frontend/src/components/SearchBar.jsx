import { useTranslation } from "react-i18next";
import { useQuery } from "@tanstack/react-query";
import { fetchTestTypes } from "../api/clinics";

export default function SearchBar({ params, onChange }) {
  const { t } = useTranslation();
  const { data: testTypes = [] } = useQuery({ queryKey: ["test-types"], queryFn: fetchTestTypes });

  return (
    <div className="flex flex-col sm:flex-row gap-2">
      <input
        type="text"
        value={params.search || ""}
        onChange={(e) => onChange({ ...params, search: e.target.value, page: 1 })}
        placeholder={t("search.placeholder")}
        className="flex-1 border border-gray-300 rounded-lg px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400"
      />
      <input
        type="text"
        value={params.city || ""}
        onChange={(e) => onChange({ ...params, city: e.target.value, page: 1 })}
        placeholder={t("search.city_placeholder")}
        className="w-full sm:w-40 border border-gray-300 rounded-lg px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400"
      />
      <select
        value={params.test_type || ""}
        onChange={(e) => onChange({ ...params, test_type: e.target.value, page: 1 })}
        className="w-full sm:w-52 border border-gray-300 rounded-lg px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400 bg-white"
      >
        <option value="">{t("search.test_placeholder")}</option>
        {testTypes.map((tt) => (
          <option key={tt.slug} value={tt.slug}>{tt.name}</option>
        ))}
      </select>
    </div>
  );
}
