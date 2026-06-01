import { Link } from "react-router-dom";
import { useTranslation } from "react-i18next";
import TestBadge from "./TestBadge";

export default function ClinicCard({ clinic }) {
  const { t } = useTranslation();

  return (
    <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-5 flex flex-col gap-3 hover:shadow-md transition-shadow">
      <div>
        <h2 className="text-lg font-semibold text-gray-900">{clinic.name}</h2>
        <p className="text-sm text-gray-500">{clinic.city}</p>
        <p className="text-sm text-gray-600 mt-1">{clinic.address?.split(",")[0]}</p>
      </div>

      <div className="flex flex-wrap gap-1">
        {(clinic.tests || []).map((ct) => (
          <TestBadge key={ct.id} name={ct.test_type.name} price={ct.price_cad} />
        ))}
      </div>

      <div className="flex items-center justify-between mt-auto">
        <div className="flex items-center gap-2">
          <span className="text-xs bg-green-100 text-green-700 px-2 py-0.5 rounded-full font-medium">
            {t("clinic.no_referral")}
          </span>
          <span className="text-sm font-medium text-gray-700">
            {clinic.min_price != null
              ? t("clinic.from", { price: Number(clinic.min_price).toFixed(0) })
              : t("clinic.call_for_pricing")}
          </span>
        </div>
        <Link
          to={`/clinics/${clinic.id}`}
          className="text-sm font-medium text-blue-600 hover:underline"
        >
          {t("clinic.view_details")} →
        </Link>
      </div>
    </div>
  );
}
