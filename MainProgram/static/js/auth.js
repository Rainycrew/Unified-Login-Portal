/* ==========================================================================
   XiaoWu 统一登录门户 · 认证页交互（登录 / 注册 / 忘记密码）
   ========================================================================== */
(function () {
  "use strict";

  const $ = (s) => document.querySelector(s);

  // -------------------------------------------------------------------------
  // Toast
  // -------------------------------------------------------------------------
  function toast(msg, type = "info") {
    const wrap = $("#toast-wrap");
    const icons = {
      info: '<svg class="t-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="M12 8h.01M12 11v5"/></svg>',
      success: '<svg class="t-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12.5l5 5L20 7"/></svg>',
      error: '<svg class="t-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M15 9l-6 6M9 9l6 6"/></svg>',
      warn: '<svg class="t-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 3l10 18H2L12 3z"/><path d="M12 10v4M12 17h.01"/></svg>',
    };
    const el = document.createElement("div");
    el.className = "toast " + type;
    el.innerHTML = icons[type] + "<span>" + msg + "</span>";
    wrap.appendChild(el);
    setTimeout(() => { el.classList.add("hide"); setTimeout(() => el.remove(), 300); }, 3500);
  }

  async function api(url, data) {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
      credentials: "same-origin",
    });
    let json = {};
    try { json = await res.json(); } catch (e) { /* ignore */ }
    return { status: res.status, ...json };
  }

  // 登录成功后跳转目标：优先 next 参数（SSO 回跳），否则控制台
  function getNext() {
    const params = new URLSearchParams(location.search);
    return params.get("next") || "/dashboard";
  }

  // -------------------------------------------------------------------------
  // 公开信息（联系邮箱）
  // -------------------------------------------------------------------------
  fetch("/api/public-info").then(r => r.json()).then(d => {
    if (d.contact_email) $("#contact-email").textContent = d.contact_email;
  }).catch(() => {});

  // SSO 授权错误提示（如应用不存在/被禁用/回调不匹配）
  const ssoErr = new URLSearchParams(location.search).get("sso_error");
  if (ssoErr) toast(decodeURIComponent(ssoErr), "error");

  // -------------------------------------------------------------------------
  // 选项卡切换
  // -------------------------------------------------------------------------
  const titles = { login: ["欢迎登录", "请输入账号信息以继续"], register: ["创建账户", "注册后即可享受统一登录服务"] };
  const tabs = document.querySelectorAll(".tab");
  let currentPanel = "login";
  function switchPanel(name) {
    currentPanel = name;
    tabs.forEach(t => t.classList.toggle("active", t.dataset.panel === name));
    document.querySelectorAll(".panel").forEach(p => p.classList.toggle("active", p.dataset.panel === name));
    $("#form-title").textContent = I18N.t(titles[name][0]);
    $("#form-desc").textContent = I18N.t(titles[name][1]);
  }
  tabs.forEach(t => t.addEventListener("click", () => switchPanel(t.dataset.panel)));
  // 语言切换时刷新标题
  window.__onLangChange = () => switchPanel(currentPanel);

  // 忘记密码弹窗
  const forgotModal = $("#forgot-modal");
  function openForgot() {
    forgotModal.classList.add("show");
    // 若已登录账号填入邮箱，可预填
    const emailInput = $("#fg-email");
    if (!emailInput.value) {
      const loginAccount = $("#login-account").value.trim();
      if (RE_EMAIL.test(loginAccount)) emailInput.value = loginAccount;
    }
  }
  function closeForgot() { forgotModal.classList.remove("show"); }
  $("#forgot-link").addEventListener("click", openForgot);
  $("#forgot-close").addEventListener("click", closeForgot);
  forgotModal.addEventListener("click", (e) => { if (e.target === forgotModal) closeForgot(); });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeForgot(); });

  // -------------------------------------------------------------------------
  // 密码显隐
  // -------------------------------------------------------------------------
  document.querySelectorAll(".toggle-eye").forEach(btn => {
    btn.addEventListener("click", () => {
      const input = $("#" + btn.dataset.target);
      const show = input.type === "password";
      input.type = show ? "text" : "password";
      btn.classList.toggle("show", show);
    });
  });

  // -------------------------------------------------------------------------
  // 字段提示
  // -------------------------------------------------------------------------
  function setError(input, msg) {
    const hint = input.closest(".field").querySelector(".field-hint");
    const box = input.closest(".input-box");
    if (msg) { box.classList.add("error"); hint.textContent = msg; hint.classList.add("show"); }
    else { box.classList.remove("error"); hint.classList.remove("show"); }
  }

  const RE_EMAIL = /^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$/;
  const RE_USER = /^[A-Za-z0-9_\u4e00-\u9fa5]{2,20}$/;

  // -------------------------------------------------------------------------
  // 图形验证码
  // -------------------------------------------------------------------------
  let captchaId = null;
  async function loadCaptcha() {
    try {
      const r = await fetch("/api/captcha");
      const d = await r.json();
      captchaId = d.captcha_id;
      $("#captcha-img").src = d.image;
    } catch (e) { toast("验证码加载失败", "error"); }
  }
  $("#captcha-box").addEventListener("click", loadCaptcha);
  loadCaptcha();

  // -------------------------------------------------------------------------
  // 发送验证码（注册 / 忘记密码）
  // -------------------------------------------------------------------------
  function makeSendCode(btnId, emailId, purpose) {
    const btn = $("#" + btnId);
    let timer = null;
    btn.addEventListener("click", async () => {
      const email = $("#" + emailId).value.trim();
      if (!RE_EMAIL.test(email)) { setError($("#" + emailId), "邮箱格式不正确"); return; }
      setError($("#" + emailId), "");
      btn.disabled = true; btn.textContent = "发送中...";
      const r = await api("/api/send-code", { email, purpose });
      if (r.ok) {
        toast(r.message, "success");
        if (r.dev_code) toast("开发模式验证码：" + r.dev_code, "warn");
        let s = 60;
        btn.textContent = s + "s 后重发";
        timer = setInterval(() => {
          s--;
          if (s <= 0) { clearInterval(timer); btn.disabled = false; btn.textContent = "获取验证码"; }
          else btn.textContent = s + "s 后重发";
        }, 1000);
      } else {
        btn.disabled = false; btn.textContent = "获取验证码";
        toast(r.detail || r.message || "发送失败", "error");
      }
    });
  }
  makeSendCode("send-code-btn", "reg-email", "register");
  makeSendCode("fg-send-btn", "fg-email", "reset");

  // -------------------------------------------------------------------------
  // 密码强度
  // -------------------------------------------------------------------------
  $("#reg-password").addEventListener("input", function () {
    const pw = this.value;
    const el = $("#strength");
    if (!pw) { el.classList.remove("show"); return; }
    el.classList.add("show");
    let score = 0;
    if (pw.length >= 6) score++;
    if (pw.length >= 10) score++;
    if (/[a-zA-Z]/.test(pw) && /\d/.test(pw)) score++;
    if (/[^a-zA-Z0-9]/.test(pw)) score++;
    score = Math.min(score, 4);
    const levels = [{ w: 0, c: "#dc2626", t: "密码强度" }, { w: 25, c: "#dc2626", t: "弱" }, { w: 50, c: "#d97706", t: "中" }, { w: 75, c: "#2563eb", t: "强" }, { w: 100, c: "#16a34a", t: "很强" }];
    const lv = levels[score];
    el.querySelector(".strength-bar span").style.width = lv.w + "%";
    el.querySelector(".strength-bar span").style.background = lv.c;
    el.querySelector(".strength-text").textContent = score ? "密码强度：" + lv.t : "密码强度";
  });

  // -------------------------------------------------------------------------
  // 提交
  // -------------------------------------------------------------------------
  function setLoading(btn, loading) { btn.classList.toggle("loading", loading); btn.disabled = loading; }

  // 登录
  $("#login-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const account = $("#login-account").value.trim();
    const password = $("#login-password").value;
    if (!account) { setError($("#login-account"), "请输入账号"); return; }
    if (!password) { setError($("#login-password"), "请输入密码"); return; }
    const btn = $("#login-btn");
    setLoading(btn, true);
    const r = await api("/api/login", { account, password, remember: $("#login-remember").checked });
    setLoading(btn, false);
    if (r.ok) { toast(r.message, "success"); setTimeout(() => location.href = getNext(), 600); }
    else toast(r.detail || "登录失败", "error");
  });

  // 注册
  $("#register-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const username = $("#reg-username").value.trim();
    const name = $("#reg-name").value.trim();
    const email = $("#reg-email").value.trim().toLowerCase();
    const captcha = $("#reg-captcha").value.trim();
    const code = $("#reg-code").value.trim();
    const password = $("#reg-password").value;
    const password2 = $("#reg-password2").value;

    let hasErr = false;
    const mark = (id, cond, msg) => { if (!cond) { setError($("#" + id), msg); hasErr = true; } };
    mark("reg-username", RE_USER.test(username), "用户名需为 2-20 位字母 / 数字 / 下划线 / 中文");
    mark("reg-email", RE_EMAIL.test(email), "邮箱格式不正确");
    mark("reg-captcha", captcha.length > 0, "请输入图形验证码");
    mark("reg-code", /^\d{6}$/.test(code), "请输入 6 位数字验证码");
    mark("reg-password", password.length >= 6 && password.length <= 32, "密码长度需为 6-32 位");
    mark("reg-password2", password2 === password, "两次输入的密码不一致");
    if (hasErr) return;

    const btn = $("#register-btn");
    setLoading(btn, true);
    const r = await api("/api/register", { username, name, email, password, code, captcha_id: captchaId, captcha_code: captcha });
    setLoading(btn, false);
    if (r.ok) {
      toast(r.message, "success");
      setTimeout(() => location.href = getNext(), 600);
    } else {
      toast(r.detail || "注册失败", "error");
      loadCaptcha(); // 刷新验证码
      $("#reg-captcha").value = "";
    }
  });

  // 忘记密码
  $("#forgot-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const email = $("#fg-email").value.trim().toLowerCase();
    const code = $("#fg-code").value.trim();
    const password = $("#fg-password").value;
    const password2 = $("#fg-password2").value;

    let hasErr = false;
    const mark = (id, cond, msg) => { if (!cond) { setError($("#" + id), msg); hasErr = true; } };
    mark("fg-email", RE_EMAIL.test(email), "邮箱格式不正确");
    mark("fg-code", /^\d{6}$/.test(code), "请输入 6 位数字验证码");
    mark("fg-password", password.length >= 6 && password.length <= 32, "密码长度需为 6-32 位");
    mark("fg-password2", password2 === password, "两次输入的密码不一致");
    if (hasErr) return;

    const btn = $("#forgot-btn");
    setLoading(btn, true);
    const r = await api("/api/reset-password", { email, code, new_password: password });
    setLoading(btn, false);
    if (r.ok) {
      toast(r.message, "success");
      closeForgot();
      $("#fg-password").value = $("#fg-password2").value = $("#fg-code").value = "";
    } else toast(r.detail || "重置失败", "error");
  });
})();
