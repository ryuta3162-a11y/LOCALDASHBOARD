"use strict";

const DATA_URL = "./data/dashboard_data.json";

const numberFmt = new Intl.NumberFormat("ja-JP");

const colors = {
  join: "#10b981", // emerald-500
  leave: "#f43f5e", // rose-500
  net: "#6366f1", // indigo-500
  netNegative: "#ef4444", // red-500
  grid: "rgba(148, 163, 184, 0.2)", // slate-400/20
};

const state = {
  data: null,
  range: "daily", // "daily" | "monthly"
  charts: {
    joinLeave: null,
    net: null,
  },
};

async function loadData() {
  const res = await fetch(`${DATA_URL}?t=${Date.now()}`, { cache: "no-store" });
  if (!res.ok) {
    throw new Error(`データの取得に失敗しました (HTTP ${res.status})`);
  }
  return res.json();
}

function setText(id, value) {
  const el = document.getElementById(id);
  if (el) el.textContent = value;
}

function renderSummary(data) {
  const s = data.summary ?? {};
  setText("generated-at", data.generated_at ?? "-");
  setText("kpi-latest-date", s.latest_date ?? "-");
  setText("kpi-total-join", numberFmt.format(s.total_join ?? 0));
  setText("kpi-total-leave", numberFmt.format(s.total_leave ?? 0));
  setText("kpi-total-net", numberFmt.format(s.total_net ?? 0));
  setText("kpi-latest-join", numberFmt.format(s.latest_join ?? 0));
  setText("kpi-latest-leave", numberFmt.format(s.latest_leave ?? 0));
  setText("kpi-latest-net", numberFmt.format(s.latest_net ?? 0));
}

function pickSeries() {
  const series = state.data?.[state.range];
  return series ?? { labels: [], join: [], leave: [], net: [] };
}

function commonChartOptions() {
  return {
    responsive: true,
    maintainAspectRatio: false,
    interaction: { mode: "index", intersect: false },
    plugins: {
      legend: { position: "top", labels: { boxWidth: 12 } },
      tooltip: {
        callbacks: {
          label: (ctx) =>
            `${ctx.dataset.label}: ${numberFmt.format(ctx.parsed.y ?? 0)}`,
        },
      },
    },
    scales: {
      x: { grid: { color: colors.grid } },
      y: {
        beginAtZero: true,
        grid: { color: colors.grid },
        ticks: { callback: (v) => numberFmt.format(v) },
      },
    },
  };
}

function renderJoinLeaveChart() {
  const { labels, join, leave } = pickSeries();
  const ctx = document.getElementById("chart-join-leave").getContext("2d");

  if (state.charts.joinLeave) {
    state.charts.joinLeave.data.labels = labels;
    state.charts.joinLeave.data.datasets[0].data = join;
    state.charts.joinLeave.data.datasets[1].data = leave;
    state.charts.joinLeave.update();
    return;
  }

  state.charts.joinLeave = new Chart(ctx, {
    type: "bar",
    data: {
      labels,
      datasets: [
        {
          label: "入会数",
          data: join,
          backgroundColor: colors.join,
          borderRadius: 4,
        },
        {
          label: "退会数",
          data: leave,
          backgroundColor: colors.leave,
          borderRadius: 4,
        },
      ],
    },
    options: commonChartOptions(),
  });
}

function renderNetChart() {
  const { labels, net } = pickSeries();
  const ctx = document.getElementById("chart-net").getContext("2d");

  if (state.charts.net) {
    state.charts.net.data.labels = labels;
    state.charts.net.data.datasets[0].data = net;
    state.charts.net.update();
    return;
  }

  state.charts.net = new Chart(ctx, {
    type: "line",
    data: {
      labels,
      datasets: [
        {
          label: "純増数",
          data: net,
          borderColor: colors.net,
          backgroundColor: "rgba(99, 102, 241, 0.15)",
          fill: true,
          tension: 0.25,
          pointRadius: 2,
          pointHoverRadius: 4,
        },
      ],
    },
    options: commonChartOptions(),
  });
}

function renderAll() {
  renderJoinLeaveChart();
  renderNetChart();
}

function setRange(range) {
  state.range = range;
  document.querySelectorAll(".range-btn").forEach((btn) => {
    const active = btn.dataset.range === range;
    btn.classList.toggle("bg-white", active);
    btn.classList.toggle("shadow", active);
    btn.classList.toggle("text-slate-900", active);
    btn.classList.toggle("text-slate-600", !active);
  });
  renderAll();
}

function bindRangeButtons() {
  document.querySelectorAll(".range-btn").forEach((btn) => {
    btn.addEventListener("click", () => setRange(btn.dataset.range));
  });
}

function showError(message) {
  const el = document.getElementById("error-message");
  if (!el) return;
  el.textContent = message;
  el.classList.remove("hidden");
}

async function main() {
  bindRangeButtons();
  try {
    state.data = await loadData();
    renderSummary(state.data);
    setRange("daily");
  } catch (err) {
    console.error(err);
    showError(
      `${err.message} — まずは \`python scripts/process_data.py\` を実行して dashboard_data.json を生成してください。`,
    );
  }
}

document.addEventListener("DOMContentLoaded", main);
