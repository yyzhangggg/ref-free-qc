import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { useQuery } from "@tanstack/react-query";
import { fetchClinics } from "../api/clinics";
import SearchBar from "../components/SearchBar";
import ClinicCard from "../components/ClinicCard";

function paramsFromSearch(sp) {
  return {
    search: sp.get("search") || "",
    city: sp.get("city") || "",
    test_type: sp.get("test_type") || "",
  };
}

export default function HomePage() {
  const { t } = useTranslation();
  const [searchParams, setSearchParams] = useSearchParams();
  const [params, setParams] = useState(paramsFromSearch(searchParams));

  useEffect(() => {
    const next = {};
    if (params.search) next.search = params.search;
    if (params.city) next.city = params.city;
    if (params.test_type) next.test_type = params.test_type;
    setSearchParams(next, { replace: true });
  }, [params]);

  const { data: clinics = [], isLoading } = useQuery({
    queryKey: ["clinics", params],
    queryFn: () => fetchClinics(params),
  });

  const list = Array.isArray(clinics) ? clinics : clinics.results ?? [];
  const count = Array.isArray(clinics) ? clinics.length : clinics.count ?? 0;

  return (
    <div className="max-w-5xl mx-auto px-4 py-8">
      <SearchBar params={params} onChange={setParams} />

      <p className="text-sm text-gray-500 mt-4 mb-6">
        {t("search.results_count", { count })}
      </p>

      {isLoading && <p className="text-gray-400 text-sm">Loading…</p>}

      {!isLoading && list.length === 0 && (
        <p className="text-gray-500 text-sm">{t("search.no_results")}</p>
      )}

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {list.map((clinic) => (
          <ClinicCard key={clinic.id} clinic={clinic} />
        ))}
      </div>
    </div>
  );
}
