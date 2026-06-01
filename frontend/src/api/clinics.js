import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "",
});

export const fetchClinics = (params) => api.get("/api/clinics/", { params }).then((r) => r.data);
export const fetchClinic = (id) => api.get(`/api/clinics/${id}/`).then((r) => r.data);
export const fetchTestTypes = () => api.get("/api/test-types/").then((r) => r.data);
export const submitClinic = (data) => api.post("/api/submit/", data).then((r) => r.data);
