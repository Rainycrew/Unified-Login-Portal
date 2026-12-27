# 无障碍说明 · Accessibility

## 我们的立场 · Our approach

统一登录门户是很多人进入多个应用的入口，我们希望它在条件允许时尽量易用，包括对键盘、屏幕阅读器、放大、语音输入和其他辅助技术使用者。  
Unified Login Portal is a gateway to many apps. We want it to be as usable as possible with keyboards, screen readers, magnification, voice input and other assistive technology.

本项目**没有做正式的无障碍审计或认证**，以 WCAG 2.2 AA 为努力方向，但不宣称已经全面合规。  
This project has **not completed a formal accessibility audit or certification**. WCAG 2.2 AA is an aspiration, not a conformance claim.

## 当前已有的基础 · Current efforts

- 登录、注册、忘记密码、用户控制台和管理后台使用原生 HTML 表单、按钮和链接，尽量保留可见标签与语义结构。
- 登录页和管理界面提供中文 / English 切换；支持浏览器缩放。
- 管理后台的许多图标文字来自成对文字标签，颜色并非唯一信息（但未逐项验证）。
- 项目文档有双语版本。

## 已知限制 · Known limitations

- **图形验证码是必需步骤，目前没有音频验证码或其它等价的替代方式**。这会对完全无法看清图片的注册/找回密码用户造成障碍。我们把它列为高优先级改进方向；如临时需要帮助，可通过维护者 GitHub 主页联系。
- 尚未完成键盘全流程、读屏（NVDA / VoiceOver / TalkBack）、200% 缩放、高对比度和对比度的系统测试。
- 动态弹窗、验证码刷新、表单错误提示与倒计时可能未完整通知屏幕阅读器，焦点管理与跳转到错误字段仍有改进空间。
- 倒计时/动画没有完整的 reduced-motion 适配；颜色方案尚未按高对比度模式逐项验证。
- 邮件模板和第三方接入样式可以由管理员自定义，其无障碍质量取决于被配置的内容，项目无法统一保证。
- 这不是完整列表；欢迎报告新的障碍。

## 报告无障碍问题 · Reporting a barrier

请打开一个 [GitHub Issue](https://github.com/Rainycrew/Unified-Login-Portal/issues)，标题以 `[Accessibility]` 开头，尽量说明：

- 你想完成的步骤（例如：注册账号、重置密码、切换等级、接入 SSO）。
- 出现的页面或流程、实际障碍（键盘焦点、读屏播报、验证码、缩放等）。
- 浏览器、操作系统与使用的辅助技术（可选）。
- **不需要提供残障或医疗信息**，截图或录音也不是必需的。

此为个人志愿者项目，不能保证固定处理时限。欢迎带有清晰复现步骤的无障碍 PR，请参考 [CONTRIBUTING.md](CONTRIBUTING.md)；涉及安全漏洞请不要公开提交，参考 [SECURITY.md](SECURITY.md)。

---

## English

The portal aims to be usable with assistive technology, but has no formal WCAG audit or conformance claim. Current foundation: native HTML forms/buttons/links, visible labels where possible, Chinese/English UI switching, browser zoom and bilingual docs.

**Known limitations** include a required image CAPTCHA with no audio or equivalent alternative yet; incomplete keyboard and screen-reader testing; modal/focus/error-announcement work; partial reduced-motion and high-contrast coverage; and accessibility of admin-edited integration styles or email templates is not guaranteed. This list is not exhaustive.

To report a barrier, open an issue titled `[Accessibility]` describing the task, where it happened and your browser/OS/assistive technology if relevant. You never need to disclose disability or medical information. Accessibility PRs are welcome; report security issues privately per [SECURITY.md](SECURITY.md).
