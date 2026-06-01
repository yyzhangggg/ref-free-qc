import { useState } from "react";
import { useTranslation } from "react-i18next";
import { submitClinic } from "../api/clinics";

const INITIAL = {
  clinic_name: "",
  address: "",
  phone: "",
  website: "",
  tests_offered: "",
  source_url: "",
  submitter_name: "",
  submitter_email: "",
};

export default function SubmitPage() {
  const { t } = useTranslation();
  const [form, setForm] = useState(INITIAL);
  const [errors, setErrors] = useState({});
  const [success, setSuccess] = useState(false);
  const [loading, setLoading] = useState(false);

  const set = (k) => (e) => setForm((f) => ({ ...f, [k]: e.target.value }));

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setErrors({});
    try {
      await submitClinic(form);
      setSuccess(true);
      setForm(INITIAL);
    } catch (err) {
      if (err.response?.status === 400) {
        setErrors(err.response.data);
      } else {
        setErrors({ non_field_errors: [t("submit.error")] });
      }
    } finally {
      setLoading(false);
    }
  };

  if (success) {
    return (
      <div className="max-w-xl mx-auto px-4 py-16 text-center">
        <p className="text-green-600 text-lg font-medium">{t("submit.success")}</p>
      </div>
    );
  }

  const field = (key, labelKey, type = "text", required = false) => (
    <div>
      <label className="block text-sm font-medium text-gray-700 mb-1">
        {t(`submit.${labelKey}`)} {required && <span className="text-red-500">*</span>}
      </label>
      <input
        type={type}
        value={form[key]}
        onChange={set(key)}
        required={required}
        className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400"
      />
      {errors[key] && <p className="text-xs text-red-500 mt-1">{errors[key][0]}</p>}
    </div>
  );

  return (
    <div className="max-w-xl mx-auto px-4 py-8">
      <h1 className="text-2xl font-bold text-gray-900 mb-2">{t("submit.title")}</h1>
      <p className="text-gray-500 text-sm mb-6">{t("submit.description")}</p>

      <form onSubmit={handleSubmit} className="flex flex-col gap-4">
        {field("clinic_name", "clinic_name", "text", true)}
        {field("address", "address")}
        {field("phone", "phone", "tel")}
        {field("website", "website", "url")}

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">{t("submit.tests_offered")}</label>
          <textarea
            value={form.tests_offered}
            onChange={set("tests_offered")}
            rows={3}
            className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400"
          />
        </div>

        {field("source_url", "source_url", "url")}

        {errors.non_field_errors && (
          <p className="text-sm text-red-500">{errors.non_field_errors[0]}</p>
        )}

        <button
          type="submit"
          disabled={loading}
          className="bg-blue-600 text-white rounded-lg px-4 py-2 text-sm font-medium hover:bg-blue-700 disabled:opacity-50"
        >
          {t("submit.submit_button")}
        </button>
      </form>
    </div>
  );
}
