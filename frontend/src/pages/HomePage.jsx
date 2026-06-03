import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { useQuery } from "@tanstack/react-query";
import { fetchClinics, fetchTestTypes } from "../api/clinics";
import ClinicCard from "../components/ClinicCard";
import PriceRangeSlider from "../components/PriceRangeSlider";

const PRICE_MAX = 1000;

const PROVINCES = [
  { code: "AB", name: "Alberta" },
  { code: "BC", name: "British Columbia" },
  { code: "MB", name: "Manitoba" },
  { code: "NB", name: "New Brunswick" },
  { code: "NL", name: "Newfoundland & Labrador" },
  { code: "NT", name: "Northwest Territories" },
  { code: "NS", name: "Nova Scotia" },
  { code: "NU", name: "Nunavut" },
  { code: "ON", name: "Ontario" },
  { code: "PE", name: "Prince Edward Island" },
  { code: "QC", name: "Quebec" },
  { code: "SK", name: "Saskatchewan" },
  { code: "YT", name: "Yukon" },
];

function paramsFromSearch(sp) {
  return {
    search: sp.get("search") || "",
    city: sp.get("city") || "",
    province: sp.get("province") || "",
    test_type: sp.get("test_type") || "",
    min_price: sp.get("min_price") || "",
    max_price: sp.get("max_price") || "",
  };
}

const PAGE_SIZE = 20;

export default function HomePage() {
  const { t } = useTranslation();
  const [searchParams, setSearchParams] = useSearchParams();

  const [draft, setDraft] = useState(paramsFromSearch(searchParams));
  const [committed, setCommitted] = useState(paramsFromSearch(searchParams));
  const [showFilters, setShowFilters] = useState(false);
  const [page, setPage] = useState(Number(searchParams.get("page")) || 1);
  const [priceMin, setPriceMin] = useState(Number(searchParams.get("min_price")) || 0);
  const [priceMax, setPriceMax] = useState(Number(searchParams.get("max_price")) || PRICE_MAX);

  const { data: rawTestTypes } = useQuery({ queryKey: ["test-types"], queryFn: fetchTestTypes });
  const testTypes = Array.isArray(rawTestTypes) ? rawTestTypes : (rawTestTypes?.results ?? []);

  const { data: clinics = {}, isLoading } = useQuery({
    queryKey: ["clinics", committed, page],
    queryFn: () => fetchClinics({ ...committed, page }),
  });

  useEffect(() => {
    const next = {};
    Object.entries(committed).forEach(([k, v]) => { if (v) next[k] = v; });
    if (page > 1) next.page = String(page);
    setSearchParams(next, { replace: true });
  }, [committed, page]);

  const handleSearch = () => {
    setPage(1);
    setCommitted({
      ...draft,
      min_price: priceMin > 0 ? String(priceMin) : "",
      max_price: priceMax < PRICE_MAX ? String(priceMax) : "",
    });
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter") handleSearch();
  };

  const list = Array.isArray(clinics) ? clinics : clinics.results ?? [];
  const count = Array.isArray(clinics) ? clinics.length : clinics.count ?? 0;
  const totalPages = Math.ceil(count / PAGE_SIZE);

  const activeFilterCount = [
    committed.province,
    committed.test_type,
    committed.min_price,
    committed.max_price,
  ].filter(Boolean).length;

  return (
    <div className="min-h-screen bg-gray-50">

      {/* ── Z TOP: Hero — title left, quick search right ─────────────── */}
      <section className="bg-gradient-to-br from-blue-700 to-blue-900 text-white">
        <div className="max-w-6xl mx-auto px-6 py-14 grid grid-cols-1 lg:grid-cols-2 gap-10 items-center">

          {/* Left: brand copy */}
          <div>
            <span className="inline-block text-blue-200 text-xs font-semibold tracking-widest uppercase mb-3">
              {t("hero.badge")}
            </span>
            <h1 className="text-3xl sm:text-4xl font-bold leading-tight mb-3">
              {t("hero.title")}
            </h1>
            <p className="text-blue-200 text-base leading-relaxed max-w-md">
              {t("hero.subtitle")}
            </p>
          </div>

          {/* Right: test-type + city quick search */}
          <div className="flex flex-col gap-3">
            <input
              type="text"
              value={draft.search}
              onChange={(e) => setDraft((d) => ({ ...d, search: e.target.value }))}
              onKeyDown={handleKeyDown}
              placeholder={t("search.placeholder")}
              className="w-full rounded-xl px-4 py-3 text-gray-900 text-sm shadow focus:outline-none focus:ring-2 focus:ring-blue-300"
            />
            <input
              type="text"
              value={draft.city}
              onChange={(e) => setDraft((d) => ({ ...d, city: e.target.value }))}
              onKeyDown={handleKeyDown}
              placeholder={t("search.city_placeholder")}
              className="w-full rounded-xl px-4 py-3 text-gray-900 text-sm shadow focus:outline-none focus:ring-2 focus:ring-blue-300"
            />
            <button
              onClick={() => setShowFilters((v) => !v)}
              className="flex items-center justify-center gap-2 bg-white/10 hover:bg-white/20 border border-white/30 text-white text-sm font-medium rounded-xl px-4 py-2.5 transition"
            >
              <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 4h18M7 8h10M10 12h4" />
              </svg>
              {t("filter.button")}
              {activeFilterCount > 0 && (
                <span className="bg-blue-400 text-white text-xs rounded-full px-1.5 py-0.5 leading-none">
                  {activeFilterCount}
                </span>
              )}
              <span className={`ml-auto transition-transform ${showFilters ? "rotate-180" : ""}`}>▾</span>
            </button>
          </div>
        </div>

        {/* Z diagonal cut */}
        <div className="h-8 bg-gray-50" style={{ clipPath: "polygon(0 100%, 100% 0, 100% 100%)" }} />
      </section>

      {/* ── Z DIAGONAL: Filter panel (slides in) ─────────────────────── */}
      {showFilters && (
        <section className="bg-white border-b border-gray-200 shadow-sm">
          <div className="max-w-6xl mx-auto px-6 py-5 flex flex-wrap gap-5 items-end">

            {/* Province */}
            <div className="flex flex-col gap-1 min-w-[160px]">
              <label className="text-xs font-semibold text-gray-500 uppercase tracking-wide">
                {t("filter.province")}
              </label>
              <select
                value={draft.province}
                onChange={(e) => setDraft((d) => ({ ...d, province: e.target.value }))}
                className="border border-gray-300 rounded-lg px-3 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-blue-400"
              >
                <option value="">{t("filter.all_provinces")}</option>
                {PROVINCES.map((p) => (
                  <option key={p.code} value={p.code}>{p.name}</option>
                ))}
              </select>
            </div>

            {/* Test type */}
            <div className="flex flex-col gap-1 min-w-[180px]">
              <label className="text-xs font-semibold text-gray-500 uppercase tracking-wide">
                {t("filter.test_type")}
              </label>
              <select
                value={draft.test_type}
                onChange={(e) => setDraft((d) => ({ ...d, test_type: e.target.value }))}
                className="border border-gray-300 rounded-lg px-3 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-blue-400"
              >
                <option value="">{t("filter.all_tests")}</option>
                {testTypes.map((tt) => (
                  <option key={tt.slug} value={tt.slug}>{tt.name}</option>
                ))}
              </select>
            </div>

            {/* Price range */}
            <div className="flex flex-col gap-1 min-w-[220px] flex-1">
              <label className="text-xs font-semibold text-gray-500 uppercase tracking-wide">
                {t("filter.price_range")}
              </label>
              <PriceRangeSlider
                minVal={priceMin}
                maxVal={priceMax}
                absMax={PRICE_MAX}
                onMinChange={setPriceMin}
                onMaxChange={setPriceMax}
              />
            </div>

            {/* Search button */}
            <button
              onClick={handleSearch}
              className="bg-blue-600 hover:bg-blue-700 text-white font-semibold text-sm px-6 py-2.5 rounded-xl shadow transition self-end"
            >
              {t("filter.search")} →
            </button>
          </div>
        </section>
      )}

      {/* ── Z BOTTOM: Results ─────────────────────────────────────────── */}
      <section className="max-w-6xl mx-auto px-6 py-8">
        <div className="flex items-center justify-between mb-5">
          <p className="text-sm text-gray-500">
            {isLoading ? "…" : t("search.results_count", { count })}
          </p>
          {!showFilters && (
            <button
              onClick={handleSearch}
              className="bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium px-5 py-2 rounded-xl shadow transition"
            >
              {t("filter.search")}
            </button>
          )}
        </div>

        {!isLoading && list.length === 0 && (
          <p className="text-gray-400 text-sm">{t("search.no_results")}</p>
        )}

        <div className="grid gap-5" style={{ gridTemplateColumns: "repeat(auto-fill, minmax(280px, 1fr))" }}>
          {list.map((clinic) => (
            <ClinicCard key={clinic.id} clinic={clinic} />
          ))}
        </div>

        {totalPages > 1 && (
          <div className="flex items-center justify-center gap-3 mt-8">
            <button
              onClick={() => setPage((p) => Math.max(1, p - 1))}
              disabled={page <= 1}
              className="px-4 py-2 text-sm font-medium bg-white border border-gray-300 rounded-xl shadow-sm hover:bg-gray-50 disabled:opacity-40 disabled:cursor-not-allowed transition"
            >
              ← {t("pagination.prev")}
            </button>
            <span className="text-sm text-gray-500">
              {t("pagination.page_of", { page, total: totalPages })}
            </span>
            <button
              onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
              disabled={page >= totalPages}
              className="px-4 py-2 text-sm font-medium bg-white border border-gray-300 rounded-xl shadow-sm hover:bg-gray-50 disabled:opacity-40 disabled:cursor-not-allowed transition"
            >
              {t("pagination.next")} →
            </button>
          </div>
        )}
      </section>
    </div>
  );
}
