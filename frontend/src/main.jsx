import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter, Routes, Route, Link } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import "./i18n/index.js";
import "./index.css";
import HomePage from "./pages/HomePage";
import ClinicDetailPage from "./pages/ClinicDetailPage";
import SubmitPage from "./pages/SubmitPage";
import AdminDashboard from "./pages/AdminDashboard";
import LanguageSwitcher from "./components/LanguageSwitcher";
import { useTranslation } from "react-i18next";

const queryClient = new QueryClient();

function PublicLayout() {
  const { t } = useTranslation();
  return (
    <>
      <header className="bg-white border-b border-gray-200 sticky top-0 z-10">
        <div className="max-w-5xl mx-auto px-4 py-3 flex items-center justify-between">
          <Link to="/" className="text-lg font-bold text-blue-700">Canada Reference Free Health Test Finder</Link>
          <nav className="flex items-center gap-4">
            <Link to="/" className="text-sm text-gray-600 hover:text-blue-600">{t("nav.home")}</Link>
            <Link to="/submit" className="text-sm text-gray-600 hover:text-blue-600">{t("nav.submit")}</Link>
            <LanguageSwitcher />
          </nav>
        </div>
      </header>
      <main>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/clinics/:id" element={<ClinicDetailPage />} />
          <Route path="/submit" element={<SubmitPage />} />
        </Routes>
      </main>
    </>
  );
}

ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route path="/admin" element={<AdminDashboard />} />
          <Route path="/*" element={<PublicLayout />} />
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  </React.StrictMode>
);
