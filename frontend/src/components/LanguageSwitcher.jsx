import { useTranslation } from "react-i18next";

export default function LanguageSwitcher() {
  const { i18n, t } = useTranslation();

  const toggle = () => {
    const next = i18n.language === "en" ? "fr" : "en";
    i18n.changeLanguage(next);
    localStorage.setItem("lang", next);
  };

  return (
    <button
      onClick={toggle}
      className="text-sm font-medium text-blue-600 hover:underline"
    >
      {i18n.language === "en" ? t("lang.fr") : t("lang.en")}
    </button>
  );
}
