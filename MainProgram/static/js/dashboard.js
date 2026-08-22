/* 控制台页交互 */
(function () {
  "use strict";

  function toast(msg, type) {
    const wrap = document.getElementById("toast-wrap");
    const icons = {
      success: '<svg class="t-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12.5l5 5L20 7"/></svg>',
      error: '<svg class="t-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M15 9l-6 6M9 9l6 6"/></svg>',
    };
    const el = document.createElement("div");
    el.className = "toast " + type;
    el.innerHTML = icons[type] + "<span>" + msg + "</span>";
    wrap.appendChild(el);
    setTimeout(() => { el.classList.add("hide"); setTimeout(() => el.remove(), 300); }, 3000);
  }

  // 加载用户信息
  fetch("/api/me", { credentials: "same-origin" })
    .then(r => {
      if (r.status === 401) { location.href = "/"; return; }
      return r.json();
    })
    .then(d => {
      if (!d || !d.ok) return;
      const u = d.user;
      const displayName = u.name || u.username;
      const LEVELS = { 1: "普通用户", 2: "SVIP", 3: "管理员" };
      const lv = u.level != null ? u.level : 1;
      document.getElementById("welcome").textContent = "你好，" + displayName;
      document.getElementById("avatar").textContent = displayName[0].toUpperCase();
      document.getElementById("u-name").textContent = displayName;
      document.getElementById("u-mail").textContent = u.email;
      document.getElementById("stat-status").textContent = u.is_active ? "已验证" : "已禁用";
      document.getElementById("stat-level").textContent = "Lv" + lv + " · " + (LEVELS[lv] || "普通用户");
      document.getElementById("stat-created").textContent = (u.created_at || "").slice(0, 10);
      document.getElementById("detail-name").textContent = u.name || "-";
      document.getElementById("detail-username").textContent = u.username;
      document.getElementById("detail-email").textContent = u.email;
      document.getElementById("detail-id").textContent = u.id;
      document.getElementById("detail-role").textContent = u.is_admin ? "管理员" : "普通用户";
    })
    .catch(() => location.href = "/");

  // 应用广场
  function loadApps() {
    const esc = (s) => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
    fetch("/api/portal/apps", { credentials: "same-origin" })
      .then(r => r.json())
      .then(d => {
        if (!d || !d.ok) return;
        const grid = document.getElementById("app-grid");
        const LEVELS = { 1: "普通用户", 2: "SVIP", 3: "管理员" };
        if (!d.apps.length) {
          grid.innerHTML = '<p style="font-size:13px;color:var(--slate-400);padding:12px 0;">暂无可用服务</p>';
          return;
        }
        grid.innerHTML = d.apps.map(a => {
          if (a.accessible) {
            return `<div class="app-item">
              <div class="app-top"><span class="app-name">${esc(a.name)}</span></div>
              <div class="app-desc">${esc(a.description || "暂无简介")}</div>
              <div class="app-foot">
                <span class="app-level">需 Lv${a.min_level} · ${LEVELS[a.min_level] || ""}</span>
                <button class="app-enter" data-enter="${esc(a.app_id)}">进入</button>
              </div>
            </div>`;
          }
          return `<div class="app-item locked">
            <div class="app-top"><span class="app-name">${esc(a.name)}</span></div>
            <div class="app-desc">${esc(a.description || "暂无简介")}</div>
            <div class="app-foot">
              <span class="app-level">需要 Lv${a.min_level} · ${LEVELS[a.min_level] || ""}</span>
              <span class="app-lock-tag">等级不足</span>
            </div>
          </div>`;
        }).join("");

        grid.querySelectorAll("[data-enter]").forEach(btn => {
          btn.addEventListener("click", () => {
            location.href = "/sso/authorize?app_id=" + encodeURIComponent(btn.dataset.enter);
          });
        });
      })
      .catch(() => {});
  }
  loadApps();

  // 退出
  document.getElementById("logout-btn").addEventListener("click", async () => {
    const btn = document.getElementById("logout-btn");
    btn.disabled = true; btn.textContent = "退出中...";
    try {
      const r = await fetch("/api/logout", { method: "POST", credentials: "same-origin" });
      const d = await r.json();
      toast(d.message || "已退出", "success");
      setTimeout(() => location.href = "/", 600);
    } catch (e) {
      btn.disabled = false; btn.textContent = "退出登录";
      toast("网络异常", "error");
    }
  });
})();
