# 安全策略 · Security Policy

统一登录门户涉及账号、登录态、邮箱验证码、权限分级与 SSO 应用凭据，安全问题请**私下报告**。  
Unified Login Portal handles accounts, sessions, email codes, tiered access and SSO app secrets. Please report security problems **privately**.

## 支持版本 · Supported versions

只对默认分支 `main` 的最新版本提供安全修复；旧版本、旧数据库副本和被他人修改的部署不保证获得修复。

Security fixes target the latest version on the default `main` branch. Older snapshots, copied databases and modified deployments are not guaranteed to receive fixes.

| 版本 / Version | 支持 / Supported |
| --- | --- |
| `main` / latest `1.0.x` release | :white_check_mark: |
| older / unmaintained snapshots | :x: |

## 报告漏洞 · Reporting a vulnerability

**请不要在公开 Issue、Discussion、PR、截图或演示视频中披露未修复漏洞的细节。**  
**Do not disclose unfixed vulnerability details in public issues, discussions, pull requests, screenshots or demo videos.**

请使用 GitHub 私下漏洞报告：打开本仓库的 **Security** 标签页 → **Report a vulnerability**。  
Preferred channel: GitHub private vulnerability reporting — open this repository's **Security** tab → **Report a vulnerability**.

如果该入口不可用，请通过维护者 GitHub 主页 <https://github.com/Rainycrew> 所列方式私下联系。  
If that entry point is unavailable, contact the maintainer privately through the options listed at <https://github.com/Rainycrew>.

### 报告中可以包含什么 · What to include

- 受影响的代码、路由、版本或提交哈希。 / Affected code, route, version or commit SHA.
- 漏洞类型、影响与触发前提（例如：普通用户能否提升为管理员）。 / Vulnerability class, impact and preconditions (e.g. can a regular user become admin?).
- 最小复现步骤或 PoC（可选，不需要完整武器化利用）。 / Minimal reproduction or PoC (optional).
- 你实际观察到的结果。 / What you actually observed.

请使用**你自己创建的测试账号与临时数据库**。不要发送真实管理员口令、真实用户数据、真实邮箱收件箱截图、SMTP 授权码、`.env`、生产 `portal.db` 或任何第三方凭据。  
Use **your own test accounts and a throwaway database**. Never send real admin passwords, real user data, mailbox screenshots, SMTP credentials, `.env` contents, a production `portal.db` or third-party credentials.

## 适用范围 · In scope

欢迎报告以下方向的问题（不限于）：

- 账号认证绕过、会话伪造/固定/吊销失效、记住我从令牌问题；
- 密码重置、邮箱验证码、图形验证码或登录限流绕过；
- 等级权限提升、管理员接口越权、SSO 授权码 / App Secret / redirect_uri 校验问题；
- 存储型/反射型 XSS、CSRF、SQL 注入、路径读取与敏感信息泄露；
- 管理员密钥登录、邮件模板或接入样式在线编辑导致的安全问题。

以下通常不在本项目范围内：GitHub 自身基础设施问题、已经取得管理员或主机权限后的本地配置问题、使用示例默认账号/弱口令并暴露公网的部署问题、没有实际影响的纯信息提示。请先私下询问。

## 部署方安全责任 · Deployment responsibilities

维护者无法控制第三方部署。公开部署前请至少：设置强随机 `SECRET_KEY` 与 `ADMIN_PASSWORD`，修改默认凭据；保持 SMTP 授权码、`.env`、`portal.db` 私密；只通过 HTTPS 提供服务并限制管理后台的访问范围；及时更新依赖并备份数据。不要把开发模式或测试数据库直接暴露在公网。

## 处理方式 · What to expect

这是志愿者维护的个人项目，我们会尽力确认、修复并协调披露，但不承诺固定 SLA。修复发布前请保持细节私密。若希望致谢，请在报告中说明。

This is a volunteer-maintained personal project. We will investigate as time allows and coordinate disclosure after a fix; no fixed SLA is promised. Credit is available on request.
