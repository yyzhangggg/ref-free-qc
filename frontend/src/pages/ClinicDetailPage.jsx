import { useParams, Link } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { useQuery } from "@tanstack/react-query";
import { fetchClinic } from "../api/clinics";
import TestBadge from "../components/TestBadge";

export default function ClinicDetailPage() {
  const { id } = useParams();
  const { t } = useTranslation();

  const { data: clinic, isLoading, isError } = useQuery({
    queryKey: ["clinic", id],
    queryFn: () => fetchClinic(id),
  });

  if (isLoading) return <p className="p-8 text-gray-400">Loading…</p>;
  if (isError) return <p className="p-8 text-red-500">Clinic not found.</p>;

  return (
    <div className="max-w-3xl mx-auto px-4 py-8">
      <Link to="/" className="text-sm text-blue-600 hover:underline mb-4 inline-block">← Back</Link>

      <h1 className="text-2xl font-bold text-gray-900 mb-1">{clinic.name}</h1>
      <p className="text-gray-500 mb-4">{clinic.city}, {clinic.province}</p>

      {clinic.description && <p className="text-gray-700 mb-4">{clinic.description}</p>}

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-6 text-sm text-gray-700">
        {clinic.address && (
          <div><span className="font-medium">{t("clinic.address")}:</span> {clinic.address}</div>
        )}
        {clinic.phone && (
          <div><span className="font-medium">{t("clinic.phone")}:</span>{" "}
            <a href={`tel:${clinic.phone}`} className="text-blue-600">{clinic.phone}</a>
          </div>
        )}
      </div>

      {clinic.website && (
        <a
          href={clinic.website}
          target="_blank"
          rel="noopener noreferrer"
          className="inline-block mb-8 bg-blue-600 text-white text-sm px-4 py-2 rounded-lg hover:bg-blue-700"
        >
          {t("clinic.website")} ↗
        </a>
      )}

      <h2 className="text-lg font-semibold text-gray-800 mb-3">{t("clinic.all_tests")}</h2>
      <div className="flex flex-col gap-3">
        {(clinic.tests || []).map((ct) => (
          <div key={ct.id} className="flex items-center justify-between border border-gray-100 rounded-xl p-3">
            <div className="flex items-center gap-2">
              <TestBadge name={ct.test_type.name} />
              {ct.price_notes && <span className="text-xs text-gray-500">{ct.price_notes}</span>}
            </div>
            <span className="text-sm font-medium text-gray-700">
              {ct.price_cad != null ? `$${Number(ct.price_cad).toFixed(2)}` : t("clinic.call_for_pricing")}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}
