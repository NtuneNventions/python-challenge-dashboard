const STORAGE_KEY = "python_challenge_dashboard_v1";

/** Cleared when a new banner is shown or user dismisses (so timers don’t stack). */
let bannerHideTimerId = null;

const PROJECTS = [
  "Shop Repair Order Generator",
  "Parts Price Markup Calculator",
  "VIN Structure Decoder (Manual)",
  "Bilingual Auto Glossary (EN/ES)",
  "Flat Rate Time & Pay Calculator",
  "Daily Tech Time Log",
  "Fabrication Material Cost Estimator",
  "VIN Decoder via NHTSA API",
  "DTC Fault Code Lookup Tool",
  "Live Parts Price Checker",
  "USD to MXN Invoice Converter",
  "Labor Time Guide (JSON Database)",
  "Parts Inventory Tracker",
  "3D Print Filament Cost Estimator",
  "Customer CRM (Lite)",
  "Vehicle Maintenance Interval Tracker",
  "Body Shop Damage Report Generator",
  "Job Scheduler / Bay Board",
  "CAD File Organizer",
  "Bilingual Estimate Generator (EN/ES)",
  "Paint & Body Materials Calculator",
  "Shop Weekly Revenue Tracker",
  "Multi-Supplier Parts Price Comparison",
  "Automotive Flashcard CLI (EN/ES Spaced Rep)",
  "3D Printer Job Queue Manager",
  "Car Spec Comparison Tool",
  "Mobile Mechanic Route Optimizer (Basic)",
  "Filament Spool Inventory Tracker",
  "Technician Performance Dashboard (CLI)",
  "CAPSTONE: Mini Shop Management System"
];

function createDefaultDays() {
  return PROJECTS.map((project, index) => ({
    day: index + 1,
    project,
    status: "not started",
    hours: "",
    repoUrl: "",
    linkedinUrl: "",
    learned: ""
  }));
}

function loadState() {
  const raw = localStorage.getItem(STORAGE_KEY);
  if (!raw) return createDefaultDays();
  try {
    const parsed = JSON.parse(raw);
    if (!Array.isArray(parsed) || parsed.length !== 30) {
      return createDefaultDays();
    }
    return parsed;
  } catch (_error) {
    return createDefaultDays();
  }
}

function saveState(days) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(days));
}

function computeProgress(days) {
  const shipped = days.filter((day) => day.status === "shipped").length;
  const percent = Math.round((shipped / days.length) * 100);
  return { shipped, percent };
}

const STATUS_OPTIONS = [
  { value: "not started", label: "Todo", mod: "not-started", hint: "Not started" },
  { value: "in progress", label: "Doing", mod: "in-progress", hint: "In progress" },
  { value: "shipped", label: "Done", mod: "shipped", hint: "Shipped" }
];

function renderStatusPicker(d) {
  const buttons = STATUS_OPTIONS.map((s) => {
    const selected = d.status === s.value;
    return `
      <button
        type="button"
        class="status-option status-option--${s.mod}${selected ? " is-selected" : ""}"
        data-status-option
        data-value="${s.value}"
        aria-pressed="${selected ? "true" : "false"}"
        aria-label="${escapeHtml(s.hint)}"
        title="${escapeHtml(s.hint)}"
      >${escapeHtml(s.label)}</button>
    `;
  }).join("");

  return `<div class="status-picker" role="group" aria-label="Status for day ${d.day}">${buttons}</div>`;
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function renderTable(days, filterMode = "all") {
  const tbody = document.getElementById("days-tbody");
  const visibleDays =
    filterMode === "unshipped" ? days.filter((d) => d.status !== "shipped") : days;

  tbody.innerHTML = visibleDays
    .map(
      (d) => `
      <tr data-day="${d.day}">
        <td>${d.day}</td>
        <td>${escapeHtml(d.project)}</td>
        <td class="cell-status">${renderStatusPicker(d)}</td>
        <td><input data-field="hours" type="number" min="0" max="8" step="0.25" value="${escapeHtml(d.hours)}" /></td>
        <td><input data-field="repoUrl" type="url" placeholder="https://github.com/..." value="${escapeHtml(d.repoUrl)}" /></td>
        <td><input data-field="linkedinUrl" type="url" placeholder="https://linkedin.com/..." value="${escapeHtml(d.linkedinUrl)}" /></td>
        <td class="cell-reflect"><textarea data-field="learned" class="input-reflect" rows="6" placeholder="Daily reflect — a short paragraph is perfect. What did you build, what was tricky, what would you do differently?">${escapeHtml(d.learned)}</textarea></td>
      </tr>
    `
    )
    .join("");
}

function renderSummary(days) {
  const { shipped, percent } = computeProgress(days);
  document.getElementById("shipped-count").textContent = String(shipped);
  document.getElementById("progress-percent").textContent = `${percent}%`;
  document.getElementById("progress-bar").value = shipped;
}

function wireTableEditing(days, getFilterMode) {
  const tbody = document.getElementById("days-tbody");

  tbody.addEventListener("click", (event) => {
    const btn = event.target.closest("[data-status-option]");
    if (!btn) return;

    const row = btn.closest("tr");
    if (!row) return;

    const dayNumber = Number(row.dataset.day);
    const item = days.find((d) => d.day === dayNumber);
    if (!item) return;

    const nextStatus = btn.dataset.value;
    if (!nextStatus || item.status === nextStatus) return;

    item.status = nextStatus;
    saveState(days);
    renderSummary(days);
    renderTable(days, getFilterMode());
  });

  tbody.addEventListener("input", (event) => {
    const target = event.target;
    const row = target.closest("tr");
    if (!row || !target.dataset.field) return;

    const dayNumber = Number(row.dataset.day);
    const item = days.find((d) => d.day === dayNumber);
    if (!item) return;

    item[target.dataset.field] = target.value;
    saveState(days);
    renderSummary(days);
  });
}

function exportBackup(days) {
  const payload = JSON.stringify(days, null, 2);
  const blob = new Blob([payload], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const fileDate = new Date().toISOString().slice(0, 10);
  const a = document.createElement("a");
  a.href = url;
  a.download = `python-challenge-backup-${fileDate}.json`;
  a.click();
  URL.revokeObjectURL(url);
}

function showBanner(message, kind = "info") {
  const banner = document.getElementById("banner");
  const textEl = document.getElementById("banner-text");
  if (!banner || !textEl) return;

  if (bannerHideTimerId !== null) {
    clearTimeout(bannerHideTimerId);
    bannerHideTimerId = null;
  }

  textEl.textContent = message;
  banner.classList.remove("banner--hidden", "banner--success", "banner--error", "banner--info");
  banner.classList.add(`banner--${kind}`);
  banner.removeAttribute("hidden");
  banner.setAttribute("role", kind === "error" ? "alert" : "status");

  const ms = kind === "error" ? 9000 : 5500;
  bannerHideTimerId = window.setTimeout(() => {
    hideBanner();
  }, ms);
}

function hideBanner() {
  const banner = document.getElementById("banner");
  if (!banner) return;

  if (bannerHideTimerId !== null) {
    clearTimeout(bannerHideTimerId);
    bannerHideTimerId = null;
  }

  banner.classList.add("banner--hidden");
  banner.setAttribute("hidden", "");
  banner.classList.remove("banner--success", "banner--error", "banner--info");
}

function sanitizeStatus(status) {
  if (status === "shipped" || status === "in progress" || status === "not started") {
    return status;
  }
  return "not started";
}

function normalizeImportedDay(rawDay, index) {
  return {
    day: index + 1,
    project: PROJECTS[index],
    status: sanitizeStatus(rawDay?.status),
    hours: rawDay?.hours === undefined || rawDay?.hours === null ? "" : String(rawDay.hours),
    repoUrl: rawDay?.repoUrl ? String(rawDay.repoUrl) : "",
    linkedinUrl: rawDay?.linkedinUrl ? String(rawDay.linkedinUrl) : "",
    learned: rawDay?.learned ? String(rawDay.learned) : ""
  };
}

function validateAndNormalizeImport(data) {
  if (!Array.isArray(data)) {
    return { ok: false, message: "Import failed: file must contain a JSON array." };
  }
  if (data.length !== PROJECTS.length) {
    return {
      ok: false,
      message: `Import failed: expected ${PROJECTS.length} day entries, got ${data.length}.`
    };
  }

  const normalizedDays = data.map((entry, index) => normalizeImportedDay(entry, index));
  return { ok: true, days: normalizedDays };
}

function importBackupFile(file, onSuccess, onError) {
  const reader = new FileReader();
  reader.addEventListener("load", () => {
    try {
      const parsed = JSON.parse(String(reader.result));
      const result = validateAndNormalizeImport(parsed);
      if (!result.ok) {
        onError(result.message);
        return;
      }
      onSuccess(result.days);
    } catch (_error) {
      onError("Import failed: invalid JSON file.");
    }
  });

  reader.addEventListener("error", () => {
    onError("Import failed: could not read file.");
  });

  reader.readAsText(file);
}

function init() {
  let days = loadState();
  let filterMode = "all";

  function rerender() {
    renderTable(days, filterMode);
    renderSummary(days);
  }

  rerender();
  wireTableEditing(days, () => filterMode);

  document.getElementById("show-all-btn").addEventListener("click", () => {
    filterMode = "all";
    rerender();
  });

  document.getElementById("show-unshipped-btn").addEventListener("click", () => {
    filterMode = "unshipped";
    rerender();
  });

  document.getElementById("export-btn").addEventListener("click", () => {
    exportBackup(days);
    showBanner("Backup downloaded. Keep the JSON file somewhere safe (USB, cloud, etc.).", "success");
  });

  document.getElementById("banner-dismiss").addEventListener("click", () => {
    hideBanner();
  });

  const importBtn = document.getElementById("import-btn");
  const importInput = document.getElementById("import-file-input");

  importBtn.addEventListener("click", () => {
    importInput.click();
  });

  importInput.addEventListener("change", (event) => {
    const file = event.target.files?.[0];
    if (!file) return;

    importBackupFile(
      file,
      (importedDays) => {
        days = importedDays;
        saveState(days);
        rerender();
        showBanner("Backup imported successfully. Your table and progress are updated.", "success");
      },
      (message) => {
        showBanner(message, "error");
      }
    );

    importInput.value = "";
  });
}

init();
