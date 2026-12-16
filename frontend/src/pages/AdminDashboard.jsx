import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Toaster, toast } from "sonner";
import {
  ClipboardList, CheckCircle, XCircle, Cpu, PlusCircle,
  Eye, Check, X, MessageSquare, LogOut, ExternalLink,
  RefreshCw, Activity,
} from "lucide-react";

import { Button } from "../components/ui/button";
import { Badge } from "../components/ui/badge";
import {
  Dialog, DialogContent, DialogDescription, DialogFooter,
  DialogHeader, DialogTitle, DialogTrigger,
} from "../components/ui/dialog";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "../components/ui/tabs";
import {
  Table, TableBody, TableCell, TableHead,
  TableHeader, TableRow,
} from "../components/ui/table";
import { Input } from "../components/ui/input";
import { Label } from "../components/ui/label";
import { Textarea } from "../components/ui/textarea";
import {
  Select, SelectContent, SelectItem,
  SelectTrigger, SelectValue,
} from "../components/ui/select";

import {
  adminLogin, fetchPending, fetchAccepted, fetchRejected,
  fetchJobs, acceptClinic, rejectClinic, createManual, runScraper,
} from "../api/admin";

// ─── Helpers ──────────────────────────────────────────────────────────────────

function fmt(dateStr) {
  if (!dateStr) return "—";
  return new Date(dateStr).toLocaleDateString("en-CA", {
    year: "numeric", month: "short", day: "numeric",
  });
}

function fmtDateTime(dateStr) {
  if (!dateStr) return "—";
  return new Date(dateStr).toLocaleString("en-CA", {
    month: "short", day: "numeric", hour: "2-digit", minute: "2-digit",
  });
}

function LoadingSkeleton() {
  return (
    <div className="animate-pulse space-y-3">
      <div className="h-8 bg-muted rounded-lg w-56" />
      <div className="h-64 bg-muted rounded-lg w-full" />
    </div>
  );
}

function EmptyState({ message }) {
  return (
    <div className="rounded-lg border border-dashed py-14 text-center">
      <p className="text-muted-foreground text-sm">{message}</p>
    </div>
  );
}

function StatusBadge({ status }) {
  const map = {
    pending:  { variant: "secondary",    label: "Pending" },
    approved: { variant: "success",      label: "Approved" },
    rejected: { variant: "destructive",  label: "Rejected" },
    running:  { variant: "warning",      label: "Running" },
    done:     { variant: "success",      label: "Done" },
    error:    { variant: "destructive",  label: "Error" },
  };
  const { variant, label } = map[status] || { variant: "outline", label: status };
  return <Badge variant={variant}>{label}</Badge>;
}

// ─── Reject Dialog ─────────────────────────────────────────────────────────────

function RejectDialog({ clinicName, onConfirm }) {
  const [open, setOpen] = useState(false);
  const [reason, setReason] = useState("");

  function handleSubmit(e) {
    e.preventDefault();
    onConfirm(reason);
    setReason("");
    setOpen(false);
  }

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button variant="destructive" size="sm">
          <X className="size-4" />
          Reject
        </Button>
      </DialogTrigger>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle>Reject Submission</DialogTitle>
          <DialogDescription>
            Provide a reason for rejecting <strong>{clinicName}</strong>.
          </DialogDescription>
        </DialogHeader>
        <form onSubmit={handleSubmit}>
          <div className="grid gap-3 py-4">
            <Label htmlFor="reason">Rejection Reason</Label>
            <Textarea
              id="reason"
              value={reason}
              onChange={(e) => setReason(e.target.value)}
              placeholder="Enter reason for rejection…"
              rows={4}
              required
            />
          </div>
          <DialogFooter>
            <Button type="button" variant="outline" onClick={() => setOpen(false)}>
              Cancel
            </Button>
            <Button type="submit" variant="destructive">
              <X className="size-4" />
              Reject
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}

// ─── Clinic Detail Dialog ──────────────────────────────────────────────────────

function ClinicDetailDialog({ item }) {
  const rows = [
    ["Test Type", item.test_type],
    ["Category", item.category || "—"],
    ["Referral", item.requires_referral ? "Required (hidden from public results)" : "Not required"],
    ["City", item.city],
    ["Region", item.region],
    ["Country", item.country],
    ["Price", item.price_raw || "—"],
    ["Policy", item.policy_raw || "—"],
    ["Scraped", fmt(item.scraped_at)],
    ["Admin Notes", item.admin_notes || "—"],
  ];

  return (
    <Dialog>
      <DialogTrigger asChild>
        <Button variant="outline" size="sm">
          <Eye className="size-4" />
          View
        </Button>
      </DialogTrigger>
      <DialogContent className="sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>{item.clinic_name}</DialogTitle>
          <DialogDescription>Submission details</DialogDescription>
        </DialogHeader>
        <div className="grid gap-3 py-2">
          {rows.map(([label, value]) => (
            <div key={label} className="grid grid-cols-3 gap-2 text-sm">
              <span className="font-medium text-muted-foreground">{label}</span>
              <span className="col-span-2 text-foreground">{value}</span>
            </div>
          ))}
          {item.url && (
            <div className="grid grid-cols-3 gap-2 text-sm">
              <span className="font-medium text-muted-foreground">Source URL</span>
              <a
                href={item.url}
                target="_blank"
                rel="noreferrer"
                className="col-span-2 text-primary underline underline-offset-4 flex items-center gap-1 hover:opacity-80"
              >
                View source <ExternalLink className="size-3" />
              </a>
            </div>
          )}
        </div>
      </DialogContent>
    </Dialog>
  );
}

// ─── Pending View ──────────────────────────────────────────────────────────────

function PendingView({ token }) {
  const qc = useQueryClient();
  const { data = [], isLoading } = useQuery({
    queryKey: ["admin-pending"],
    queryFn: () => fetchPending(token),
  });
  const list = Array.isArray(data) ? data : (data.results ?? []);

  const acceptMut = useMutation({
    mutationFn: (id) => acceptClinic(token, id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["admin-pending"] });
      qc.invalidateQueries({ queryKey: ["admin-accepted"] });
      toast.success("Clinic approved and published.");
    },
    onError: () => toast.error("Failed to approve clinic."),
  });

  const rejectMut = useMutation({
    mutationFn: ({ id, reason }) => rejectClinic(token, id, reason),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["admin-pending"] });
      qc.invalidateQueries({ queryKey: ["admin-rejected"] });
      toast.error("Clinic rejected.");
    },
    onError: () => toast.error("Failed to reject clinic."),
  });

  if (isLoading) return <LoadingSkeleton />;

  return (
    <div className="space-y-4">
      <div className="flex items-end justify-between">
        <div>
          <h2 className="text-2xl font-semibold">Submission Queue</h2>
          <p className="text-sm text-muted-foreground">Review and approve clinic submissions</p>
        </div>
        <div className="rounded-lg border bg-card px-5 py-3 text-center shadow-sm">
          <p className="text-[10px] font-bold uppercase tracking-widest text-muted-foreground">Pending</p>
          <p className="text-2xl font-black text-primary">{list.length}</p>
        </div>
      </div>

      {list.length === 0 ? (
        <EmptyState message="Queue is empty — nothing to review." />
      ) : (
        <div className="rounded-lg border bg-card shadow-sm overflow-hidden">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Clinic / Test</TableHead>
                <TableHead>Location</TableHead>
                <TableHead>Price</TableHead>
                <TableHead>Scraped</TableHead>
                <TableHead className="text-right">Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {list.map((item) => (
                <TableRow key={item.id}>
                  <TableCell>
                    <div className="font-semibold">{item.clinic_name}</div>
                    <div className="text-xs text-muted-foreground mt-0.5">{item.test_type}</div>
                  </TableCell>
                  <TableCell>
                    <div className="text-sm">{item.city}, {item.region}</div>
                    <div className="text-xs text-muted-foreground">{item.country}</div>
                  </TableCell>
                  <TableCell className="text-sm">{item.price_raw || "—"}</TableCell>
                  <TableCell className="text-xs text-muted-foreground">{fmt(item.scraped_at)}</TableCell>
                  <TableCell className="text-right">
                    <div className="flex items-center justify-end gap-2">
                      <ClinicDetailDialog item={item} />
                      {item.url && (
                        <a
                          href={item.url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center gap-1 text-xs font-medium text-primary hover:underline"
                        >
                          Source <ExternalLink className="size-3" />
                        </a>
                      )}
                      <Button
                        size="sm"
                        onClick={() => acceptMut.mutate(item.id)}
                        disabled={acceptMut.isPending || rejectMut.isPending}
                      >
                        <Check className="size-4" />
                        Approve
                      </Button>
                      <RejectDialog
                        clinicName={item.clinic_name}
                        onConfirm={(reason) => rejectMut.mutate({ id: item.id, reason })}
                      />
                    </div>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
      )}
    </div>
  );
}

// ─── Accepted View ─────────────────────────────────────────────────────────────

function AcceptedView({ token }) {
  const { data = [], isLoading } = useQuery({
    queryKey: ["admin-accepted"],
    queryFn: () => fetchAccepted(token),
  });
  const list = Array.isArray(data) ? data : (data.results ?? []);

  if (isLoading) return <LoadingSkeleton />;

  return (
    <div className="space-y-4">
      <div>
        <h2 className="text-2xl font-semibold">Published Clinics</h2>
        <p className="text-sm text-muted-foreground">{list.length} live record{list.length !== 1 ? "s" : ""}</p>
      </div>

      {list.length === 0 ? (
        <EmptyState message="No published clinics yet." />
      ) : (
        <div className="rounded-lg border bg-card shadow-sm overflow-hidden">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Clinic / Test</TableHead>
                <TableHead>Location</TableHead>
                <TableHead>Price</TableHead>
                <TableHead>Approved</TableHead>
                <TableHead>Status</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {list.map((item) => (
                <TableRow key={item.id}>
                  <TableCell>
                    <div className="font-semibold">{item.clinic_name}</div>
                    <div className="text-xs text-muted-foreground mt-0.5">{item.test_type}</div>
                  </TableCell>
                  <TableCell>
                    <div className="text-sm">{item.city}, {item.region}</div>
                  </TableCell>
                  <TableCell className="text-sm">{item.price_raw || "—"}</TableCell>
                  <TableCell className="text-xs text-muted-foreground">{fmt(item.reviewed_at)}</TableCell>
                  <TableCell><StatusBadge status="approved" /></TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
      )}
    </div>
  );
}

// ─── Rejected View ─────────────────────────────────────────────────────────────

function RejectedView({ token }) {
  const { data = [], isLoading } = useQuery({
    queryKey: ["admin-rejected"],
    queryFn: () => fetchRejected(token),
  });
  const list = Array.isArray(data) ? data : (data.results ?? []);

  if (isLoading) return <LoadingSkeleton />;

  return (
    <div className="space-y-4">
      <div>
        <h2 className="text-2xl font-semibold">Rejected</h2>
        <p className="text-sm text-muted-foreground">{list.length} record{list.length !== 1 ? "s" : ""}</p>
      </div>

      {list.length === 0 ? (
        <EmptyState message="No rejected entries." />
      ) : (
        <div className="rounded-lg border bg-card shadow-sm overflow-hidden">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Clinic / Test</TableHead>
                <TableHead>Location</TableHead>
                <TableHead>Admin Notes</TableHead>
                <TableHead>Rejected</TableHead>
                <TableHead>Status</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {list.map((item) => (
                <TableRow key={item.id}>
                  <TableCell>
                    <div className="font-semibold">{item.clinic_name}</div>
                    <div className="text-xs text-muted-foreground mt-0.5">{item.test_type}</div>
                  </TableCell>
                  <TableCell>
                    <div className="text-sm">{item.city}, {item.region}</div>
                  </TableCell>
                  <TableCell className="text-sm text-muted-foreground max-w-xs truncate">
                    {item.admin_notes || item.rejection_reason || "—"}
                  </TableCell>
                  <TableCell className="text-xs text-muted-foreground">{fmt(item.reviewed_at)}</TableCell>
                  <TableCell><StatusBadge status="rejected" /></TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
      )}
    </div>
  );
}

// ─── Jobs View ─────────────────────────────────────────────────────────────────

function JobsView({ token }) {
  const qc = useQueryClient();
  const { data = [], isLoading } = useQuery({
    queryKey: ["admin-jobs"],
    queryFn: () => fetchJobs(token),
  });
  const list = Array.isArray(data) ? data : (data.results ?? []);

  const runMut = useMutation({
    mutationFn: () => runScraper(token),
    onSuccess: () => {
      toast.success("Scraper job queued.");
      qc.invalidateQueries({ queryKey: ["admin-jobs"] });
    },
    onError: () => toast.error("Failed to queue scraper."),
  });

  if (isLoading) return <LoadingSkeleton />;

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-semibold">Scrape Jobs</h2>
          <p className="text-sm text-muted-foreground">Automated scraper run history</p>
        </div>
        <Button onClick={() => runMut.mutate()} disabled={runMut.isPending}>
          <RefreshCw className="size-4" />
          {runMut.isPending ? "Queuing…" : "Run Scraper"}
        </Button>
      </div>

      {list.length === 0 ? (
        <EmptyState message="No scraper jobs yet." />
      ) : (
        <div className="rounded-lg border bg-card shadow-sm overflow-hidden">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Triggered By</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>New URLs</TableHead>
                <TableHead>Started</TableHead>
                <TableHead>Finished</TableHead>
                <TableHead>Error</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {list.map((job) => (
                <TableRow key={job.id}>
                  <TableCell className="text-sm font-medium capitalize">{job.triggered_by}</TableCell>
                  <TableCell><StatusBadge status={job.status} /></TableCell>
                  <TableCell className="font-mono text-sm">{job.new_urls ?? 0}</TableCell>
                  <TableCell className="text-xs text-muted-foreground">{fmtDateTime(job.started_at)}</TableCell>
                  <TableCell className="text-xs text-muted-foreground">{fmtDateTime(job.finished_at)}</TableCell>
                  <TableCell className="text-xs text-destructive max-w-[200px] truncate">
                    {job.error_msg || "—"}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
      )}
    </div>
  );
}

// ─── Add Clinic Form ───────────────────────────────────────────────────────────

const EMPTY_FORM = {
  clinic_name: "", country: "CA", region: "QC", city: "",
  address: "", test_type: "", price_raw: "", policy_raw: "",
  url: "", admin_notes: "",
};

const CA_PROVINCES = [
  ["AB", "Alberta"], ["BC", "British Columbia"], ["MB", "Manitoba"],
  ["NB", "New Brunswick"], ["NL", "Newfoundland"], ["NS", "Nova Scotia"],
  ["ON", "Ontario"], ["PE", "Prince Edward Island"], ["QC", "Quebec"],
  ["SK", "Saskatchewan"],
];

function AddClinicForm({ token }) {
  const qc = useQueryClient();
  const [form, setForm] = useState(EMPTY_FORM);
  const set = (key, value) => setForm((f) => ({ ...f, [key]: value }));

  const mut = useMutation({
    mutationFn: (data) => createManual(token, data),
    onSuccess: () => {
      toast.success("Added to pending queue.");
      setForm(EMPTY_FORM);
      qc.invalidateQueries({ queryKey: ["admin-pending"] });
    },
    onError: (err) => {
      const msg = JSON.stringify(err?.response?.data) || "Something went wrong.";
      toast.error(msg);
    },
  });

  return (
    <div className="max-w-2xl space-y-4">
      <div>
        <h2 className="text-2xl font-semibold">Add Clinic Manually</h2>
        <p className="text-sm text-muted-foreground">Creates a pending record for your review.</p>
      </div>

      <div className="rounded-lg border bg-card shadow-sm p-6 space-y-5">
        <div className="grid grid-cols-2 gap-4">
          <FormField label="Clinic Name" required>
            <Input value={form.clinic_name} onChange={(e) => set("clinic_name", e.target.value)} placeholder="e.g., LifeLabs Montréal" />
          </FormField>
          <FormField label="Test Type" required>
            <Input value={form.test_type} onChange={(e) => set("test_type", e.target.value)} placeholder="e.g., Thyroid Panel" />
          </FormField>
        </div>

        <div className="grid grid-cols-3 gap-4">
          <FormField label="Country">
            <Select value={form.country} onValueChange={(v) => set("country", v)}>
              <SelectTrigger><SelectValue /></SelectTrigger>
              <SelectContent>
                <SelectItem value="CA">Canada (CA)</SelectItem>
                <SelectItem value="US">United States (US)</SelectItem>
              </SelectContent>
            </Select>
          </FormField>
          <FormField label="Province / Region">
            <Select value={form.region} onValueChange={(v) => set("region", v)}>
              <SelectTrigger><SelectValue /></SelectTrigger>
              <SelectContent>
                {CA_PROVINCES.map(([code, name]) => (
                  <SelectItem key={code} value={code}>{name} ({code})</SelectItem>
                ))}
              </SelectContent>
            </Select>
          </FormField>
          <FormField label="City">
            <Input value={form.city} onChange={(e) => set("city", e.target.value)} placeholder="e.g., Montréal" />
          </FormField>
        </div>

        <FormField label="Address">
          <Input value={form.address} onChange={(e) => set("address", e.target.value)} placeholder="e.g., 1234 Rue Sainte-Catherine" />
        </FormField>

        <FormField label="Source URL" required>
          <Input type="url" value={form.url} onChange={(e) => set("url", e.target.value)} placeholder="https://" />
        </FormField>

        <div className="grid grid-cols-2 gap-4">
          <FormField label="Price (raw)">
            <Input value={form.price_raw} onChange={(e) => set("price_raw", e.target.value)} placeholder="e.g., $89" />
          </FormField>
          <FormField label="Policy / Notes">
            <Input value={form.policy_raw} onChange={(e) => set("policy_raw", e.target.value)} placeholder="e.g., Walk-in only" />
          </FormField>
        </div>

        <FormField label="Admin Notes">
          <Textarea
            value={form.admin_notes}
            onChange={(e) => set("admin_notes", e.target.value)}
            rows={3}
            placeholder="Internal notes (not public)…"
          />
        </FormField>

        <div className="pt-1">
          <Button
            onClick={() => mut.mutate(form)}
            disabled={mut.isPending || !form.clinic_name || !form.url}
          >
            <PlusCircle className="size-4" />
            {mut.isPending ? "Adding…" : "Add to Queue"}
          </Button>
        </div>
      </div>
    </div>
  );
}

function FormField({ label, children, required }) {
  return (
    <div className="space-y-1.5">
      <Label>
        {label}
        {required && <span className="text-destructive ml-0.5">*</span>}
      </Label>
      {children}
    </div>
  );
}

// ─── Sidebar ───────────────────────────────────────────────────────────────────

const NAV = [
  { id: "pending",  label: "Pending Queue",   icon: ClipboardList },
  { id: "accepted", label: "Published",        icon: CheckCircle   },
  { id: "rejected", label: "Rejected",         icon: XCircle       },
  { id: "jobs",     label: "Scrape Jobs",      icon: Cpu           },
  { id: "add",      label: "Add Clinic",       icon: PlusCircle    },
];

function Sidebar({ view, setView, onLogout, counts }) {
  return (
    <aside className="w-60 bg-sidebar border-r border-sidebar-border flex flex-col flex-shrink-0 min-h-screen">
      <div className="px-5 py-5 border-b border-sidebar-border">
        <p className="text-[10px] font-bold uppercase tracking-widest text-muted-foreground mb-0.5">
          Quebec Health Finder
        </p>
        <h1 className="text-lg font-bold text-sidebar-primary flex items-center gap-2">
          <Activity className="size-4" />
          Admin
        </h1>
      </div>

      <nav className="flex-1 p-2 space-y-0.5">
        {NAV.map(({ id, label, icon: Icon }) => {
          const active = view === id;
          return (
            <button
              key={id}
              onClick={() => setView(id)}
              className={`w-full text-left flex items-center gap-2.5 px-3 py-2.5 rounded-md text-sm font-medium transition-colors ${
                active
                  ? "bg-sidebar-primary text-sidebar-primary-foreground"
                  : "text-sidebar-foreground hover:bg-sidebar-accent hover:text-sidebar-accent-foreground"
              }`}
            >
              <Icon className="size-4 shrink-0" />
              <span className="flex-1">{label}</span>
              {id === "pending" && counts.pending > 0 && (
                <span className={`rounded-full text-xs px-1.5 py-0.5 font-bold ${
                  active ? "bg-white/20 text-white" : "bg-primary text-primary-foreground"
                }`}>
                  {counts.pending}
                </span>
              )}
            </button>
          );
        })}
      </nav>

      <div className="p-2 border-t border-sidebar-border">
        <button
          onClick={onLogout}
          className="w-full flex items-center gap-2.5 px-3 py-2.5 rounded-md text-sm text-muted-foreground hover:text-destructive hover:bg-destructive/5 transition-colors"
        >
          <LogOut className="size-4" />
          Sign out
        </button>
      </div>
    </aside>
  );
}

// ─── Login ─────────────────────────────────────────────────────────────────────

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
      setError(err.response?.data?.detail || "Login failed. Check your credentials.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen bg-background flex items-center justify-center">
      <div className="bg-card rounded-xl border shadow-sm p-8 w-full max-w-sm space-y-6">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <Activity className="size-5 text-primary" />
            <span className="text-xs font-bold uppercase tracking-widest text-muted-foreground">
              Quebec Health Finder
            </span>
          </div>
          <h1 className="text-2xl font-bold text-foreground">Admin Login</h1>
          <p className="text-sm text-muted-foreground">Sign in to manage submissions</p>
        </div>

        {error && (
          <div className="bg-destructive/10 text-destructive text-sm px-4 py-3 rounded-lg border border-destructive/20">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="space-y-1.5">
            <Label htmlFor="email">Email</Label>
            <Input
              id="email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="admin@example.com"
              required
              autoComplete="email"
            />
          </div>
          <div className="space-y-1.5">
            <Label htmlFor="password">Password</Label>
            <Input
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              autoComplete="current-password"
            />
          </div>
          <Button type="submit" className="w-full" disabled={loading}>
            {loading ? "Signing in…" : "Sign in"}
          </Button>
        </form>
      </div>
    </div>
  );
}

// ─── Root ───────────────────────────────────────────────────────────────────────

export default function AdminDashboard() {
  const [token, setToken] = useState(() => localStorage.getItem("admin_access_token"));
  const [view, setView] = useState("pending");

  const { data: pendingData = [] } = useQuery({
    queryKey: ["admin-pending"],
    queryFn: () => fetchPending(token),
    enabled: !!token,
  });
  const pendingCount = (Array.isArray(pendingData) ? pendingData : (pendingData.results ?? [])).length;

  if (!token) return <LoginForm onLogin={setToken} />;

  function handleLogout() {
    localStorage.removeItem("admin_access_token");
    setToken(null);
  }

  const VIEWS = {
    pending:  <PendingView token={token} />,
    accepted: <AcceptedView token={token} />,
    rejected: <RejectedView token={token} />,
    jobs:     <JobsView token={token} />,
    add:      <AddClinicForm token={token} />,
  };

  return (
    <div className="min-h-screen bg-background flex">
      <Toaster position="top-right" richColors closeButton />
      <Sidebar
        view={view}
        setView={setView}
        onLogout={handleLogout}
        counts={{ pending: pendingCount }}
      />
      <main className="flex-1 p-8 overflow-auto">
        <div className="max-w-5xl mx-auto">
          {VIEWS[view]}
        </div>
      </main>
    </div>
  );
}
