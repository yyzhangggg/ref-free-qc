import { useTranslation } from "react-i18next";

const CYCLE = ["en", "fr", "zh"];
const NEXT_LABEL = { en: "FR", fr: "中文", zh: "EN" };

export default function LanguageSwitcher() {
  const { i18n } = useTranslation();

  const toggle = () => {
    const idx = CYCLE.indexOf(i18n.language);
    const next = CYCLE[(idx + 1) % CYCLE.length];
    i18n.changeLanguage(next);
    localStorage.setItem("lang", next);
  };

  return (
    <button
      onClick={toggle}
      className="text-sm font-medium text-blue-600 hover:underline"
    >
      {NEXT_LABEL[i18n.language] ?? "FR"}
    </button>
  );
}
