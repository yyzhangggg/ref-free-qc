from django.http import HttpResponse


def _page(title, body, script):
    return HttpResponse(f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{title}</title>
  <style>
    :root {{
      --ink: #172033;
      --muted: #657083;
      --line: #dce3ea;
      --panel: #ffffff;
      --soft: #f5f7f4;
      --blue: #2563eb;
      --green: #168463;
      --amber: #b7791f;
      --rose: #d1435b;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      color: var(--ink);
      background: var(--soft);
    }}
    a {{ color: inherit; }}
    button, input, select, textarea {{ font: inherit; }}
    button {{
      border: 0;
      cursor: pointer;
      background: var(--ink);
      color: white;
      border-radius: 8px;
      padding: 10px 14px;
      font-weight: 700;
    }}
    button.secondary {{ background: white; color: var(--ink); border: 1px solid var(--line); }}
    button.blue {{ background: var(--blue); }}
    button.green {{ background: var(--green); }}
    button.rose {{ background: var(--rose); }}
    button:disabled {{ opacity: .55; cursor: wait; }}
    input, select, textarea {{
      width: 100%;
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 10px 12px;
      background: white;
      color: var(--ink);
    }}
    label {{ display: block; font-size: 12px; font-weight: 800; color: var(--muted); margin-bottom: 6px; }}
    .topbar {{
      position: sticky;
      top: 0;
      z-index: 5;
      background: rgba(255, 255, 255, .94);
      border-bottom: 1px solid var(--line);
      backdrop-filter: blur(10px);
    }}
    .topbar-inner {{
      max-width: 1180px;
      margin: 0 auto;
      padding: 14px 20px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
    }}
    .brand {{ font-weight: 900; letter-spacing: 0; }}
    .nav {{ display: flex; gap: 8px; flex-wrap: wrap; }}
    .shell {{ max-width: 1180px; margin: 0 auto; padding: 26px 20px 48px; }}
    .hero {{
      display: grid;
      grid-template-columns: minmax(0, 1.05fr) minmax(320px, .95fr);
      gap: 22px;
      align-items: stretch;
      margin-bottom: 22px;
    }}
    .section {{ margin-top: 22px; }}
    .panel {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 20px;
      box-shadow: 0 10px 24px rgba(23, 32, 51, .05);
    }}
    .headline {{ font-size: clamp(30px, 5vw, 56px); line-height: 1; margin: 0 0 14px; letter-spacing: 0; }}
    .lede {{ color: var(--muted); font-size: 17px; line-height: 1.55; max-width: 720px; margin: 0; }}
    .grid {{ display: grid; gap: 14px; }}
    .grid.cols-2 {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
    .grid.cols-3 {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }}
    .grid.cols-4 {{ grid-template-columns: repeat(4, minmax(0, 1fr)); }}
    .metric {{ background: white; border: 1px solid var(--line); border-radius: 8px; padding: 16px; }}
    .metric .k {{ color: var(--muted); font-size: 12px; font-weight: 800; }}
    .metric .v {{ font-size: 28px; font-weight: 900; margin-top: 4px; }}
    .toolbar {{ display: grid; grid-template-columns: 1.2fr .8fr .8fr auto; gap: 10px; align-items: end; }}
    .results {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }}
    .clinic {{ background: white; border: 1px solid var(--line); border-radius: 8px; padding: 16px; min-height: 178px; display: flex; flex-direction: column; gap: 10px; }}
    .clinic h3 {{ margin: 0; font-size: 17px; }}
    .muted {{ color: var(--muted); }}
    .tag {{ display: inline-flex; width: fit-content; border-radius: 999px; padding: 4px 8px; background: #eaf7f1; color: var(--green); font-size: 12px; font-weight: 800; }}
    .bar-row {{ display: grid; grid-template-columns: 92px 1fr 34px; gap: 10px; align-items: center; margin: 10px 0; }}
    .bar-track {{ height: 10px; border-radius: 99px; background: #e8edf2; overflow: hidden; }}
    .bar-fill {{ height: 100%; border-radius: 99px; background: var(--green); }}
    .notice {{ border: 1px solid #f0c36d; background: #fff8e8; color: #6b4b13; border-radius: 8px; padding: 12px 14px; }}
    table {{ width: 100%; border-collapse: collapse; }}
    th, td {{ padding: 12px 10px; border-bottom: 1px solid var(--line); text-align: left; vertical-align: top; }}
    th {{ color: var(--muted); font-size: 11px; text-transform: uppercase; letter-spacing: 0; }}
    .admin-layout {{ display: grid; grid-template-columns: 230px minmax(0, 1fr); min-height: calc(100vh - 61px); }}
    .sidebar {{ background: white; border-right: 1px solid var(--line); padding: 16px; }}
    .sidebar button {{ width: 100%; margin-bottom: 8px; text-align: left; background: white; color: var(--ink); border: 1px solid transparent; }}
    .sidebar button.active {{ background: #eef4ff; color: var(--blue); border-color: #cfe0ff; }}
    .admin-main {{ padding: 24px; overflow: auto; }}
    .actions {{ display: flex; gap: 8px; flex-wrap: wrap; }}
    .hide {{ display: none !important; }}
    @media (max-width: 900px) {{
      .hero, .admin-layout {{ grid-template-columns: 1fr; }}
      .toolbar, .grid.cols-2, .grid.cols-3, .grid.cols-4, .results {{ grid-template-columns: 1fr; }}
      .sidebar {{ border-right: 0; border-bottom: 1px solid var(--line); }}
    }}
  </style>
</head>
<body>
{body}
<script>
{script}
</script>
</body>
</html>""")


def public_home(request):
    body = """
<header class="topbar">
  <div class="topbar-inner">
    <div class="brand">Reference-Free Health</div>
    <nav class="nav">
      <a href="/focsadmin/"><button class="secondary">FOCS Admin</button></a>
      <a href="/admin/"><button class="secondary">Django Admin</button></a>
      <a href="/api/clinics/"><button class="secondary">API</button></a>
    </nav>
  </div>
</header>
<main class="shell">
  <section class="hero">
    <div class="panel">
      <h1 class="headline">Find health tests without referral friction.</h1>
      <p class="lede">Search live clinic data, filter by city or test type, and submit new clinic leads from the same visual interface.</p>
      <div class="grid cols-3 section">
        <div class="metric"><div class="k">Published Clinics</div><div class="v" id="metricClinics">...</div></div>
        <div class="metric"><div class="k">Test Types</div><div class="v" id="metricTests">...</div></div>
        <div class="metric"><div class="k">Visible Results</div><div class="v" id="metricVisible">...</div></div>
      </div>
    </div>
    <form id="searchForm" class="panel">
      <div class="toolbar" style="grid-template-columns: 1fr;">
        <div>
          <label for="search">Search clinics or tests</label>
          <input id="search" placeholder="Dynacare, NIPT, blood test" />
        </div>
        <div>
          <label for="city">City</label>
          <input id="city" placeholder="Toronto, Montreal, Brampton" />
        </div>
        <div>
          <label for="testType">Test type</label>
          <select id="testType"><option value="">All test types</option></select>
        </div>
        <button class="blue" type="submit">Search Clinics</button>
      </div>
    </form>
  </section>

  <section class="grid cols-2">
    <div class="panel">
      <h2>Clinic Results</h2>
      <p class="muted" id="resultMeta">Loading clinics...</p>
      <div class="results" id="results"></div>
    </div>
    <div class="panel">
      <h2>Visible City Mix</h2>
      <p class="muted">A quick chart from the current result page.</p>
      <div id="cityChart"></div>
    </div>
  </section>

  <section class="panel section">
    <h2>Submit a Clinic Lead</h2>
    <form id="submitForm" class="grid cols-3">
      <div><label>Clinic Name</label><input name="clinic_name" required /></div>
      <div><label>Website or Source URL</label><input name="source_url" type="url" /></div>
      <div><label>Phone</label><input name="phone" /></div>
      <div><label>Address</label><input name="address" /></div>
      <div><label>Tests Offered</label><input name="tests_offered" /></div>
      <div><label>Your Email</label><input name="submitter_email" type="email" /></div>
      <div style="grid-column: 1 / -1;"><label>Notes</label><textarea name="notes" rows="3"></textarea></div>
      <div><button class="green" type="submit">Submit Lead</button></div>
      <div class="muted" id="submitStatus" style="align-self:center;"></div>
    </form>
  </section>
</main>
"""
    script = """
const state = { clinics: [], count: 0, tests: [] };
const qs = (id) => document.getElementById(id);
async function getJson(url, options) {
  const res = await fetch(url, options);
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}
function escapeHtml(value) {
  return String(value || "").replace(/[&<>"']/g, c => ({ "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;" }[c]));
}
function renderClinics() {
  const results = qs("results");
  qs("metricClinics").textContent = state.count || state.clinics.length;
  qs("metricVisible").textContent = state.clinics.length;
  qs("resultMeta").textContent = `${state.count || state.clinics.length} matching clinics`;
  results.innerHTML = state.clinics.map(clinic => `
    <article class="clinic">
      <span class="tag">No referral focus</span>
      <h3>${escapeHtml(clinic.name || clinic.clinic_name)}</h3>
      <div class="muted">${escapeHtml(clinic.city)}${clinic.province || clinic.region ? ", " + escapeHtml(clinic.province || clinic.region) : ""}</div>
      <div>${escapeHtml(clinic.test_type || clinic.tests?.[0]?.test_type?.name || "Health test")}</div>
      <div class="actions" style="margin-top:auto;">
        ${clinic.website || clinic.url ? `<a href="${escapeHtml(clinic.website || clinic.url)}" target="_blank" rel="noreferrer"><button class="secondary">Visit Site</button></a>` : ""}
      </div>
    </article>
  `).join("");
  renderCityChart();
}
function renderCityChart() {
  const counts = {};
  state.clinics.forEach(c => { const key = c.city || "Unknown"; counts[key] = (counts[key] || 0) + 1; });
  const rows = Object.entries(counts).sort((a,b) => b[1] - a[1]).slice(0, 8);
  const max = Math.max(1, ...rows.map(r => r[1]));
  qs("cityChart").innerHTML = rows.length ? rows.map(([city, count]) => `
    <div class="bar-row">
      <strong>${escapeHtml(city)}</strong>
      <div class="bar-track"><div class="bar-fill" style="width:${Math.round(count / max * 100)}%"></div></div>
      <span class="muted">${count}</span>
    </div>
  `).join("") : `<div class="notice">No chart data yet. Run a search.</div>`;
}
async function loadTests() {
  state.tests = await getJson("/api/test-types/");
  qs("metricTests").textContent = state.tests.length;
  qs("testType").innerHTML = `<option value="">All test types</option>` + state.tests
    .slice(0, 250)
    .map(t => `<option value="${escapeHtml(t.slug)}">${escapeHtml(t.name)}</option>`)
    .join("");
}
async function loadClinics(params = {}) {
  const search = new URLSearchParams(Object.entries(params).filter(([,v]) => v));
  const data = await getJson(`/api/clinics/${search.toString() ? "?" + search.toString() : ""}`);
  state.count = data.count || 0;
  state.clinics = Array.isArray(data) ? data : (data.results || []);
  renderClinics();
}
qs("searchForm").addEventListener("submit", event => {
  event.preventDefault();
  loadClinics({ search: qs("search").value, city: qs("city").value, test_type: qs("testType").value });
});
qs("submitForm").addEventListener("submit", async event => {
  event.preventDefault();
  const payload = Object.fromEntries(new FormData(event.currentTarget).entries());
  qs("submitStatus").textContent = "Submitting...";
  try {
    const result = await getJson("/api/submit/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    qs("submitStatus").textContent = `Submitted: ${result.clinic_name || payload.clinic_name}`;
    event.currentTarget.reset();
  } catch (error) {
    qs("submitStatus").textContent = "Submission failed. Check required fields.";
  }
});
Promise.all([loadTests(), loadClinics()]).catch(error => {
  qs("resultMeta").textContent = "Could not load clinic data.";
  console.error(error);
});
"""
    return _page("Reference-Free Health", body, script)


def focs_admin(request):
    body = """
<header class="topbar">
  <div class="topbar-inner">
    <div class="brand">FOCS Admin Dashboard</div>
    <nav class="nav">
      <a href="/"><button class="secondary">Public UI</button></a>
      <a href="/admin/"><button class="secondary">Django Admin</button></a>
    </nav>
  </div>
</header>

<section id="loginScreen" class="shell">
  <div class="panel" style="max-width:420px;margin:50px auto;">
    <h1 style="margin-top:0;">Admin Login</h1>
    <p class="muted">Sign in to review pending clinics, publish records, and run scraper jobs.</p>
    <form id="loginForm" class="grid">
      <div><label>Email</label><input name="email" type="email" required /></div>
      <div><label>Password</label><input name="password" type="password" required /></div>
      <button class="blue" type="submit">Sign In</button>
      <div id="loginError" class="muted"></div>
    </form>
  </div>
</section>

<section id="dashboardScreen" class="admin-layout hide">
  <aside class="sidebar">
    <h2 style="margin:4px 0 16px;">FOCS</h2>
    <button class="active" data-view="overview">Overview</button>
    <button data-view="pending">Pending Queue</button>
    <button data-view="published">Published</button>
    <button data-view="jobs">Scrape Jobs</button>
    <button data-view="add">Add Clinic</button>
    <button id="logoutButton" class="secondary">Sign Out</button>
  </aside>
  <main class="admin-main">
    <section id="overviewView">
      <h1 style="margin-top:0;">Operational Overview</h1>
      <div class="grid cols-4">
        <div class="metric"><div class="k">Pending</div><div class="v" id="pendingCount">0</div></div>
        <div class="metric"><div class="k">Published</div><div class="v" id="acceptedCount">0</div></div>
        <div class="metric"><div class="k">Rejected</div><div class="v" id="rejectedCount">0</div></div>
        <div class="metric"><div class="k">Scrape Jobs</div><div class="v" id="jobCount">0</div></div>
      </div>
      <div class="panel section">
        <h2>Queue Health</h2>
        <div id="statusChart"></div>
      </div>
    </section>

    <section id="pendingView" class="hide">
      <h1 style="margin-top:0;">Submission Queue</h1>
      <div class="panel"><table><thead><tr><th>Clinic / Test</th><th>Location</th><th>Source</th><th>Actions</th></tr></thead><tbody id="pendingRows"></tbody></table></div>
    </section>

    <section id="publishedView" class="hide">
      <h1 style="margin-top:0;">Published Clinics</h1>
      <div class="panel"><table><thead><tr><th>Clinic / Test</th><th>Location</th><th>Price</th><th>Reviewed</th></tr></thead><tbody id="acceptedRows"></tbody></table></div>
    </section>

    <section id="jobsView" class="hide">
      <div class="actions" style="justify-content:space-between;align-items:center;margin-bottom:14px;">
        <h1 style="margin:0;">Scrape Jobs</h1>
        <button id="runScraperButton" class="green">Run Scraper</button>
      </div>
      <div class="panel"><table><thead><tr><th>Status</th><th>Triggered By</th><th>New URLs</th><th>Started</th><th>Error</th></tr></thead><tbody id="jobRows"></tbody></table></div>
    </section>

    <section id="addView" class="hide">
      <h1 style="margin-top:0;">Add Clinic Manually</h1>
      <form id="manualForm" class="panel grid cols-3">
        <div><label>Clinic Name</label><input name="clinic_name" required /></div>
        <div><label>Country</label><select name="country"><option>CA</option><option>US</option></select></div>
        <div><label>Region / Province</label><input name="region" value="QC" /></div>
        <div><label>City</label><input name="city" /></div>
        <div><label>Test Type</label><input name="test_type" required /></div>
        <div><label>Price</label><input name="price_raw" /></div>
        <div style="grid-column:1 / -1;"><label>Source URL</label><input name="url" type="url" required /></div>
        <div style="grid-column:1 / -1;"><label>Policy / Notes</label><textarea name="policy_raw" rows="3"></textarea></div>
        <div><button class="blue" type="submit">Add to Queue</button></div>
        <div id="manualStatus" class="muted" style="align-self:center;"></div>
      </form>
    </section>
  </main>
</section>
"""
    script = """
const app = { token: localStorage.getItem("admin_access_token"), pending: [], accepted: [], rejected: [], jobs: [] };
const qs = (id) => document.getElementById(id);
async function api(url, options = {}) {
  const headers = { ...(options.headers || {}) };
  if (app.token) headers.Authorization = `Bearer ${app.token}`;
  if (options.body && !headers["Content-Type"]) headers["Content-Type"] = "application/json";
  const res = await fetch(url, { ...options, headers });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}
function list(data) { return Array.isArray(data) ? data : (data.results || []); }
function escapeHtml(value) {
  return String(value || "").replace(/[&<>"']/g, c => ({ "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;" }[c]));
}
function fmt(value) { return value ? new Date(value).toLocaleString() : "-"; }
function showDashboard() {
  qs("loginScreen").classList.add("hide");
  qs("dashboardScreen").classList.remove("hide");
}
function showLogin() {
  qs("dashboardScreen").classList.add("hide");
  qs("loginScreen").classList.remove("hide");
}
function switchView(view) {
  ["overview","pending","published","jobs","add"].forEach(name => qs(`${name}View`).classList.toggle("hide", name !== view));
  document.querySelectorAll(".sidebar [data-view]").forEach(btn => btn.classList.toggle("active", btn.dataset.view === view));
}
async function loadAdmin() {
  showDashboard();
  const [pending, accepted, rejected, jobs] = await Promise.all([
    api("/api/admin/clinics/pending/"),
    api("/api/admin/clinics/accepted/"),
    api("/api/admin/clinics/rejected/"),
    api("/api/admin/jobs/")
  ]);
  app.pending = list(pending);
  app.accepted = list(accepted);
  app.rejected = list(rejected);
  app.jobs = list(jobs);
  renderAdmin();
}
function renderAdmin() {
  qs("pendingCount").textContent = app.pending.length;
  qs("acceptedCount").textContent = app.accepted.length;
  qs("rejectedCount").textContent = app.rejected.length;
  qs("jobCount").textContent = app.jobs.length;
  const totals = [["Pending", app.pending.length, "var(--amber)"], ["Published", app.accepted.length, "var(--green)"], ["Rejected", app.rejected.length, "var(--rose)"], ["Jobs", app.jobs.length, "var(--blue)"]];
  const max = Math.max(1, ...totals.map(([,v]) => v));
  qs("statusChart").innerHTML = totals.map(([label, value, color]) => `
    <div class="bar-row">
      <strong>${label}</strong>
      <div class="bar-track"><div class="bar-fill" style="width:${Math.round(value / max * 100)}%;background:${color}"></div></div>
      <span class="muted">${value}</span>
    </div>
  `).join("");
  qs("pendingRows").innerHTML = app.pending.length ? app.pending.map(item => `
    <tr>
      <td><strong>${escapeHtml(item.clinic_name)}</strong><br><span class="muted">${escapeHtml(item.test_type)}</span></td>
      <td>${escapeHtml(item.city)}, ${escapeHtml(item.region)}<br><span class="muted">${escapeHtml(item.country)}</span></td>
      <td>${item.url ? `<a href="${escapeHtml(item.url)}" target="_blank" rel="noreferrer">View source</a>` : "-"}</td>
      <td class="actions"><button class="green" onclick="reviewClinic('${item.id}', 'accept')">Approve</button><button class="rose" onclick="reviewClinic('${item.id}', 'reject')">Reject</button></td>
    </tr>
  `).join("") : `<tr><td colspan="4" class="muted">Queue is empty.</td></tr>`;
  qs("acceptedRows").innerHTML = app.accepted.length ? app.accepted.map(item => `
    <tr><td><strong>${escapeHtml(item.clinic_name)}</strong><br><span class="muted">${escapeHtml(item.test_type)}</span></td><td>${escapeHtml(item.city)}, ${escapeHtml(item.region)}</td><td>${escapeHtml(item.price_raw || "-")}</td><td>${fmt(item.reviewed_at)}</td></tr>
  `).join("") : `<tr><td colspan="4" class="muted">No published clinics.</td></tr>`;
  qs("jobRows").innerHTML = app.jobs.length ? app.jobs.map(job => `
    <tr><td><span class="tag">${escapeHtml(job.status)}</span></td><td>${escapeHtml(job.triggered_by)}</td><td>${job.new_urls || 0}</td><td>${fmt(job.started_at)}</td><td>${escapeHtml(job.error_msg || "-")}</td></tr>
  `).join("") : `<tr><td colspan="5" class="muted">No jobs yet.</td></tr>`;
}
async function reviewClinic(id, action) {
  await api(`/api/admin/clinics/${id}/${action}/`, { method: "POST", body: "{}" });
  await loadAdmin();
}
window.reviewClinic = reviewClinic;
qs("loginForm").addEventListener("submit", async event => {
  event.preventDefault();
  qs("loginError").textContent = "Signing in...";
  try {
    const payload = Object.fromEntries(new FormData(event.currentTarget).entries());
    const data = await api("/api/auth/admin/token/", { method: "POST", body: JSON.stringify(payload) });
    app.token = data.access;
    localStorage.setItem("admin_access_token", app.token);
    await loadAdmin();
  } catch (error) {
    qs("loginError").textContent = "Login failed. Check your admin email and password.";
  }
});
document.querySelectorAll(".sidebar [data-view]").forEach(btn => btn.addEventListener("click", () => switchView(btn.dataset.view)));
qs("logoutButton").addEventListener("click", () => {
  localStorage.removeItem("admin_access_token");
  app.token = null;
  showLogin();
});
qs("runScraperButton").addEventListener("click", async event => {
  event.currentTarget.disabled = true;
  try { await api("/api/scraper/run/", { method: "POST", body: "{}" }); await loadAdmin(); }
  finally { event.currentTarget.disabled = false; }
});
qs("manualForm").addEventListener("submit", async event => {
  event.preventDefault();
  qs("manualStatus").textContent = "Adding...";
  try {
    const payload = Object.fromEntries(new FormData(event.currentTarget).entries());
    await api("/api/admin/clinics/manual/", { method: "POST", body: JSON.stringify(payload) });
    qs("manualStatus").textContent = "Added to pending queue.";
    event.currentTarget.reset();
    await loadAdmin();
  } catch (error) {
    qs("manualStatus").textContent = "Could not add clinic. Check required fields.";
  }
});
if (app.token) loadAdmin().catch(() => showLogin()); else showLogin();
"""
    return _page("FOCS Admin Dashboard", body, script)
