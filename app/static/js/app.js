/* Frontend controller for FMIPA UNESA Thesis Supervisor Recommender */

const PRODI_AVATAR_STYLES = {
  "S1 Sains Data": "bg-blue-100 text-[#0B3B91] border-blue-200",
  "S1 Kecerdasan Artifisial": "bg-indigo-100 text-indigo-800 border-indigo-200",
  "S1 Matematika": "bg-emerald-100 text-emerald-800 border-emerald-200",
  "S1 Sains Aktuaria": "bg-amber-100 text-amber-800 border-amber-200",
  "S1 Pendidikan Matematika": "bg-sky-100 text-sky-800 border-sky-200",
};

const TAB_CONFIG = {
  recommend: {
    breadcrumb: "Rekomendasi Dospem",
    title: "Rekomendasi Dosen Pembimbing Skripsi",
    subtitle:
      "Pemetaan kecocokan topik skripsi terhadap rekam jejak publikasi ilmiah 52 dosen pada 5 program studi serumpun FMIPA UNESA menggunakan model Heterogeneous GraphSAGE.",
  },
  directory: {
    breadcrumb: "Direktori Dosen",
    title: "Direktori Dosen & Topik Penelitian",
    subtitle:
      "Penelusuran profil akademik 52 dosen FMIPA UNESA beserta topik penelitian dominan, indikator publikasi terindeks OpenAlex (2020–2026), dan tautan karya ilmiah.",
  },
  graph: {
    breadcrumb: "Jejaring Graf & Evaluasi",
    title: "Jejaring Graf Pengetahuan & Evaluasi Model",
    subtitle:
      "Eksplorasi struktur graf heterogen 3 simpul–3 relasi serta hasil pengujian temporal holdout (2026) terhadap seluruh 607 kandidat topik penelitian.",
  },
};

const state = {
  meta: null,
  directoryLoaded: false,
  evaluationLoaded: false,
};

function escapeHtml(text) {
  return String(text ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function renderAvatar(person, sizeClass = "w-14 h-14 text-base") {
  const badgeStyle = PRODI_AVATAR_STYLES[person.prodi] || "bg-slate-100 text-slate-700 border-slate-200";
  const initials = escapeHtml(person.initials || "DS");
  if (person.photo_url) {
    return `
      <div class="relative ${sizeClass} shrink-0">
        <img src="${escapeHtml(person.photo_url)}"
             alt="${escapeHtml(person.nama_dosen)}"
             class="${sizeClass} rounded-full object-cover border-2 border-slate-200 shadow-xs bg-white"
             onerror="this.style.display='none'; this.nextElementSibling.style.display='flex';" />
        <div style="display:none" class="${sizeClass} rounded-full border-2 ${badgeStyle} items-center justify-center font-bold tracking-tight">
          ${initials}
        </div>
      </div>`;
  }
  return `
    <div class="${sizeClass} rounded-full border-2 ${badgeStyle} flex items-center justify-center font-bold tracking-tight shrink-0">
      ${initials}
    </div>`;
}

function switchTab(tabKey) {
  const cfg = TAB_CONFIG[tabKey] || TAB_CONFIG.recommend;
  document.getElementById("hero-breadcrumb").textContent = cfg.breadcrumb;
  document.getElementById("hero-title").textContent = cfg.title;
  document.getElementById("hero-subtitle").textContent = cfg.subtitle;

  ["recommend", "directory", "graph"].forEach((key) => {
    const panel = document.getElementById(`panel-${key}`);
    if (panel) panel.classList.toggle("hidden", key !== tabKey);
  });

  document.querySelectorAll(".nav-tab-btn").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.tab === tabKey);
  });

  document.querySelectorAll(".subnav-tab-btn").forEach((btn) => {
    const active = btn.dataset.tab === tabKey;
    btn.classList.toggle("text-white", active);
    btn.classList.toggle("font-semibold", active);
    btn.classList.toggle("border-[#F5A623]", active);
    btn.classList.toggle("text-blue-100/80", !active);
    btn.classList.toggle("border-transparent", !active);
  });

  if (tabKey === "directory" && !state.directoryLoaded) {
    loadDirectory();
  }
  if (tabKey === "graph") {
    const iframe = document.getElementById("pyvis-iframe");
    if (iframe && !iframe.getAttribute("src")) {
      iframe.setAttribute("src", iframe.dataset.src);
    }
    if (!state.evaluationLoaded) {
      loadEvaluation();
    }
  }
}

/* ==================== TAB 1: RECOMMENDATIONS ==================== */

function renderRecommendationSkeleton() {
  const container = document.getElementById("rec-results-container");
  container.innerHTML = Array.from({ length: 4 })
    .map(
      () => `
      <div class="bg-white rounded-2xl border border-slate-200 p-5 animate-pulse space-y-4">
        <div class="flex justify-between">
          <div class="h-6 w-36 bg-slate-200 rounded-full"></div>
          <div class="h-12 w-20 bg-amber-100 rounded-xl"></div>
        </div>
        <div class="flex items-center gap-3.5">
          <div class="w-14 h-14 rounded-full bg-slate-200"></div>
          <div class="space-y-2 flex-1">
            <div class="h-4 w-48 bg-slate-200 rounded"></div>
            <div class="h-3 w-32 bg-slate-100 rounded"></div>
          </div>
        </div>
        <div class="h-20 bg-slate-100 rounded-xl"></div>
      </div>`
    )
    .join("");
}

function renderRecommendations(data) {
  const contextBar = document.getElementById("rec-context-bar");
  const topicsWrap = document.getElementById("rec-matched-topics");
  const metaInfo = document.getElementById("rec-meta-info");
  const container = document.getElementById("rec-results-container");

  contextBar.classList.remove("hidden");
  metaInfo.textContent = `Kandidat: ${data.filter_prodi} (${data.total_candidates} dosen) · Inferensi ${data.elapsed_ms} ms`;

  topicsWrap.innerHTML = (data.matched_topics || [])
    .map(
      (t) => `
      <span class="inline-flex items-center gap-1.5 px-3 py-1 rounded-lg bg-[#EFF6FF] border border-blue-100 text-xs font-medium text-[#1D4ED8]">
        <span>${escapeHtml(t.nama_topik)}</span>
        <span class="font-mono-num text-[11px] text-blue-500">${(t.similarity * 100).toFixed(0)}%</span>
      </span>`
    )
    .join("");

  if (!data.results || data.results.length === 0) {
    container.innerHTML = `
      <div class="lg:col-span-2 bg-white rounded-2xl border border-slate-200 p-8 text-center text-sm text-slate-500">
        Tidak ditemukan kandidat dosen untuk kriteria tersebut.
      </div>`;
    return;
  }

  container.innerHTML = data.results
    .map((item) => {
      const isTop1 = item.rank === 1;
      const rankBadge = isTop1
        ? `<span class="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-50 border border-emerald-200 text-emerald-700 text-xs font-semibold">● #1 Rekomendasi Utama</span>`
        : `<span class="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-blue-50 border border-blue-200 text-[#0B3B91] text-xs font-semibold">#${item.rank} Kandidat Relevan</span>`;

      const topicPills = (item.top_topics || [])
        .map(
          (t) =>
            `<span class="px-2.5 py-1 rounded-md bg-[#EFF6FF] text-[#1D4ED8] text-[11px] font-medium">${escapeHtml(
              t.nama_topik
            )}</span>`
        )
        .join("");

      const extraTopic =
        item.extra_topics_count > 0
          ? `<span class="px-2 py-1 rounded-md bg-slate-100 text-slate-600 text-[11px] font-semibold">+${item.extra_topics_count}</span>`
          : "";

      const pubsHtml = (item.supporting_publications || [])
        .map((pub) => {
          const oaUrl = pub.openalex_work_url || (pub.work_id ? `https://openalex.org/${pub.work_id}` : "#");
          const schUrl = pub.scholar_url || `https://scholar.google.com/scholar?q=${encodeURIComponent(pub.judul || "")}`;
          return `
          <div class="flex items-start justify-between gap-2.5 text-xs py-1.5 border-b last:border-b-0 border-slate-200/70">
            <div class="min-w-0">
              <span class="inline-block font-mono-num text-[11px] font-semibold text-slate-600 bg-white border border-slate-200 rounded px-1.5 py-0.5 mr-1.5">${pub.tahun_terbit}</span>
              <span class="text-slate-800 font-medium leading-snug">${escapeHtml(pub.judul)}</span>
            </div>
            <div class="shrink-0 flex items-center gap-2 text-[11px] font-semibold">
              ${
                pub.doi
                  ? `<a href="${escapeHtml(pub.doi)}" target="_blank" rel="noopener noreferrer" title="Tautan DOI resmi penerbit (jika sudah aktif)" class="text-[#0B3B91] hover:underline">DOI ↗</a>`
                  : ""
              }
              <a href="${escapeHtml(oaUrl)}" target="_blank" rel="noopener noreferrer" title="Lihat metadata karya di OpenAlex" class="text-slate-600 hover:text-[#0B3B91] hover:underline">OpenAlex ↗</a>
              <a href="${escapeHtml(schUrl)}" target="_blank" rel="noopener noreferrer" title="Cari artikel ini di Google Scholar" class="text-slate-600 hover:text-[#0B3B91] hover:underline">Scholar ↗</a>
            </div>
          </div>`;
        })
        .join("");

      return `
      <article class="lecturer-card bg-white rounded-2xl border border-slate-200/90 shadow-sm flex flex-col justify-between overflow-hidden">
        <div class="p-5 space-y-4">
          <!-- Top Row: Rank Badge + DSDM-style Amber Score Box -->
          <div class="flex items-start justify-between gap-3">
            ${rankBadge}
            <div class="rounded-xl bg-[#FEF9C3] border border-[#FDE68A] px-3 py-1.5 text-center shrink-0 min-w-[84px]">
              <div class="text-lg font-bold text-[#92400E] font-mono-num leading-tight">${item.skor_kecocokan_pct.toFixed(1)}%</div>
              <div class="text-[10px] font-semibold text-[#B45309] uppercase tracking-wide">Kecocokan</div>
            </div>
          </div>

          <!-- Lecturer Identity -->
          <div class="flex items-center gap-3.5">
            ${renderAvatar(item, "w-14 h-14 text-base")}
            <div class="min-w-0">
              <h3 class="text-base font-bold text-slate-900 leading-snug">${escapeHtml(item.nama_dosen)}</h3>
              <div class="text-xs font-semibold text-[#0B3B91] mt-0.5">${escapeHtml(item.prodi)}</div>
              <div class="text-xs text-slate-500 mt-0.5">
                <span class="font-mono-num">${item.jumlah_publikasi_fmipa}</span> publikasi ·
                <span class="font-mono-num">${item.total_sitasi}</span> sitasi ·
                <span class="font-mono-num">${item.jumlah_topik_unik}</span> topik unik
              </div>
            </div>
          </div>

          <!-- Transparent Score Breakdown -->
          <div class="grid grid-cols-2 gap-2.5 text-[11px]">
            <div class="rounded-lg bg-slate-50 border border-slate-100 px-2.5 py-1.5 flex items-center justify-between">
              <span class="text-slate-500 font-medium">Skor Graf GNN (65%)</span>
              <span class="font-mono-num font-bold text-slate-800">${item.skor_gnn.toFixed(4)}</span>
            </div>
            <div class="rounded-lg bg-slate-50 border border-slate-100 px-2.5 py-1.5 flex items-center justify-between">
              <span class="text-slate-500 font-medium">Kemiripan Karya (35%)</span>
              <span class="font-mono-num font-bold text-slate-800">${item.skor_publikasi.toFixed(4)}</span>
            </div>
          </div>

          <!-- Topic Pills -->
          <div class="flex flex-wrap gap-1.5">
            ${topicPills}
            ${extraTopic}
          </div>

          <!-- Supporting Publications -->
          <div class="rounded-xl bg-slate-50/90 border border-slate-200/70 px-3.5 py-2.5">
            <div class="text-[11px] font-semibold uppercase tracking-wider text-slate-500 mb-1">
              Publikasi Pendukung Terdekat
            </div>
            ${pubsHtml || '<div class="text-xs text-slate-400">Belum ada publikasi pendukung.</div>'}
          </div>
        </div>

        <!-- Card Footer Links (DSDM style) -->
        <div class="grid grid-cols-3 border-t border-slate-100 divide-x divide-slate-100 text-xs font-semibold bg-slate-50/40">
          <button type="button" onclick="openLecturerModal('${escapeHtml(item.author_id)}', 'topics')"
                  class="py-2.5 px-2 text-[#0B3B91] hover:bg-blue-50/70 transition cursor-pointer">
            Detail Profil
          </button>
          <button type="button" onclick="openLecturerModal('${escapeHtml(item.author_id)}', 'pubs')"
                  class="py-2.5 px-2 text-slate-700 hover:bg-slate-100 transition cursor-pointer">
            Semua Karya (${item.jumlah_publikasi_fmipa})
          </button>
          <a href="${escapeHtml(item.openalex_url)}" target="_blank" rel="noopener noreferrer"
             class="py-2.5 px-2 text-center text-slate-600 hover:text-[#0B3B91] hover:bg-slate-100 transition">
            OpenAlex ↗
          </a>
        </div>
      </article>`;
    })
    .join("");
}

async function runRecommendation(event) {
  if (event) event.preventDefault();
  const judul = document.getElementById("input-judul").value.trim();
  const abstrak = document.getElementById("input-abstrak").value.trim();
  const filterProdi = document.getElementById("select-rec-prodi").value;
  const topN = parseInt(document.getElementById("select-top-n").value, 10) || 5;

  if (!judul) {
    document.getElementById("input-judul").focus();
    return;
  }

  const btn = document.getElementById("btn-submit-rec");
  btn.disabled = true;
  btn.classList.add("opacity-75");
  renderRecommendationSkeleton();

  try {
    const res = await fetch("/api/recommend", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        judul,
        abstrak,
        filter_prodi: filterProdi,
        top_n: topN,
      }),
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    renderRecommendations(data);
  } catch (err) {
    document.getElementById("rec-results-container").innerHTML = `
      <div class="lg:col-span-2 bg-rose-50 border border-rose-200 rounded-2xl p-5 text-sm text-rose-700">
        Gagal menjalankan inferensi rekomendasi: ${escapeHtml(err.message)}
      </div>`;
  } finally {
    btn.disabled = false;
    btn.classList.remove("opacity-75");
  }
}

function applyPreset(presetId, autoSubmit = true) {
  if (!state.meta || !state.meta.presets) return;
  const preset = state.meta.presets.find((p) => p.id === presetId);
  if (!preset) return;

  document.getElementById("input-judul").value = preset.judul;
  document.getElementById("input-abstrak").value = preset.abstrak;
  document.getElementById("select-rec-prodi").value = preset.default_prodi || "S1 Sains Data";

  document.querySelectorAll(".preset-btn").forEach((b) => {
    const active = b.dataset.presetId === presetId;
    b.classList.toggle("bg-blue-50", active);
    b.classList.toggle("border-[#0B3B91]", active);
    b.classList.toggle("text-[#0B3B91]", active);
  });

  if (autoSubmit) runRecommendation();
}

/* ==================== TAB 2: DIRECTORY ==================== */

function updateSubfieldDropdown() {
  const fieldVal = document.getElementById("dir-filter-field").value;
  const subSel = document.getElementById("dir-filter-subfield");
  const map = (state.meta && state.meta.field_to_subfields) || {};
  const subfields = fieldVal ? map[fieldVal] || [] : [];

  subSel.innerHTML = `<option value="">Pilih sub bidang</option>` +
    subfields.map((s) => `<option value="${escapeHtml(s)}">${escapeHtml(s)}</option>`).join("");
}

async function loadDirectory() {
  const prodi = document.getElementById("dir-filter-prodi").value;
  const field = document.getElementById("dir-filter-field").value;
  const subfield = document.getElementById("dir-filter-subfield").value;
  const q = document.getElementById("dir-search-input").value.trim();

  const params = new URLSearchParams();
  if (prodi) params.set("prodi", prodi);
  if (field) params.set("field", field);
  if (subfield) params.set("subfield", subfield);
  if (q) params.set("q", q);

  const res = await fetch(`/api/lecturers?${params.toString()}`);
  const data = await res.json();
  state.directoryLoaded = true;

  document.getElementById("dir-count-label").textContent = `${data.total} dosen`;
  const grid = document.getElementById("dir-grid");

  if (!data.lecturers || data.lecturers.length === 0) {
    grid.innerHTML = `
      <div class="col-span-full bg-white rounded-2xl border border-slate-200 p-8 text-center text-sm text-slate-500">
        Tidak ada dosen yang cocok dengan saringan pencarian Anda.
      </div>`;
    return;
  }

  grid.innerHTML = data.lecturers
    .map((d) => {
      const pills = (d.top_topics || [])
        .map(
          (t) =>
            `<span class="px-2 py-0.5 rounded-md bg-[#EFF6FF] text-[#1D4ED8] text-[11px] font-medium truncate max-w-full">${escapeHtml(
              t.nama_topik
            )}</span>`
        )
        .join("");
      const extra =
        d.extra_topics_count > 0
          ? `<span class="px-2 py-0.5 rounded-md bg-slate-100 text-slate-600 text-[11px] font-semibold">+${d.extra_topics_count}</span>`
          : "";

      return `
      <article class="lecturer-card bg-white rounded-2xl border border-slate-200/90 shadow-xs flex flex-col justify-between overflow-hidden">
        <div class="p-4 space-y-3">
          <div class="flex items-center justify-between gap-2">
            <span class="inline-flex items-center px-2.5 py-0.5 rounded-full bg-emerald-50 border border-emerald-200 text-emerald-700 text-[11px] font-semibold truncate">
              Terindeks OpenAlex
            </span>
          </div>

          <div class="flex items-center justify-between gap-3 pt-1">
            ${renderAvatar(d, "w-16 h-16 text-lg")}
            <div class="rounded-xl bg-[#FEF9C3] border border-[#FDE68A] px-3 py-1.5 text-center shrink-0 min-w-[76px]">
              <div class="text-lg font-bold text-[#92400E] font-mono-num leading-tight">${d.jumlah_publikasi_fmipa}</div>
              <div class="text-[10px] font-semibold text-[#B45309]">publikasi</div>
            </div>
          </div>

          <div>
            <h3 class="text-sm font-bold text-slate-900 leading-snug">${escapeHtml(d.nama_dosen)}</h3>
            <div class="text-xs font-semibold text-[#0B3B91] mt-0.5">${escapeHtml(d.prodi)}</div>
            <div class="text-[11px] text-slate-500 mt-0.5">
              <span class="font-mono-num">${d.total_sitasi}</span> sitasi ·
              <span class="font-mono-num">${d.jumlah_topik_unik}</span> topik
            </div>
          </div>

          <div class="flex flex-wrap gap-1.5 pt-0.5">
            ${pills}
            ${extra}
          </div>
        </div>

        <div class="grid grid-cols-3 border-t border-slate-100 divide-x divide-slate-100 text-[11px] font-semibold bg-slate-50/40">
          <button type="button" onclick="openLecturerModal('${escapeHtml(d.author_id)}', 'topics')"
                  class="py-2.5 px-1 text-[#0B3B91] hover:bg-blue-50/70 transition cursor-pointer">
            Detail
          </button>
          <button type="button" onclick="openLecturerModal('${escapeHtml(d.author_id)}', 'pubs')"
                  class="py-2.5 px-1 text-slate-700 hover:bg-slate-100 transition cursor-pointer">
            Karya (${d.jumlah_publikasi_fmipa})
          </button>
          <a href="${escapeHtml(d.openalex_url)}" target="_blank" rel="noopener noreferrer"
             class="py-2.5 px-1 text-center text-slate-600 hover:text-[#0B3B91] hover:bg-slate-100 transition">
            OpenAlex
          </a>
        </div>
      </article>`;
    })
    .join("");
}

/* ==================== TAB 3: GRAPH & EVALUATION ==================== */

async function loadEvaluation() {
  const res = await fetch("/api/evaluation");
  const data = await res.json();
  state.evaluationLoaded = true;

  const tbody = document.getElementById("eval-table-body");
  tbody.innerHTML = (data.metrics || [])
    .map((m) => {
      const isMain = String(m.Model).includes("GraphSAGE");
      return `
      <tr class="${isMain ? "bg-blue-50/50 font-semibold text-slate-900" : "text-slate-600"}">
        <td class="py-2.5 pr-2">${escapeHtml(m.Model)}</td>
        <td class="py-2.5 px-2 text-right font-mono-num">${Number(m["ROC-AUC"]).toFixed(4)}</td>
        <td class="py-2.5 px-2 text-right font-mono-num">${Number(m["Average Precision"]).toFixed(4)}</td>
        <td class="py-2.5 px-2 text-right font-mono-num">${Number(m["Filtered MRR (607)"]).toFixed(4)}</td>
        <td class="py-2.5 pl-2 text-right font-mono-num">${Number(m["Hits@10 (Full-607)"]).toFixed(4)}</td>
      </tr>`;
    })
    .join("");
}

/* ==================== LECTURER DETAIL MODAL ==================== */

async function openLecturerModal(authorId, focusSection = "topics") {
  const modal = document.getElementById("lecturer-modal");
  const body = document.getElementById("modal-body");
  modal.classList.remove("hidden");
  document.body.classList.add("overflow-hidden");
  body.innerHTML = `<div class="py-10 text-center text-sm text-slate-500">Memuat profil dan rekam jejak publikasi...</div>`;

  const res = await fetch(`/api/lecturers/${encodeURIComponent(authorId)}`);
  if (!res.ok) {
    body.innerHTML = `<div class="text-sm text-rose-600">Profil dosen tidak ditemukan.</div>`;
    return;
  }
  const d = await res.json();

  document.getElementById("modal-avatar").innerHTML = renderAvatar(d, "w-12 h-12 text-sm");
  document.getElementById("modal-name").textContent = d.nama_dosen;
  document.getElementById("modal-prodi").textContent = d.prodi;
  document.getElementById("modal-openalex-link").setAttribute("href", d.openalex_url);

  const topicsHtml = (d.topics || [])
    .map(
      (t) => `
      <div class="flex items-center justify-between gap-3 px-3 py-2 rounded-xl bg-slate-50 border border-slate-100 text-xs">
        <div class="min-w-0">
          <div class="font-semibold text-slate-800">${escapeHtml(t.nama_topik)}</div>
          <div class="text-[11px] text-slate-500">${escapeHtml(t.field)} · ${escapeHtml(t.subfield)}</div>
        </div>
        <span class="shrink-0 font-mono-num text-[11px] font-semibold bg-blue-50 text-[#0B3B91] px-2 py-0.5 rounded-md">
          ${t.frekuensi_publikasi} karya
        </span>
      </div>`
    )
    .join("");

  const pubsHtml = (d.publications || [])
    .map((p, idx) => {
      const oaUrl = p.openalex_work_url || (p.work_id ? `https://openalex.org/${p.work_id}` : "#");
      const schUrl = p.scholar_url || `https://scholar.google.com/scholar?q=${encodeURIComponent(p.judul || "")}`;
      return `
      <div class="py-2.5 border-b last:border-b-0 border-slate-100 flex items-start justify-between gap-3 text-xs">
        <div class="min-w-0">
          <div class="text-slate-900 font-medium leading-snug">
            <span class="text-slate-400 font-mono-num mr-1.5">${idx + 1}.</span>${escapeHtml(p.judul)}
          </div>
          <div class="mt-1 flex flex-wrap items-center gap-2 text-[11px] text-slate-500">
            <span class="font-mono-num font-semibold text-slate-700 bg-slate-100 px-1.5 py-0.5 rounded">${p.tahun_terbit}</span>
            <span>${escapeHtml(p.jenis_publikasi)}</span>
            <span>·</span>
            <span class="font-mono-num">${p.jumlah_sitasi} sitasi</span>
          </div>
        </div>
        <div class="shrink-0 flex flex-wrap items-center gap-1.5">
          ${
            p.doi
              ? `<a href="${escapeHtml(p.doi)}" target="_blank" rel="noopener noreferrer" class="px-2 py-1 rounded-lg border border-slate-200 hover:border-[#0B3B91] text-[11px] font-semibold text-[#0B3B91]">DOI ↗</a>`
              : ""
          }
          <a href="${escapeHtml(oaUrl)}" target="_blank" rel="noopener noreferrer" class="px-2 py-1 rounded-lg border border-slate-200 hover:border-[#0B3B91] text-[11px] font-semibold text-slate-700 hover:text-[#0B3B91]">OpenAlex ↗</a>
          <a href="${escapeHtml(schUrl)}" target="_blank" rel="noopener noreferrer" class="px-2 py-1 rounded-lg border border-slate-200 hover:border-[#0B3B91] text-[11px] font-semibold text-slate-700 hover:text-[#0B3B91]">Scholar ↗</a>
        </div>
      </div>`;
    })
    .join("");

  body.innerHTML = `
    <div class="grid grid-cols-2 sm:grid-cols-4 gap-3">
      <div class="rounded-xl bg-slate-50 border border-slate-200/70 p-3">
        <div class="text-[11px] text-slate-500">Publikasi FMIPA</div>
        <div class="text-lg font-bold text-slate-900 font-mono-num">${d.jumlah_publikasi_fmipa}</div>
      </div>
      <div class="rounded-xl bg-slate-50 border border-slate-200/70 p-3">
        <div class="text-[11px] text-slate-500">Total Sitasi</div>
        <div class="text-lg font-bold text-slate-900 font-mono-num">${d.total_sitasi}</div>
      </div>
      <div class="rounded-xl bg-slate-50 border border-slate-200/70 p-3">
        <div class="text-[11px] text-slate-500">Topik Unik</div>
        <div class="text-lg font-bold text-slate-900 font-mono-num">${d.jumlah_topik_unik}</div>
      </div>
      <div class="rounded-xl bg-slate-50 border border-slate-200/70 p-3">
        <div class="text-[11px] text-slate-500">Klaster Tematik</div>
        <div class="text-lg font-bold text-[#0B3B91] font-mono-num">Komunitas #${d.komunitas_tematik}</div>
      </div>
    </div>

    <div id="modal-sec-topics">
      <h4 class="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2.5">Top Topik Penelitian Terkait (${d.total_topics_count})</h4>
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-2">${topicsHtml}</div>
    </div>

    <div id="modal-sec-pubs">
      <h4 class="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2">Daftar Publikasi Terindeks OpenAlex (${d.publications.length})</h4>
      <div class="rounded-xl border border-slate-200 px-3.5 py-1 bg-white">${pubsHtml}</div>
    </div>
  `;

  if (focusSection === "pubs") {
    const pubSec = document.getElementById("modal-sec-pubs");
    if (pubSec) pubSec.scrollIntoView({ behavior: "smooth", block: "start" });
  }
}

function closeLecturerModal() {
  document.getElementById("lecturer-modal").classList.add("hidden");
  document.body.classList.remove("overflow-hidden");
}

window.openLecturerModal = openLecturerModal;

/* ==================== INITIALIZATION ==================== */

async function initApp() {
  const res = await fetch("/api/meta");
  state.meta = await res.json();

  document.querySelectorAll("[data-tab]").forEach((btn) => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab));
  });

  document.querySelectorAll(".preset-btn").forEach((btn) => {
    btn.addEventListener("click", () => applyPreset(btn.dataset.presetId, true));
  });

  document.getElementById("btn-reset-form").addEventListener("click", () => {
    document.getElementById("input-judul").value = "";
    document.getElementById("input-abstrak").value = "";
    document.querySelectorAll(".preset-btn").forEach((b) => {
      b.classList.remove("bg-blue-50", "border-[#0B3B91]", "text-[#0B3B91]");
    });
    document.getElementById("input-judul").focus();
  });

  document.getElementById("recommend-form").addEventListener("submit", runRecommendation);

  document.getElementById("dir-filter-prodi").addEventListener("change", loadDirectory);
  document.getElementById("dir-filter-field").addEventListener("change", () => {
    updateSubfieldDropdown();
    loadDirectory();
  });
  document.getElementById("dir-filter-subfield").addEventListener("change", loadDirectory);
  document.getElementById("dir-search-form").addEventListener("submit", (e) => {
    e.preventDefault();
    loadDirectory();
  });
  document.getElementById("dir-clear-filters").addEventListener("click", () => {
    document.getElementById("dir-filter-prodi").value = "";
    document.getElementById("dir-filter-field").value = "";
    updateSubfieldDropdown();
    document.getElementById("dir-search-input").value = "";
    loadDirectory();
  });

  document.getElementById("modal-close-btn").addEventListener("click", closeLecturerModal);
  document.getElementById("modal-close-footer").addEventListener("click", closeLecturerModal);
  document.getElementById("lecturer-modal").addEventListener("click", (e) => {
    if (e.target.id === "lecturer-modal") closeLecturerModal();
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") closeLecturerModal();
  });

  // Populate initial recommendations automatically using Preset 1
  if (state.meta.presets && state.meta.presets.length > 0) {
    applyPreset(state.meta.presets[0].id, true);
  }
}

document.addEventListener("DOMContentLoaded", initApp);
