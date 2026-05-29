(function attachDcDashboardQuickEntries() {
  "use strict";

  var ROOT_ID = "dc-dashboard-quick-entries";
  var STATUS_URL = "/api/plug/system_entries/status";
  var POLL_MS = 5000;
  var DEFAULT_ENTRIES = [
    {
      name: "Hermes Agent 官方 WebUI",
      url: "http://localhost:9119/",
      hint: "Hermes Agent 官方 UI / sessions 列表",
      alive: null,
    },
    {
      name: "Hermes Agent 第三方 WebUI",
      url: "http://localhost:8787/",
      hint: "EKKOLearnAI/hermes-web-ui 第三方界面",
      alive: null,
    },
    {
      name: "OpenClaw",
      url: "http://localhost:4312/",
      hint: "OpenClaw 控制台",
      alive: null,
      on_demand_kick: "http://localhost:9120/kick",
    },
  ];

  var state = {
    entries: DEFAULT_ENTRIES,
    authorized: true,
    lastError: "",
  };

  function ensureStyles() {
    if (document.getElementById(ROOT_ID + "-styles")) {
      return;
    }

    var style = document.createElement("style");
    style.id = ROOT_ID + "-styles";
    style.textContent =
      "#" +
      ROOT_ID +
      "{" +
      "position:fixed;top:7px;right:clamp(220px,16vw,360px);z-index:2147483000;" +
      "width:max-content;height:38px;display:inline-flex;align-items:center;justify-content:center;gap:0;padding:0;overflow:hidden;" +
      "border:1px solid rgba(148,163,184,.36);border-radius:8px;" +
      "background:rgba(255,255,255,.96);box-shadow:0 8px 24px rgba(15,23,42,.10);" +
      "backdrop-filter:blur(12px);font:13px/1.2 -apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;" +
      "}" +
      "#" +
      ROOT_ID +
      "[hidden]{display:none!important}" +
      "#" +
      ROOT_ID +
      " .dcqe-title{height:100%;display:inline-flex;align-items:center;justify-content:center;color:#334155;font-weight:650;padding:0 18px;white-space:nowrap}" +
      "#" +
      ROOT_ID +
      " .dcqe-actions{display:flex;align-items:center;justify-content:center;gap:0;height:100%}" +
      "#" +
      ROOT_ID +
      " .dcqe-link{height:100%;display:inline-flex;align-items:center;justify-content:center;gap:8px;padding:0 16px;" +
      "border-left:1px solid rgba(148,163,184,.28);" +
      "border-radius:0;background:transparent;color:#0f172a;" +
      "text-decoration:none;font-weight:650;white-space:nowrap;transition:background .15s,color .15s}" +
      "#" +
      ROOT_ID +
      " .dcqe-link:hover{background:rgba(59,130,246,.08);color:#0b3f8a}" +
      "#" +
      ROOT_ID +
      " .dcqe-dot{width:8px;height:8px;border-radius:50%;background:#94a3b8;box-shadow:none}" +
      "#" +
      ROOT_ID +
      " .dcqe-link[data-state='online'] .dcqe-dot{background:#10b981;box-shadow:none}" +
      "#" +
      ROOT_ID +
      " .dcqe-link[data-state='offline'] .dcqe-dot{background:#ef4444;box-shadow:none}" +
      "@media (max-width: 760px){" +
      "#" +
      ROOT_ID +
      "{left:10px;right:10px;top:auto;bottom:12px;width:auto;height:42px;gap:0;padding:0;overflow-x:auto}" +
      "#" +
      ROOT_ID +
      " .dcqe-title{display:none}" +
      "#" +
      ROOT_ID +
      " .dcqe-link{flex:1;justify-content:center;min-width:max-content}" +
      "}" +
      "@media (prefers-color-scheme: dark){" +
      "#" +
      ROOT_ID +
      "{background:rgba(15,23,42,.88);border-color:rgba(100,116,139,.46);box-shadow:0 8px 24px rgba(0,0,0,.28)}" +
      "#" +
      ROOT_ID +
      " .dcqe-title{color:#cbd5e1}" +
      "#" +
      ROOT_ID +
      " .dcqe-link{background:transparent;color:#e5e7eb}" +
      "#" +
      ROOT_ID +
      " .dcqe-link:hover{background:rgba(59,130,246,.16);color:#bfdbfe}" +
      "}";
    document.head.appendChild(style);
  }

  function stateName(alive) {
    if (alive === true) {
      return "online";
    }
    if (alive === false) {
      return "offline";
    }
    return "checking";
  }

  function stateLabel(alive) {
    if (alive === true) {
      return "在线";
    }
    if (alive === false) {
      return "离线";
    }
    return "检查中";
  }

  function visibleEntries() {
    return state.entries.filter(function (entry) {
      return (
        entry &&
        entry.url &&
        /Hermes.*WebUI|OpenClaw/i.test(entry.name || "")
      );
    });
  }

  function browserLocalUrl(url) {
    if (!url) {
      return "";
    }
    try {
      var parsed = new URL(url, window.location.href);
      if (
        (parsed.hostname === "127.0.0.1" || parsed.hostname === "::1") &&
        (window.location.hostname === "localhost" ||
          window.location.hostname === "127.0.0.1" ||
          window.location.hostname === "::1")
      ) {
        parsed.hostname = window.location.hostname;
      }
      return parsed.href;
    } catch (_) {
      return url;
    }
  }

  function ensureRoot() {
    ensureStyles();
    var root = document.getElementById(ROOT_ID);
    if (root) {
      return root;
    }

    root = document.createElement("nav");
    root.id = ROOT_ID;
    root.setAttribute("aria-label", "系统快捷入口");
    document.body.appendChild(root);
    return root;
  }

  function openEntry(event, entry) {
    if (!entry || !entry.url) {
      return;
    }
    if (entry.alive !== false || !entry.on_demand_kick) {
      return;
    }

    event.preventDefault();
    window.open(browserLocalUrl(entry.on_demand_kick), "_blank", "noopener");
  }

  function render() {
    if (!document.body) {
      return;
    }

    var root = ensureRoot();
    var entries = visibleEntries();
    root.hidden = !state.authorized || entries.length === 0;
    if (root.hidden) {
      return;
    }

    root.textContent = "";
    var title = document.createElement("span");
    title.className = "dcqe-title";
    title.textContent = "系统入口";
    root.appendChild(title);

    var actions = document.createElement("div");
    actions.className = "dcqe-actions";
    root.appendChild(actions);

    entries.forEach(function (entry) {
      var link = document.createElement("a");
      var status = stateLabel(entry.alive);
      var href =
        entry.alive === false && entry.on_demand_kick
          ? browserLocalUrl(entry.on_demand_kick)
          : browserLocalUrl(entry.url);
      link.className = "dcqe-link";
      link.href = href;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      link.dataset.state = stateName(entry.alive);
      link.title = (entry.hint || entry.name) + " - " + status;

      var dot = document.createElement("span");
      dot.className = "dcqe-dot";
      dot.setAttribute("aria-hidden", "true");
      link.appendChild(dot);

      var label = document.createElement("span");
      label.textContent = entry.name;
      link.appendChild(label);

      link.addEventListener("click", function (event) {
        openEntry(event, entry);
      });
      actions.appendChild(link);
    });
  }

  function normalizePayload(payload) {
    var data = payload && payload.data ? payload.data : payload;
    if (data && data.data && Array.isArray(data.data.entries)) {
      data = data.data;
    }
    if (!data || !Array.isArray(data.entries)) {
      throw new Error("entries missing");
    }
    return data.entries;
  }

  function refreshStatus() {
    fetch(STATUS_URL, {
      credentials: "include",
      cache: "no-store",
      headers: { Accept: "application/json" },
    })
      .then(function (response) {
        if (response.status === 401 || response.status === 403) {
          state.authorized = false;
          throw new Error("unauthorized");
        }
        if (!response.ok) {
          throw new Error("HTTP " + response.status);
        }
        return response.json();
      })
      .then(function (payload) {
        state.entries = normalizePayload(payload);
        state.authorized = true;
        state.lastError = "";
        render();
      })
      .catch(function (error) {
        state.lastError = error && error.message ? error.message : "status failed";
        if (state.lastError !== "unauthorized") {
          state.authorized = true;
        }
        render();
      });
  }

  function start() {
    render();
    refreshStatus();
    window.setInterval(refreshStatus, POLL_MS);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", start, { once: true });
  } else {
    start();
  }
})();
