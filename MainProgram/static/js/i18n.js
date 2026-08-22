/* ==========================================================================
   XiaoWu 统一登录门户 · 轻量国际化（中/英）
   用法：给需要翻译的元素加 data-i18n="中文原文"（placeholder 用 data-i18n-ph）
   切换按钮：onclick="I18N.toggle()"
   ========================================================================== */
(function (global) {
  "use strict";

  var dict = {
    // ---- 登录 / 注册 ----
    "欢迎登录": "Welcome back",
    "请输入账号信息以继续": "Please sign in to continue",
    "登录": "Login",
    "注册": "Register",
    "账号": "Account",
    "密码": "Password",
    "自动登录": "Remember me",
    "忘记密码？": "Forgot password?",
    "登 录": "Log in",
    "用户名": "Username",
    "姓名": "Name",
    "邮箱": "Email",
    "图形验证码": "Captcha",
    "邮箱验证码": "Email code",
    "获取验证码": "Send code",
    "确认密码": "Confirm password",
    "注 册": "Register",
    "创建账户": "Create account",
    "注册后即可享受统一登录服务": "Register to enjoy unified login",
    "找回密码": "Reset password",
    "通过邮箱验证码重置密码": "Reset via email verification code",
    "注册邮箱": "Registered email",
    "验证码": "Verification code",
    "新密码": "New password",
    "确认新密码": "Confirm new password",
    "重置密码": "Reset password",
    "统一身份认证 · 安全高效": "Unified identity · Secure & efficient",
    "无法收到邮件？请直接联系管理员": "Didn't receive the email? Contact the administrator directly:",
    "申请重置密码。": "to request a password reset.",
    "请输入用户名或邮箱": "Username or email",
    "请输入密码": "Enter password",
    "2-20 位字母 / 数字 / 下划线 / 中文": "2-20 letters / digits / underscore / Chinese",
    "请输入真实姓名（选填）": "Real name (optional)",
    "用于接收验证码": "For receiving the code",
    "输入右侧字符": "Enter the characters",
    "6 位数字验证码": "6-digit code",
    "6-32 位，建议字母 + 数字": "6-32 chars, letters + digits recommended",
    "再次输入密码": "Re-enter password",
    "请输入注册时使用的邮箱": "The email you registered with",
    "6-32 位新密码": "New password (6-32 chars)",
    "再次输入新密码": "Re-enter new password",
    "请直接联系管理员": "Contact the administrator",
    // ---- 控制台 ----
    "应用广场": "App gallery",
    "以下是你当前等级可访问的服务，点击即可进入。": "Services available at your current level. Click to enter.",
    "进入": "Enter",
    "等级不足": "Level insufficient",
    "暂无可用服务": "No available services",
    "暂无简介": "No description",
    // ---- 后台登录 ----
    "管理后台登录": "Admin login",
    "账号密码": "Password",
    "密钥登录": "Key login",
    "管理员账号": "Admin account",
    "管理员密码": "Admin password",
    "进入后台": "Enter admin",
    "登录密钥": "Login key",
    "粘贴密钥内容": "Paste key content",
    "选择密钥文件": "Choose key file",
    "未选择文件": "No file selected",
    "密钥登录": "Login with key",
    "管理员凭证在 .env 中配置": "Admin credentials are configured in .env",
    // ---- 后台导航 ----
    "用户管理": "Users",
    "邮件模板": "Email templates",
    "应用管理": "Apps",
    "接入样式": "SSO styles",
    "退出后台": "Logout",
    // ---- 用户管理 ----
    "用户总数": "Total users",
    "正常": "Active",
    "已禁用": "Disabled",
    "状态": "Status",
    "注册时间": "Registered",
    "操作": "Actions",
    "编辑": "Edit",
    "重置密码": "Reset password",
    "删除": "Delete",
    "禁用": "Disable",
    "启用": "Enable",
    "刷新": "Refresh",
    "最低等级": "Min level",
    // ---- 邮件模板 ----
    "邮件模板管理": "Email template management",
    "新增模板": "New template",
    "预览": "Preview",
    "邮件标题（Subject）": "Email subject",
    "HTML 内容": "HTML content",
    // ---- 应用管理 ----
    "应用管理 · SSO 单点登录": "Apps · SSO single sign-on",
    "新增应用": "New app",
    "应用名称": "App name",
    "最低访问等级": "Minimum level",
    "登录态展示模式": "Login state display mode",
    "展示样式": "Display style",
    "回调地址": "Callback URL",
    "查看密钥": "View secret",
    "重置密钥": "Reset secret",
    "接入代码": "Integration code",
    "接入方法": "Integration method",
    "创建": "Create",
    "编辑用户": "Edit user",
    "修改用户姓名与等级": "Edit name and level",
    "等级": "Level",
    "注册第三方接入应用，分配 App ID 与 Secret": "Register a third-party app and assign App ID & Secret",
    "应用简介（展示在应用广场）": "Description (shown in app gallery)",
    "回调地址（登录成功后跳回）": "Callback URL (redirect after login)",
    // ---- 通用 ----
    "取消": "Cancel",
    "确认": "Confirm",
    "确定": "OK",
    "关闭": "Close",
    "复制代码": "Copy code",
    // ---- 接入样式 ----
    "SSO 接入样式": "SSO integration styles",
    "新增样式": "New style",
    "样式名称": "Style name",
    "定位方式": "Position mode",
    "浮动（固定在页面上）": "Floating (fixed)",
    "随页面滚动（页面顶部）": "Sticky (top of page)",
    "HTML 结构": "HTML structure",
    "CSS 样式": "CSS styles",
    "保存": "Save",
    "实时预览": "Live preview",
    "预设": "Preset",
    // ---- 等级 ----
    "普通用户": "Regular user",
    "SVIP": "SVIP",
    "管理员": "Admin",
    // ---- 通用 ----
    "取消": "Cancel",
    "确认": "Confirm",
    "确定": "OK",
    "关闭": "Close",
    "复制代码": "Copy code",
  };

  var state = { lang: localStorage.getItem("lang") || "zh" };

  function t(key) {
    if (state.lang === "en" && dict[key]) return dict[key];
    return key;
  }

  function apply() {
    document.querySelectorAll("[data-i18n]").forEach(function (el) {
      var key = el.getAttribute("data-i18n");
      el.textContent = t(key);
    });
    document.querySelectorAll("[data-i18n-ph]").forEach(function (el) {
      var key = el.getAttribute("data-i18n-ph");
      el.placeholder = t(key);
    });
  }

  function setLang(lang) {
    state.lang = lang;
    localStorage.setItem("lang", lang);
    apply();
    updateSwitch();
    if (typeof window.__onLangChange === "function") window.__onLangChange(lang);
  }

  function updateSwitch() {
    document.querySelectorAll("[data-i18n-switch]").forEach(function (btn) {
      btn.textContent = state.lang === "zh" ? "EN" : "中文";
    });
  }

  function toggle() {
    setLang(state.lang === "zh" ? "en" : "zh");
  }

  function init() {
    apply();
    updateSwitch();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }

  global.I18N = { t: t, setLang: setLang, toggle: toggle, apply: apply, lang: function () { return state.lang; } };
})(window);
