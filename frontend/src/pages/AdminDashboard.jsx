import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  adminLogin,
  fetchPending,
  fetchAccepted,
  fetchRejected,
  fetchJobs,
  acceptClinic,
  rejectClinic,
  createManual,
  runScraper,
} from "../api/admin";

// ─── Login ────────────────────────────────────────────────────────────────────

function LoginForm({ onLogin }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const data = await adminLogin(email, password);
      localStorage.setItem("admin_access_token", data.access);
      onLogin(data.access);
    } catch (err) {
      setError(err.response?.data?.detail || "Login failed.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center">
      <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-8 w-full max-w-sm">
        <h1 className="text-xl font-bold text-gray-900 mb-1">Admin Login</h1>
        <p className="text-sm text-gray-500 mb-6">Quebec Health Finder — Admin</p>
        {error && (
          <div className="bg-red-50 text-red-700 text-sm px-4 py-3 rounded-xl mb-4">{error}</div>
        )}
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="text-xs font-semibold text-gray-500 uppercase tracking-wider">Email</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              className="mt-1 w-full border border-gray-200 rounded-xl px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
          <div>
            <label className="text-xs font-semibold text-gray-500 uppercase tracking-wider">Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              className="mt-1 w-full border border-gray-200 rounded-xl px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
          <button
            type="submit"
            disabled={loading}
            className="w-full bg-blue-600 hover:bg-blue-700 text-white font-bold py-2.5 rounded-xl transition disabled:opacity-60"
          >
            {loading ? "Signing in…" : "Sign in"}
          </button>
        </form>
      </div>
    </div>
  );
}

// ─── Helpers ──────────────────────────────────────────────────────────────────

function LoadingSkeleton() {
  return (
    <div className="animate-pulse space-y-3">
      <div className="h-8 bg-gray-200 rounded-xl w-48" />
      <div className="h-64 bg-gray-200 rounded-xl w-full" />
    </div>
  );
}

function fmt(dateStr) {
  return dateStr ? new Date(dateStr).toLocaleDateString() : "—";
}

function TableHead({ cols }) {
  return (
    <thead className="bg-gray-50/50 border-b border-gray-100">
      <tr>
        {cols.map((c) => (
          <th key={c} className="px-5 py-4 text-[10px] font-bold text-gray-400 uppercase tracking-wider">
            {c}
          </th>
        ))}
      </tr>
    </thead>
  );
}

function EmptyRow({ cols, message }) {
  return (
    <tr>
      <td colSpan={cols} className="px-6 py-12 text-center text-gray-400 italic">
        {message}
      </td>
    </tr>
  );
}

// ─── Pending View ─────────────────────────────────────────────────────────────

function PendingView({ token }) {
  const qc = useQueryClient();
  const { data = [], isLoading } = useQuery({
    queryKey: ["admin-pending"],
    queryFn: () => fetchPending(token),
  });
  const list = Array.isArray(data) ? data : (data.results ?? []);

  const acceptMut = useMutation({
    mutationFn: (id) => acceptClinic(token, id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["admin-pending"] }),
  });
  const rejectMut = useMutation({
    mutationFn: (id) => rejectClinic(token, id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["admin-pending"] }),
  });

  if (isLoading) return <LoadingSkeleton />;

  return (
    <div>
      <header className="mb-6 flex justify-between items-end">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Submission Queue</h1>
          <p className="text-sm text-gray-500">Review and approve clinic submissions</p>
        </div>
        <div className="bg-white px-6 py-4 rounded-2xl shadow-sm border border-gray-100 text-center">
          <p className="text-xs font-bold text-gray-400 uppercase tracking-widest">Pending</p>
          <p className="text-2xl font-black text-blue-600">{list.length}</p>
        </div>
      </header>

      <div className="bg-white rounded-3xl shadow-sm border border-gray-100 overflow-hidden">
        <table className="w-full text-left">
          <TableHead cols={["Clinic / Test", "Location", "Price", "Source", "Actions"]} />
          <tbody className="divide-y divide-gray-50">
            {list.length === 0 ? (
              <EmptyRow cols={5} message="Queue is empty." />
            ) : (
              list.map((item) => (
                <tr key={item.id} className="hover:bg-blue-50/30 transition-colors">
                  <td className="px-5 py-4">
                    <div className="font-semibold text-gray-900">{item.clinic_name}</div>
                    <div className="text-xs text-gray-500 mt-0.5">{item.test_type}</div>
                    <div className="text-[11px] text-gray-400 mt-0.5">
                      {item.source} · {fmt(item.scraped_at)}
                    </div>
                  </td>
                  <td className="px-5 py-4 text-sm text-gray-600">
                    {item.city}, {item.region}
                    <br />
                    <span className="text-xs text-gray-400">{item.country}</span>
                  </td>
                  <td className="px-5 py-4 text-sm text-gray-600">{item.price_raw || "—"}</td>
                  <td className="px-5 py-4">
                    {item.url ? (
                      <a
                        href={item.url}
                        target="_blank"
                        rel="noreferrer"
                        className="text-xs font-semibold text-blue-600 hover:text-blue-800 underline decoration-blue-200 underline-offset-4"
                      >
                        View →
                      </a>
                    ) : (
                      "—"
                    )}
                  </td>
                  <td className="px-5 py-4 text-right space-x-2 whitespace-nowrap">
                    <button
                      onClick={() => acceptMut.mutate(item.id)}
                      disabled={acceptMut.isPending || rejectMut.isPending}
                      className="bg-green-600 hover:bg-green-700 text-white text-xs font-bold px-4 py-2 rounded-xl transition shadow-sm disabled:opacity-50"
                    >
                      Approve
                    </button>
                    <button
                      onClick={() => rejectMut.mutate(item.id)}
                      disabled={acceptMut.isPending || rejectMut.isPending}
                      className="bg-white border border-gray-200 text-gray-500 hover:text-red-500 hover:border-red-200 text-xs font-bold px-4 py-2 rounded-xl transition"
                    >
                      Reject
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

// ─── Accepted View ────────────────────────────────────────────────────────────

function AcceptedView({ token }) {
  const { data = [], isLoading } = useQuery({
    queryKey: ["admin-accepted"],
    queryFn: () => fetchAccepted(token),
  });
  const list = Array.isArray(data) ? data : (data.results ?? []);

  if (isLoading) return <LoadingSkeleton />;

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-900 mb-1">Published Clinics</h1>
      <p className="text-sm text-gray-500 mb-6">
        {list.length} live record{list.length !== 1 ? "s" : ""}
      </p>

      <div className="bg-white rounded-3xl shadow-sm border border-gray-100 overflow-hidden">
        <table className="w-full text-left">
          <TableHead cols={["Clinic / Test", "Location", "Price", "Approved"]} />
          <tbody className="divide-y divide-gray-50">
            {list.length === 0 ? (
              <EmptyRow cols={4} message="No published clinics." />
            ) : (
              list.map((item) => (
                <tr key={item.id} className="hover:bg-green-50/30 transition-colors">
                  <td className="px-5 py-4">
                    <div className="font-semibold text-gray-900">{item.clinic_name}</div>
                    <div className="text-xs text-gray-500 mt-0.5">{item.test_type}</div>
                  </td>
                  <td className="px-5 py-4 text-sm text-gray-600">
                    {item.city}, {item.region}
                  </td>
                  <td className="px-5 py-4 text-sm text-gray-600">{item.price_raw || "—"}</td>
                  <td className="px-5 py-4 text-xs text-gray-400">{fmt(item.reviewed_at)}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

// ─── Rejected View ────────────────────────────────────────────────────────────

function RejectedView({ token }) {
  const { data = [], isLoading } = useQuery({
    queryKey: ["admin-rejected"],
    queryFn: () => fetchRejected(token),
  });
  const list = Array.isArray(data) ? data : (data.results ?? []);

  if (isLoading) return <LoadingSkeleton />;

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-900 mb-1">Rejected</h1>
      <p className="text-sm text-gray-500 mb-6">
        {list.length} record{list.length !== 1 ? "s" : ""}
      </p>

      <div className="bg-white rounded-3xl shadow-sm border border-gray-100 overflow-hidden">
        <table className="w-full text-left">
          <TableHead cols={["Clinic / Test", "Location", "Admin Notes", "Rejected"]} />
          <tbody className="divide-y divide-gray-50">
            {list.length === 0 ? (
              <EmptyRow cols={4} message="No rejected entries." />
            ) : (
              list.map((item) => (
                <tr key={item.id} className="hover:bg-red-50/30 transition-colors">
                  <td className="px-5 py-4">
                    <div className="font-semibold text-gray-900">{item.clinic_name}</div>
                    <div className="text-xs text-gray-500 mt-0.5">{item.test_type}</div>
                  </td>
                  <td className="px-5 py-4 text-sm text-gray-600">
                    {item.city}, {item.region}
                  </td>
                  <td className="px-5 py-4 text-sm text-gray-500 max-w-xs">
                    {item.admin_notes || "—"}
                  </td>
                  <td className="px-5 py-4 text-xs text-gray-400">{fmt(item.reviewed_at)}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

// ─── Jobs View ────────────────────────────────────────────────────────────────

const JOB_STATUS_STYLE = {
  running: "bg-yellow-100 text-yellow-700",
  done: "bg-green-100 text-green-700",
  error: "bg-red-100 text-red-700",
};

function JobsView({ token }) {
  const qc = useQueryClient();
  const { data = [], isLoading } = useQuery({
    queryKey: ["admin-jobs"],
    queryFn: () => fetchJobs(token),
  });
  const list = Array.isArray(data) ? data : (data.results ?? []);

  const runMut = useMutation({
    mutationFn: () => runScraper(token),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["admin-jobs"] }),
  });

  if (isLoading) return <LoadingSkeleton />;

  return (
    <div>
      <header className="mb-6 flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Scrape Jobs</h1>
          <p className="text-sm text-gray-500">Automated scraper run history</p>
        </div>
        <button
          onClick={() => runMut.mutate()}
          disabled={runMut.isPending}
          className="bg-blue-600 hover:bg-blue-700 text-white text-sm font-bold px-5 py-2.5 rounded-xl transition disabled:opacity-50"
        >
          {runMut.isPending ? "Queuing…" : "Run Scraper"}
        </button>
      </header>

      {runMut.isSuccess && (
        <div className="bg-green-50 text-green-700 text-sm px-4 py-3 rounded-xl mb-4">
          Scraper job queued successfully.
        </div>
      )}

      <div className="bg-white rounded-3xl shadow-sm border border-gray-100 overflow-hidden">
        <table className="w-full text-left">
          <TableHead cols={["Triggered By", "Status", "New URLs", "Started", "Finished", "Error"]} />
          <tbody className="divide-y divide-gray-50">
            {list.length === 0 ? (
              <EmptyRow cols={6} message="No jobs yet." />
            ) : (
              list.map((job) => (
                <tr key={job.id} className="hover:bg-gray-50/50 transition-colors">
                  <td className="px-5 py-4 text-sm font-medium text-gray-700 capitalize">
                    {job.triggered_by}
                  </td>
                  <td className="px-5 py-4">
                    <span
                      className={`text-xs font-bold px-2.5 py-1 rounded-full capitalize ${
                        JOB_STATUS_STYLE[job.status] || "bg-gray-100 text-gray-600"
                      }`}
                    >
                      {job.status}
                    </span>
                  </td>
                  <td className="px-5 py-4 text-sm text-gray-600 font-mono">{job.new_urls ?? 0}</td>
                  <td className="px-5 py-4 text-xs text-gray-400">
                    {job.started_at ? new Date(job.started_at).toLocaleString() : "—"}
                  </td>
                  <td className="px-5 py-4 text-xs text-gray-400">
                    {job.finished_at ? new Date(job.finished_at).toLocaleString() : "—"}
                  </td>
                  <td className="px-5 py-4 text-xs text-red-500 max-w-xs truncate">
                    {job.error_msg || "—"}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

// ─── Add Clinic Form ──────────────────────────────────────────────────────────

const EMPTY_FORM = {
  clinic_name: "",
  country: "CA",
  region: "QC",
  city: "",
  address: "",
  test_type: "",
  price_raw: "",
  policy_raw: "",
  url: "",
  admin_notes: "",
};

function AddClinicForm({ token }) {
  const qc = useQueryClient();
  const [form, setForm] = useState(EMPTY_FORM);
  const [success, setSuccess] = useState(false);

  const mut = useMutation({
    mutationFn: (data) => createManual(token, data),
    onSuccess: () => {
      setSuccess(true);
      setForm(EMPTY_FORM);
      qc.invalidateQueries({ queryKey: ["admin-pending"] });
      setTimeout(() => setSuccess(false), 4000);
    },
  });

  function set(key, value) {
    setForm((f) => ({ ...f, [key]: value }));
  }

  return (
    <div className="max-w-2xl">
      <h1 className="text-2xl font-bold text-gray-900 mb-1">Add Clinic Manually</h1>
      <p className="text-sm text-gray-500 mb-6">Creates a pending record for your review.</p>

      {success && (
        <div className="bg-green-50 text-green-700 text-sm px-4 py-3 rounded-xl mb-4">
          Added to pending queue.
        </div>
      )}
      {mut.isError && (
        <div className="bg-red-50 text-red-700 text-sm px-4 py-3 rounded-xl mb-4">
          {JSON.stringify(mut.error?.response?.data)}
        </div>
      )}

      <div className="bg-white rounded-3xl shadow-sm border border-gray-100 p-6 space-y-4">
        <div className="grid grid-cols-2 gap-4">
          <Field label="Clinic Name" value={form.clinic_name} onChange={(v) => set("clinic_name", v)} />
          <Field label="Test Type" value={form.test_type} onChange={(v) => set("test_type", v)} />
        </div>

        <div className="grid grid-cols-3 gap-4">
          <div>
            <label className="text-xs font-semibold text-gray-500 uppercase tracking-wider">Country</label>
            <select
              value={form.country}
              onChange={(e) => set("country", e.target.value)}
              className="mt-1 w-full border border-gray-200 rounded-xl px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value="CA">CA</option>
              <option value="US">US</option>
            </select>
          </div>
          <Field label="Region / Province" value={form.region} onChange={(v) => set("region", v)} />
          <Field label="City" value={form.city} onChange={(v) => set("city", v)} />
        </div>

        <Field label="Address" value={form.address} onChange={(v) => set("address", v)} />
        <Field label="Source URL" value={form.url} onChange={(v) => set("url", v)} type="url" />

        <div className="grid grid-cols-2 gap-4">
          <Field label="Price (raw)" value={form.price_raw} onChange={(v) => set("price_raw", v)} />
          <Field label="Policy / Notes" value={form.policy_raw} onChange={(v) => set("policy_raw", v)} />
        </div>

        <Field
          label="Admin Notes"
          value={form.admin_notes}
          onChange={(v) => set("admin_notes", v)}
          textarea
        />

        <div className="pt-2">
          <button
            onClick={() => mut.mutate(form)}
            disabled={mut.isPending || !form.clinic_name || !form.url}
            className="bg-blue-600 hover:bg-blue-700 text-white font-bold px-6 py-2.5 rounded-xl transition disabled:opacity-50"
          >
            {mut.isPending ? "Adding…" : "Add to Queue"}
          </button>
        </div>
      </div>
    </div>
  );
}

function Field({ label, value, onChange, type = "text", textarea = false }) {
  const cls =
    "mt-1 w-full border border-gray-200 rounded-xl px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500";
  return (
    <div>
      <label className="text-xs font-semibold text-gray-500 uppercase tracking-wider">{label}</label>
      {textarea ? (
        <textarea
          value={value}
          onChange={(e) => onChange(e.target.value)}
          rows={3}
          className={cls + " resize-none"}
        />
      ) : (
        <input type={type} value={value} onChange={(e) => onChange(e.target.value)} className={cls} />
      )}
    </div>
  );
}

// ─── Sidebar ──────────────────────────────────────────────────────────────────

const NAV = [
  { id: "pending", label: "Pending Queue" },
  { id: "accepted", label: "Published" },
  { id: "rejected", label: "Rejected" },
  { id: "jobs", label: "Scrape Jobs" },
  { id: "add", label: "Add Clinic" },
];

function Sidebar({ view, setView, onLogout }) {
  return (
    <aside className="w-56 bg-white border-r border-gray-200 flex flex-col flex-shrink-0 min-h-screen">
      <div className="px-6 py-5 border-b border-gray-100">
        <p className="text-xs font-bold text-gray-400 uppercase tracking-widest mb-0.5">QHF</p>
        <h2 className="text-lg font-bold text-blue-700">Admin</h2>
      </div>
      <nav className="flex-1 p-3 space-y-0.5">
        {NAV.map(({ id, label }) => (
          <button
            key={id}
            onClick={() => setView(id)}
            className={`w-full text-left px-3 py-2.5 text-sm rounded-xl transition font-medium ${
              view === id
                ? "bg-blue-50 text-blue-700 font-semibold"
                : "text-gray-600 hover:bg-gray-50"
            }`}
          >
            {label}
          </button>
        ))}
      </nav>
      <div className="p-3 border-t border-gray-100">
        <button
          onClick={onLogout}
          className="w-full text-left px-3 py-2.5 text-sm text-gray-400 hover:text-red-500 rounded-xl transition"
        >
          Sign out
        </button>
      </div>
    </aside>
  );
}

// ─── Root ─────────────────────────────────────────────────────────────────────

export default function AdminDashboard() {
  const [token, setToken] = useState(() => localStorage.getItem("admin_access_token"));
  const [view, setView] = useState("pending");

  if (!token) return <LoginForm onLogin={setToken} />;

  function handleLogout() {
    localStorage.removeItem("admin_access_token");
    setToken(null);
  }

  const VIEWS = {
    pending: <PendingView token={token} />,
    accepted: <AcceptedView token={token} />,
    rejected: <RejectedView token={token} />,
    jobs: <JobsView token={token} />,
    add: <AddClinicForm token={token} />,
  };

  return (
    <div className="min-h-screen bg-gray-50 flex">
      <Sidebar view={view} setView={setView} onLogout={handleLogout} />
      <main className="flex-1 p-8 overflow-auto">
        <div className="max-w-6xl mx-auto">{VIEWS[view]}</div>
      </main>
    </div>
  );
}
