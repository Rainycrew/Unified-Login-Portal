/* ==========================================================================
   XiaoWu 统一登录门户 · 管理后台交互（用户管理 + 邮件模板管理）
   ========================================================================== */
(function () {
  "use strict";

  const $ = (s) => document.querySelector(s);
  const $$ = (s) => document.querySelectorAll(s);

  // -------------------------------------------------------------------------
  // Toast
  // -------------------------------------------------------------------------
  function toast(msg, type = "info") {
    const wrap = $("#toast-wrap");
    const icons = {
      info: '<svg class="t-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="M12 8h.01M12 11v5"/></svg>',
      success: '<svg class="t-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12.5l5 5L20 7"/></svg>',
      error: '<svg class="t-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M15 9l-6 6M9 9l6 6"/></svg>',
    };
    const el = document.createElement("div");
    el.className = "toast " + type;
    el.innerHTML = icons[type] + "<span>" + msg + "</span>";
    wrap.appendChild(el);
    setTimeout(() => { el.classList.add("hide"); setTimeout(() => el.remove(), 300); }, 3500);
  }

  async function api(url, data, method = "POST") {
    const opts = { method, credentials: "same-origin" };
    if (data !== undefined) { opts.headers = { "Content-Type": "application/json" }; opts.body = JSON.stringify(data); }
    const res = await fetch(url, opts);
    let json = {};
    try { json = await res.json(); } catch (e) { /* ignore */ }
    return { status: res.status, ...json };
  }

  function errMsg(r, fallback) { return r.detail || r.message || fallback; }

  // -------------------------------------------------------------------------
  // 通用模态框
  // -------------------------------------------------------------------------
  const modal = {
    onOk: null,
    open({ title, desc, pw = null, showEmail = false, showCancel = false, okText = "确定" }) {
      $("#modal-title").textContent = title;
      $("#modal-desc").textContent = desc;
      $("#modal-pw").style.display = pw ? "block" : "none";
      $("#modal-pw").textContent = pw || "";
      $("#modal-email-row").style.display = showEmail ? "inline-flex" : "none";
      $("#modal-send-email").checked = false;
      $("#modal-cancel").style.display = showCancel ? "inline-block" : "none";
      $("#modal-ok").textContent = okText;
      $("#modal").classList.add("show");
    },
    close() { $("#modal").classList.remove("show"); this.onOk = null; },
  };
  $("#modal-cancel").addEventListener("click", () => modal.close());
  $("#modal").addEventListener("click", (e) => { if (e.target === $("#modal")) modal.close(); });
  $("#modal-ok").addEventListener("click", () => { if (modal.onOk) modal.onOk(); });

  // -------------------------------------------------------------------------
  // 视图切换
  // -------------------------------------------------------------------------
  function switchView(name) {
    $$(".side-item[data-view]").forEach(b => b.classList.toggle("active", b.dataset.view === name));
    $("#view-users").style.display = name === "users" ? "block" : "none";
    $("#view-templates").style.display = name === "templates" ? "block" : "none";
    $("#view-apps").style.display = name === "apps" ? "block" : "none";
    $("#view-styles").style.display = name === "styles" ? "block" : "none";
  }
  $$(".side-item[data-view]").forEach(b => b.addEventListener("click", () => switchView(b.dataset.view)));

  // -------------------------------------------------------------------------
  // 管理员登录
  // -------------------------------------------------------------------------
  function setLoginLoading(loading) {
    $("#admin-login-btn").classList.toggle("loading", loading);
    $("#admin-login-btn").disabled = loading;
  }
  $("#admin-login-btn").addEventListener("click", async () => {
    const username = $("#admin-username").value.trim();
    const password = $("#admin-password").value;
    if (!username || !password) { toast("请输入管理员账号和密码", "error"); return; }
    setLoginLoading(true);
    const r = await api("/api/admin/login", { username, password });
    setLoginLoading(false);
    if (r.ok) {
      toast("登录成功", "success");
      showPanel();
    } else toast(errMsg(r, "登录失败"), "error");
  });

  // 登录方式切换：账号密码 / 密钥
  function switchLoginMode(mode) {
    $("#tab-password").classList.toggle("active", mode === "password");
    $("#tab-key").classList.toggle("active", mode === "key");
    $("#pane-password").style.display = mode === "password" ? "block" : "none";
    $("#pane-key").style.display = mode === "key" ? "block" : "none";
  }
  $("#tab-password").addEventListener("click", () => switchLoginMode("password"));
  $("#tab-key").addEventListener("click", () => switchLoginMode("key"));

  // 读取密钥文件内容
  $("#admin-key-file").addEventListener("change", (e) => {
    const file = e.target.files[0];
    if (!file) return;
    $("#key-file-name").textContent = file.name;
    const reader = new FileReader();
    reader.onload = () => {
      $("#admin-key").value = (reader.result || "").trim();
    };
    reader.readAsText(file);
  });

  // 密钥登录
  function setKeyLoading(loading) {
    $("#admin-key-btn").classList.toggle("loading", loading);
    $("#admin-key-btn").disabled = loading;
  }
  $("#admin-key-btn").addEventListener("click", async () => {
    const key = $("#admin-key").value.trim();
    if (!key) { $("#admin-key-hint").textContent = "请输入密钥或选择密钥文件"; $("#admin-key-hint").classList.add("show"); return; }
    $("#admin-key-hint").classList.remove("show");
    setKeyLoading(true);
    const r = await api("/api/admin/login-with-key", { secret_key: key });
    setKeyLoading(false);
    if (r.ok) {
      toast("登录成功", "success");
      showPanel();
    } else toast(errMsg(r, "密钥错误"), "error");
  });

  function showPanel() {
    $("#admin-login").style.display = "none";
    $("#admin-panel").style.display = "flex";
    loadUsers();
    loadTemplates();
    loadApps();
    loadStyles();
  }

  // 语言切换后重新加载动态内容
  window.__onLangChange = () => {
    if ($("#admin-panel").style.display !== "none") {
      loadUsers();
      loadTemplates();
      loadApps();
      loadStyles();
    }
  };

  $("#admin-logout").addEventListener("click", async () => {
    await api("/api/admin/logout");
    location.reload();
  });

  // 登录态检查
  fetch("/api/admin/me", { credentials: "same-origin" })
    .then(r => r.ok ? r.json() : Promise.reject())
    .then(d => { if (d.ok) showPanel(); })
    .catch(() => {});

  // -------------------------------------------------------------------------
  // 用户管理
  // -------------------------------------------------------------------------
  function escapeHtml(s) { return String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])); }
  const LEVELS = { 1: "普通用户", 2: "SVIP", 3: "管理员" };
  function levelText(level) { return "Lv" + level + " · " + I18N.t(LEVELS[level] || "普通用户"); }

  async function loadUsers() {
    const r = await api("/api/admin/users", undefined, "GET");
    if (!r.ok) { toast(errMsg(r, "加载用户失败"), "error"); return; }
    const tbody = $("#user-tbody");
    tbody.innerHTML = r.users.map(u => {
      const status = u.is_active ? '<span class="badge active">' + I18N.t("正常") + '</span>' : '<span class="badge disabled">' + I18N.t("已禁用") + '</span>';
      const role = u.is_admin ? ' <span class="badge admin">' + I18N.t("管理员") + '</span>' : "";
      return `<tr>
        <td>${u.id}</td>
        <td>${escapeHtml(u.name || "-")}</td>
        <td>${escapeHtml(u.username)}${role}</td>
        <td>${escapeHtml(u.email)}</td>
        <td>${levelText(u.level != null ? u.level : 1)}</td>
        <td>${status}</td>
        <td>${(u.created_at || "").slice(0, 10)}</td>
        <td style="text-align:right;white-space:nowrap;">
          <button class="btn-sm" data-act="edit" data-id="${u.id}" data-name="${escapeHtml(u.name || "")}" data-level="${u.level != null ? u.level : 1}">${I18N.t("编辑")}</button>
          <button class="btn-sm" data-act="toggle" data-id="${u.id}">${I18N.t(u.is_active ? "禁用" : "启用")}</button>
          <button class="btn-sm" data-act="reset" data-id="${u.id}" data-name="${escapeHtml(u.username)}">${I18N.t("重置密码")}</button>
          <button class="btn-sm danger" data-act="delete" data-id="${u.id}" data-name="${escapeHtml(u.username)}">${I18N.t("删除")}</button>
        </td>
      </tr>`;
    }).join("");

    // 统计
    const r2 = await api("/api/admin/stats", undefined, "GET");
    if (r2.ok) {
      $("#user-stats").innerHTML = `
        <div class="stat-card"><div class="label">${I18N.t("用户总数")}</div><div class="value">${r2.total}</div></div>
        <div class="stat-card"><div class="label">${I18N.t("正常")}</div><div class="value">${r2.active}</div></div>
        <div class="stat-card"><div class="label">${I18N.t("已禁用")}</div><div class="value">${r2.disabled}</div></div>`;
    }
  }

  $("#refresh-users").addEventListener("click", loadUsers);
  $("#user-tbody").addEventListener("click", (e) => {
    const btn = e.target.closest("[data-act]");
    if (!btn) return;
    const act = btn.dataset.act, id = btn.dataset.id, name = btn.dataset.name;
    if (act === "toggle") toggleUser(id);
    else if (act === "edit") openEdit(id, name, btn.dataset.level);
    else if (act === "reset") confirmReset(id, name);
    else if (act === "delete") confirmDelete(id, name);
  });

  async function toggleUser(id) {
    const r = await api(`/api/admin/users/${id}/toggle-active`);
    if (r.ok) { toast(r.message, "success"); loadUsers(); }
    else toast(errMsg(r, "操作失败"), "error");
  }

  // 编辑用户（姓名/等级）
  let editingUserId = null;
  function openEdit(id, name, level) {
    editingUserId = id;
    $("#edit-name").value = name || "";
    $("#edit-level").value = level != null ? level : 1;
    $("#edit-modal").classList.add("show");
  }
  function closeEdit() { $("#edit-modal").classList.remove("show"); editingUserId = null; }
  $("#edit-cancel").addEventListener("click", closeEdit);
  $("#edit-modal").addEventListener("click", (e) => { if (e.target === $("#edit-modal")) closeEdit(); });
  $("#edit-save").addEventListener("click", async () => {
    if (editingUserId === null) return;
    const r = await api(`/api/admin/users/${editingUserId}`, {
      name: $("#edit-name").value.trim(),
      level: parseInt($("#edit-level").value) || 1,
    }, "PUT");
    if (r.ok) { toast("已更新", "success"); closeEdit(); loadUsers(); }
    else toast(errMsg(r, "更新失败"), "error");
  });

  function confirmReset(id, name) {
    modal.open({
      title: "重置密码",
      desc: `确定要重置用户「${name}」的密码吗？将生成一个随机新密码。`,
      showEmail: true, showCancel: true, okText: "确认重置",
    });
    modal.onOk = async () => {
      const sendEmail = $("#modal-send-email").checked;
      const r = await api(`/api/admin/users/${id}/reset-password`, { send_email: sendEmail });
      if (r.ok) {
        modal.open({
          title: "密码已重置",
          desc: `用户「${name}」的新密码如下（${r.email_sent ? "已邮件通知" : "未发送邮件"}），请妥善转交。`,
          pw: r.new_password, okText: "关闭",
        });
        modal.onOk = () => modal.close();
      } else {
        toast(errMsg(r, "重置失败"), "error");
        modal.close();
      }
    };
  }

  function confirmDelete(id, name) {
    modal.open({
      title: "删除账号",
      desc: `确定要删除用户「${name}」吗？此操作不可恢复。`,
      showCancel: true, okText: "确认删除",
    });
    modal.onOk = async () => {
      const r = await api(`/api/admin/users/${id}`, undefined, "DELETE");
      modal.close();
      if (r.ok) { toast("账号已删除", "success"); loadUsers(); }
      else toast(errMsg(r, "删除失败"), "error");
    };
  }

  // -------------------------------------------------------------------------
  // 邮件模板管理
  // -------------------------------------------------------------------------
  let templates = [];
  let currentId = null;

  async function loadTemplates() {
    const r = await api("/api/admin/email-templates", undefined, "GET");
    if (!r.ok) return;
    templates = r.templates;
    renderTplList();
    if (templates.length && currentId === null) selectTemplate(templates[0].id);
  }

  function renderTplList() {
    $("#tpl-list").innerHTML = templates.map(t => `
      <div class="tpl-item ${t.id === currentId ? "active" : ""}" data-id="${t.id}">
        <div class="tpl-name">${escapeHtml(t.name)}</div>
        <div class="tpl-code">${escapeHtml(t.code)}</div>
      </div>`).join("");
  }

  $("#tpl-list").addEventListener("click", (e) => {
    const item = e.target.closest(".tpl-item");
    if (item) selectTemplate(parseInt(item.dataset.id));
  });

  function selectTemplate(id) {
    const t = templates.find(x => x.id === id);
    if (!t) return;
    currentId = id;
    $("#tpl-subject").value = t.subject;
    $("#tpl-html").value = t.html_body;
    renderTplList();
    $("#preview-pane").style.display = "none";
  }

  $("#save-template").addEventListener("click", async () => {
    if (currentId === null) { toast("请先选择模板", "error"); return; }
    const r = await api(`/api/admin/email-templates/${currentId}`, {
      subject: $("#tpl-subject").value, html_body: $("#tpl-html").value,
    }, "PUT");
    if (r.ok) toast("模板已保存", "success");
    else toast(errMsg(r, "保存失败"), "error");
  });

  $("#preview-template").addEventListener("click", async () => {
    const r = await api("/api/admin/email-templates/preview", {
      subject: $("#tpl-subject").value, html_body: $("#tpl-html").value,
    });
    if (r.ok) {
      $("#preview-pane").style.display = "block";
      const frame = $("#preview-frame");
      frame.srcdoc = r.html;
    } else toast(errMsg(r, "预览失败"), "error");
  });

  $("#new-template").addEventListener("click", () => {
    const code = prompt("请输入模板标识（英文，如 payment_code）：");
    if (!code) return;
    const name = prompt("请输入模板名称（如 支付验证码）：");
    if (!name) return;
    api("/api/admin/email-templates", { code, name, subject: "", html_body: "" })
      .then(r => {
        if (r.ok) { toast("模板已创建", "success"); loadTemplates(); selectTemplate(r.template.id); }
        else toast(errMsg(r, "创建失败"), "error");
      });
  });

  // -------------------------------------------------------------------------
  // 应用管理（SSO）
  // -------------------------------------------------------------------------
  async function loadApps() {
    const r = await api("/api/admin/apps", undefined, "GET");
    if (!r.ok) return;
    currentApps = r.apps;
    const opts = (cur) => {
      if (!styles.length) return `<option value="${escapeHtml(cur || "pill")}" selected>${escapeHtml(cur || "pill")}</option>`;
      return styles.map(s => `<option value="${escapeHtml(s.code)}" ${s.code === cur ? "selected" : ""}>${escapeHtml(s.name)}</option>`).join("");
    };
    $("#app-tbody").innerHTML = r.apps.map(a => `
      <tr>
        <td>${a.id}</td>
        <td>${escapeHtml(a.name)}</td>
        <td>${levelText(a.min_level)}</td>
        <td>
          <select data-app-ui="${a.id}" style="padding:5px 8px;border:1px solid var(--slate-300);border-radius:7px;font-size:12px;font-family:var(--font);color:var(--slate-700);background:#fff;cursor:pointer;">
            ${opts(a.ui_mode || "pill")}
          </select>
        </td>
        <td><code>${escapeHtml(a.app_id)}</code></td>
        <td style="max-width:160px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;" title="${escapeHtml(a.redirect_uri)}">${escapeHtml(a.redirect_uri)}</td>
        <td>${a.is_active ? '<span class="badge active">' + I18N.t("启用") + '</span>' : '<span class="badge disabled">' + I18N.t("禁用") + '</span>'}</td>
        <td style="text-align:right;white-space:nowrap;">
          <button class="btn-sm" data-app-act="code" data-id="${a.id}">${I18N.t("接入代码")}</button>
          <button class="btn-sm" data-app-act="showsecret" data-id="${a.id}" data-secret="${escapeHtml(a.app_secret)}" data-name="${escapeHtml(a.name)}">${I18N.t("查看密钥")}</button>
          <button class="btn-sm" data-app-act="toggle" data-id="${a.id}">${I18N.t(a.is_active ? "禁用" : "启用")}</button>
          <button class="btn-sm" data-app-act="secret" data-id="${a.id}">${I18N.t("重置密钥")}</button>
          <button class="btn-sm danger" data-app-act="delete" data-id="${a.id}" data-name="${escapeHtml(a.name)}">${I18N.t("删除")}</button>
        </td>
      </tr>`).join("");

    // 一键切换样式
    $("#app-tbody").querySelectorAll("[data-app-ui]").forEach(sel => {
      sel.addEventListener("change", async (e) => {
        const id = sel.dataset.appUi;
        const r2 = await api(`/api/admin/apps/${id}/ui-mode`, { ui_mode: sel.value });
        if (r2.ok) toast("样式已切换", "success");
        else toast(errMsg(r2, "切换失败"), "error");
      });
    });
  }

  $("#app-tbody").addEventListener("click", (e) => {
    const btn = e.target.closest("[data-app-act]");
    if (!btn) return;
    const act = btn.dataset.appAct, id = btn.dataset.id;
    if (act === "toggle") toggleApp(id);
    else if (act === "secret") resetSecret(id);
    else if (act === "showsecret") showSecret(btn.dataset.secret, btn.dataset.name);
    else if (act === "code") showCode(parseInt(id));
    else if (act === "delete") deleteApp(id, btn.dataset.name);
  });

  function showCode(id) {
    const a = currentApps.find(x => x.id === id);
    if (!a) return;
    const code = '<script src="/static/js/sso-client.js"><\/script>\n<script>\nSSO.init({\n  app_id: "' + a.app_id + '",\n  app_secret: "' + a.app_secret + '", // 生产环境请放服务端\n  redirect_uri: "' + a.redirect_uri + '"\n});\n<\/script>';
    $("#code-content").textContent = code;
    $("#code-modal").classList.add("show");
  }
  $("#code-close").addEventListener("click", () => $("#code-modal").classList.remove("show"));
  $("#code-modal").addEventListener("click", (e) => { if (e.target === $("#code-modal")) $("#code-modal").classList.remove("show"); });
  $("#copy-code").addEventListener("click", () => {
    const text = $("#code-content").textContent;
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(() => toast("已复制到剪贴板", "success")).catch(() => fallbackCopy(text));
    } else fallbackCopy(text);
  });
  function fallbackCopy(text) {
    const ta = document.createElement("textarea");
    ta.value = text; document.body.appendChild(ta); ta.select();
    try { document.execCommand("copy"); toast("已复制到剪贴板", "success"); } catch (e) { toast("复制失败，请手动复制", "error"); }
    document.body.removeChild(ta);
  }

  function showSecret(secret, name) {
    modal.open({
      title: "应用密钥",
      desc: `应用「${name}」的 App Secret（用于第三方后端换取用户信息，请妥善保管）：`,
      pw: secret, okText: "关闭",
    });
    modal.onOk = () => modal.close();
  }

  async function toggleApp(id) {
    const r = await api(`/api/admin/apps/${id}/toggle-active`);
    if (r.ok) loadApps();
    else toast(errMsg(r, "操作失败"), "error");
  }

  function resetSecret(id) {
    modal.open({ title: "重置密钥", desc: "确定要重置该应用的 App Secret 吗？旧密钥将立即失效。", showCancel: true, okText: "确认重置" });
    modal.onOk = async () => {
      const r = await api(`/api/admin/apps/${id}/reset-secret`);
      modal.close();
      if (r.ok) { toast("密钥已重置", "success"); loadApps(); }
      else toast(errMsg(r, "重置失败"), "error");
    };
  }

  function deleteApp(id, name) {
    modal.open({ title: "删除应用", desc: `确定要删除应用「${name}」吗？此操作不可恢复。`, showCancel: true, okText: "确认删除" });
    modal.onOk = async () => {
      const r = await api(`/api/admin/apps/${id}`, undefined, "DELETE");
      modal.close();
      if (r.ok) { toast("应用已删除", "success"); loadApps(); }
      else toast(errMsg(r, "删除失败"), "error");
    };
  }

  $("#new-app").addEventListener("click", () => {
    $("#app-name").value = "";
    $("#app-desc").value = "";
    $("#app-redirect").value = "";
    $("#app-min-level").value = "1";
    $("#app-ui-mode").value = "pill";
    $("#app-modal").classList.add("show");
  });
  function closeAppModal() { $("#app-modal").classList.remove("show"); }
  $("#app-cancel").addEventListener("click", closeAppModal);
  $("#app-modal").addEventListener("click", (e) => { if (e.target === $("#app-modal")) closeAppModal(); });
  $("#app-save").addEventListener("click", async () => {
    const name = $("#app-name").value.trim();
    const desc = $("#app-desc").value.trim();
    const redirect = $("#app-redirect").value.trim();
    const minLevel = parseInt($("#app-min-level").value) || 1;
    const uiMode = $("#app-ui-mode").value;
    if (!name) { toast("请填写应用名称", "error"); return; }
    if (!redirect) { toast("请填写回调地址", "error"); return; }
    const r = await api("/api/admin/apps", { name, description: desc, redirect_uri: redirect, min_level: minLevel, ui_mode: uiMode });
    if (r.ok) {
      toast("应用已创建", "success");
      closeAppModal();
      loadApps();
    } else toast(errMsg(r, "创建失败"), "error");
  });

  // -------------------------------------------------------------------------
  // 接入样式管理（SSO 登录态展示样式）
  // -------------------------------------------------------------------------
  let styles = [];
  let currentStyleId = null;
  let currentApps = [];

  async function loadStyles() {
    const r = await api("/api/admin/sso-styles", undefined, "GET");
    if (!r.ok) return;
    styles = r.styles;
    renderStyleList();
    fillUiModeOptions();
    loadApps(); // 刷新应用表格的样式下拉框
    if (styles.length && currentStyleId === null) selectStyle(styles[0].id);
  }

  function renderStyleList() {
    $("#style-list").innerHTML = styles.map(s => `
      <div class="tpl-item ${s.id === currentStyleId ? "active" : ""}" data-id="${s.id}">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
          <div style="min-width:0;">
            <div class="tpl-name">${escapeHtml(s.name)} ${s.is_preset ? '<span class="badge admin" style="margin-left:4px;">预设</span>' : ""}</div>
            <div class="tpl-code">${escapeHtml(s.code)}</div>
          </div>
          ${s.is_preset ? "" : `<button class="btn-sm danger" data-style-del="${s.id}">删除</button>`}
        </div>
      </div>`).join("");
  }

  function fillUiModeOptions() {
    const sel = $("#app-ui-mode");
    sel.innerHTML = styles.map(s => `<option value="${escapeHtml(s.code)}">${escapeHtml(s.name)}</option>`).join("");
  }

  $("#style-list").addEventListener("click", (e) => {
    const del = e.target.closest("[data-style-del]");
    if (del) { deleteStyle(parseInt(del.dataset.styleDel)); return; }
    const item = e.target.closest(".tpl-item");
    if (item) selectStyle(parseInt(item.dataset.id));
  });

  function selectStyle(id) {
    const s = styles.find(x => x.id === id);
    if (!s) return;
    currentStyleId = id;
    $("#style-name").value = s.name;
    $("#style-position").value = s.position || "fixed";
    $("#style-html").value = s.html;
    $("#style-css").value = s.css;
    renderStyleList();
    $("#style-preview-pane").style.display = "none";
  }

  $("#save-style").addEventListener("click", async () => {
    if (currentStyleId === null) { toast("请先选择样式", "error"); return; }
    const r = await api(`/api/admin/sso-styles/${currentStyleId}`, {
      name: $("#style-name").value,
      position: $("#style-position").value,
      html: $("#style-html").value,
      css: $("#style-css").value,
    }, "PUT");
    if (r.ok) { toast("样式已保存", "success"); loadStyles(); }
    else toast(errMsg(r, "保存失败"), "error");
  });

  $("#preview-style").addEventListener("click", async () => {
    const r = await api("/api/admin/sso-styles/preview", {
      html: $("#style-html").value, css: $("#style-css").value,
    });
    if (r.ok) {
      $("#style-preview-pane").style.display = "block";
      const frame = $("#style-preview-frame");
      const filler = '<div style="height:1100px;padding:80px 24px;color:#94a3b8;font-family:sans-serif;font-size:14px;">占位内容 · 向下滚动以查看「随页面滚动」效果</div>';
      const doc = '<!DOCTYPE html><html><head><style>body{margin:0;min-height:100vh;background:linear-gradient(135deg,#eef2ff,#e2e8f0)}</style></head><body>' +
        r.html + filler + "<style>" + r.css + "</style></body></html>";
      frame.srcdoc = doc;
    } else toast(errMsg(r, "预览失败"), "error");
  });

  $("#new-style").addEventListener("click", () => {
    const code = prompt("请输入样式标识（英文，如 my_style）：");
    if (!code) return;
    const name = prompt("请输入样式名称（如 我的样式）：");
    if (!name) return;
    api("/api/admin/sso-styles", { code, name, html: "", css: "" })
      .then(r => {
        if (r.ok) { toast("样式已创建", "success"); loadStyles(); selectStyle(r.style.id); }
        else toast(errMsg(r, "创建失败"), "error");
      });
  });

  function deleteStyle(id) {
    const s = styles.find(x => x.id === id);
    modal.open({ title: "删除样式", desc: `确定要删除样式「${s ? s.name : ""}」吗？`, showCancel: true, okText: "确认删除" });
    modal.onOk = async () => {
      const r = await api(`/api/admin/sso-styles/${id}`, undefined, "DELETE");
      modal.close();
      if (r.ok) { toast("样式已删除", "success"); currentStyleId = null; loadStyles(); }
      else toast(errMsg(r, "删除失败"), "error");
    };
  }
})();
