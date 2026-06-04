import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "",
});

const auth = (token) => ({ headers: { Authorization: `Bearer ${token}` } });

export const adminLogin = (email, password) =>
  api.post("/api/auth/admin/token/", { email, password }).then((r) => r.data);

export const fetchPending = (token) =>
  api.get("/api/admin/clinics/pending/", auth(token)).then((r) => r.data);

export const fetchAccepted = (token) =>
  api.get("/api/admin/clinics/accepted/", auth(token)).then((r) => r.data);

export const fetchRejected = (token) =>
  api.get("/api/admin/clinics/rejected/", auth(token)).then((r) => r.data);

export const fetchJobs = (token) =>
  api.get("/api/admin/jobs/", auth(token)).then((r) => r.data);

export const acceptClinic = (token, id) =>
  api.post(`/api/admin/clinics/${id}/accept/`, {}, auth(token)).then((r) => r.data);

export const rejectClinic = (token, id, reason = '') =>
  api.post(`/api/admin/clinics/${id}/reject/`, { rejection_reason: reason }, auth(token)).then((r) => r.data);

export const createManual = (token, data) =>
  api.post("/api/admin/clinics/manual/", data, auth(token)).then((r) => r.data);

export const runScraper = (token) =>
  api.post("/api/scraper/run/", {}, auth(token)).then((r) => r.data);
