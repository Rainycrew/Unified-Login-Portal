/* ==========================================================================
   XiaoWu SSO 客户端接入脚本（通用）
   第三方网站引入本脚本 + 一行配置，即可自动完成：
     未登录 → 跳门户登录 → 登录后跳回 → 按应用配置的样式展示登录态

   用法（几行代码即可接入）：
   <script src="/static/js/sso-client.js"></script>
   <script>
     SSO.init({
       app_id: "你的 App ID",
       app_secret: "你的 App Secret",   // 仅本地演示；生产请放服务端
       redirect_uri: "本页完整地址"
     });
   </script>

   登录态展示样式由「管理后台 → 接入样式」配置，按 app_id 自动加载。
   ========================================================================== */
(function (global) {
  "use strict";

  var LEVELS = { 1: "普通用户", 2: "SVIP", 3: "管理员" };
  var LEVEL_COLOR = { 1: "#2563eb", 2: "#7c3aed", 3: "#0f172a" };

  function getUser() {
    try { return JSON.parse(localStorage.getItem("sso_user")); } catch (e) { return null; }
  }
  function setUser(u) { localStorage.setItem("sso_user", JSON.stringify(u)); }
  function clearUser() { localStorage.removeItem("sso_user"); }

  function avatarHtml(user) {
    var ch = (user.name || user.username || "?")[0].toUpperCase();
    var color = LEVEL_COLOR[user.level] || "#2563eb";
    return '<span class="sso-avatar" style="background:' + color + '">' + ch + "</span>";
  }
  function levelText(user) {
    return "Lv" + (user.level || 1) + " · " + (LEVELS[user.level] || "普通用户");
  }

  function renderStyle(html, css, position, user) {
    if (!html) return; // none 样式：不渲染
    // 注入 CSS
    var style = document.createElement("style");
    style.textContent = css;
    document.head.appendChild(style);

    var out = html
      .replace(/\{\{avatar\}\}/g, avatarHtml(user))
      .replace(/\{\{name\}\}/g, user.name || user.username)
      .replace(/\{\{level\}\}/g, levelText(user))
      .replace(/\{\{username\}\}/g, user.username)
      .replace(/\{\{email\}\}/g, user.email || "");

    var wrap = document.createElement("div");
    wrap.innerHTML = out.trim();
    var el = wrap.firstChild;
    if (position === "scroll") {
      // 吸顶顶栏：固定在窗口最顶端、占满宽度，内容在其下方滚动
      el.style.position = "fixed";
      el.style.top = "0";
      el.style.left = "0";
      el.style.right = "0";
      el.style.zIndex = "999";
      document.body.insertBefore(el, document.body.firstChild);
      // 补偿 body 顶部间距，避免遮挡内容
      var h = el.offsetHeight || 48;
      var cur = parseFloat(window.getComputedStyle(document.body).paddingTop) || 0;
      document.body.style.paddingTop = (cur + h) + "px";
    } else {
      // 浮动：追加到 body 末尾（css 里 position:fixed 定位）
      document.body.appendChild(el);
    }
  }

  function fetchStyle(appId, user) {
    fetch("/api/sso/style?app_id=" + encodeURIComponent(appId))
      .then(function (r) { return r.json(); })
      .then(function (d) {
        if (d && d.ok) renderStyle(d.html, d.css, d.position, user);
        else renderFallback(user);
      })
      .catch(function () { renderFallback(user); });
  }

  // 兜底：接口失败时用内置极简样式
  function renderFallback(user) {
    renderStyle(
      '<div class="sso-mini">{{avatar}}<button class="sso-logout" onclick="SSO.__logout()">退出</button></div>',
      ".sso-mini{position:fixed;bottom:16px;right:16px;z-index:9999;display:flex;align-items:center;gap:6px;background:#fff;border:1px solid #e2e8f0;border-radius:999px;padding:4px;box-shadow:0 4px 14px -4px rgba(15,23,42,.14);font-family:-apple-system,'Segoe UI','PingFang SC','Microsoft YaHei',sans-serif;}" +
      ".sso-avatar{width:32px;height:32px;border-radius:50%;color:#fff;display:grid;place-items:center;font-weight:600;font-size:14px;}" +
      ".sso-logout{border:none;background:#f1f5f9;color:#64748b;border-radius:999px;padding:6px 13px;cursor:pointer;font-size:12px;font-weight:500;}",
      "fixed",
      user
    );
  }

  function logout() {
    clearUser();
    try { fetch("/api/logout", { method: "POST" }); } catch (e) {}
    location.href = "/";
  }

  function gotoLogin(cfg) {
    // 保留当前页面的 query 与 hash，登录后原样跳回
    var redirect = cfg.redirect_uri + location.search + location.hash;
    redirect = redirect.replace(/[?&]code=[^&#]*/g, "");
    var url = "/sso/authorize?app_id=" + encodeURIComponent(cfg.app_id) +
      "&redirect_uri=" + encodeURIComponent(redirect);
    location.href = url;
  }

  function notify(cfg, user) {
    if (cfg && typeof cfg.onSuccess === "function") cfg.onSuccess(user);
  }

  function init(cfg) {
    cfg = cfg || {};
    if (!cfg.app_id || !cfg.redirect_uri) {
      console.error("[SSO] 缺少 app_id 或 redirect_uri");
      return;
    }
    // 授权码回调
    var params = new URLSearchParams(location.search);
    var code = params.get("code");
    if (code) {
      // 清理 URL 中的 code 参数，保留其余 query 与 hash
      params.delete("code");
      var qs = params.toString();
      history.replaceState(null, "", location.pathname + (qs ? "?" + qs : "") + location.hash);
      fetch("/sso/token", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ app_id: cfg.app_id, app_secret: cfg.app_secret, code: code }),
      }).then(function (r) { return r.json(); }).then(function (d) {
        if (d && d.ok) { setUser(d.user); notify(cfg, d.user); fetchStyle(cfg.app_id, d.user); }
        else gotoLogin(cfg);
      }).catch(function () { gotoLogin(cfg); });
      return;
    }
    var cached = getUser();
    if (cached) { notify(cfg, cached); fetchStyle(cfg.app_id, cached); return; }
    gotoLogin(cfg);
  }

  function scrollTop() {
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function getCurrentUser() {
    return getUser();
  }

  global.SSO = { init: init, getUser: getCurrentUser, __logout: logout, __scrollTop: scrollTop };
})(window);
