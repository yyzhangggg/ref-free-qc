import { useTranslation } from "react-i18next";

export default function ReferralBadge({ required }) {
  const { t } = useTranslation();
  const colors = required ? "bg-amber-100 text-amber-900" : "bg-green-100 text-green-800";

  return (
    <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${colors}`}>
      {t(required ? "clinic.referral_required" : "clinic.no_referral")}
    </span>
  );
}
