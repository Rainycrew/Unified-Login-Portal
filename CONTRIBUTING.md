# 参与贡献 · Contributing to Unified Login Portal

感谢你愿意改进统一登录门户！欢迎报告问题、完善文档、改进界面或提交代码。  
Thanks for helping improve Unified Login Portal — reports, documentation, UI and code contributions are welcome.

参与前请阅读 [行为准则](CODE_OF_CONDUCT.md)。  
Please read the [Code of Conduct](CODE_OF_CONDUCT.md) first. By participating, you agree to follow it.

---

## 中文

### 报告问题

- 先搜索 [已有 Issues](https://github.com/Rainycrew/Unified-Login-Portal/issues)。
- 使用仓库的 **Bug report** / **Feature request** 模板，说明复现步骤、预期与实际结果、Python 版本和运行方式。
- **认证、会话、权限或密钥相关漏洞不要发公开 Issue**，请按 [SECURITY.md](SECURITY.md) 私下报告。
- 提交日志、截图或数据库前，请移除真实邮箱、验证码、Cookie、会话令牌、SMTP 授权码、管理员口令、真实用户记录和 `.env` 内容。

### 本地开发

当前应用代码和运行入口位于 `MainProgram/` 目录。运行前准备独立的虚拟环境，并安装项目使用的依赖：FastAPI、uvicorn、SQLAlchemy、pydantic-settings、python-multipart、email-validator、itsdangerous、Jinja2、Pillow。

在 `MainProgram/` 下创建本地 `.env`（不要提交），至少设置自己的 `SECRET_KEY`、`ADMIN_USERNAME`、`ADMIN_PASSWORD`；没有配置 SMTP 时，项目按 README 所述的开发模式在控制台输出验证码。启动方式：

```bash
cd MainProgram
python run.py
# 或者：uvicorn backend.main:app --host 127.0.0.1 --port 5000
```

访问 `http://127.0.0.1:5000/`；管理后台 `/admin`，SSO 演示 `/sso-demo`，API 文档 `/docs`。

> 不要为了调试而把真实生产数据库或真实邮箱凭据复制进仓库；本地测试请用临时数据库和测试账号。

### 代码与数据约定

- 后端使用 FastAPI + SQLAlchemy + SQLite；前端为原生 HTML/CSS/JS，无框架、无构建步骤。
- 保持 `backend/routers/` 按领域拆分（认证、管理、应用、邮件模板、SSO、接入样式），业务逻辑放在 `services.py` 等既有层中。
- 密码只以 PBKDF2-SHA256 加盐哈希保存；不要记录或返回明文口令、验证码、会话令牌、OAuth 授权码或 App Secret。
- 涉及权限分级的接口，服务端必须再次检查（不能只依赖前端隐藏按钮）。
- 保持输入校验（Pydantic）、统一错误响应和现有数据库兼容；数据库结构变更要有迁移/兼容处理。
- 不要提交 `.env`、`*.db` 中的真实生产数据、日志、SMTP 凭据或私钥。

### 测试与验证

仓库目前没有完整的自动化测试套件。提交前请至少手动验证受影响流程，并在 PR 中写清验证方式：

- 注册/登录/退出、忘记密码、验证码过期与重发；
- 普通用户 / SVIP / Admin 的权限边界与管理后台操作；
- SSO 授权、一次性 code + App Secret 交换、重定向与错误分支；
- 邮件模板预览、接入样式编辑与预览；
- 未登录访问受保护页面、无效/被吊销令牌、限流行为。

如新增了自动化测试，请说明运行命令和结果；尚未运行的检查请诚实标注。

### Pull Request

1. Fork 仓库并创建主题分支，例如 `fix/session-expiry`、`docs/security`。
2. 一次 PR 聚焦一个问题，避免混入无关格式化或重命名。
3. 说明改了什么、为什么需要、如何验证，并关联相关 Issue。
4. 确认没有提交任何密钥、真实用户数据或调试残留。

维护者是个人志愿者，回复时间可能不一定及时，感谢理解。

---

## English

### Reporting issues

- Search [existing Issues](https://github.com/Rainycrew/Unified-Login-Portal/issues) first.
- Use the **Bug report** or **Feature request** template with reproduction steps, expected vs. actual behavior, Python version and how you run the app.
- **Do not report authentication, session, authorization or secret-related vulnerabilities in a public issue** — follow [SECURITY.md](SECURITY.md).
- Remove real emails, verification codes, cookies, session tokens, SMTP credentials, admin passwords, real user records and `.env` values from logs and screenshots before posting.

### Local development

The application code and entry point currently live under `MainProgram/`. Create an isolated virtual environment and install the packages it uses: FastAPI, uvicorn, SQLAlchemy, pydantic-settings, python-multipart, email-validator, itsdangerous, Jinja2 and Pillow.

Create a local `.env` under `MainProgram/` (never commit it) with at least your own `SECRET_KEY`, `ADMIN_USERNAME` and `ADMIN_PASSWORD`. With SMTP unconfigured, the app runs in the development mode described in the README and prints verification codes to the console. Start it with:

```bash
cd MainProgram
python run.py
# or: uvicorn backend.main:app --host 127.0.0.1 --port 5000
```

Open `http://127.0.0.1:5000/`; admin `/admin`, SSO demo `/sso-demo`, API docs `/docs`.

> Do not copy a real production database or real mailbox credentials into the repository for debugging. Use a temporary database and test accounts.

### Code and data conventions

- Backend: FastAPI + SQLAlchemy + SQLite. Frontend: vanilla HTML/CSS/JS with no framework or build step.
- Keep `backend/routers/` split by domain (auth, admin, apps, email templates, SSO, integration styles), with business logic in the existing service layer.
- Passwords are stored only as salted PBKDF2-SHA256 hashes. Never log or return plaintext passwords, verification codes, session tokens, OAuth authorization codes or App Secrets.
- Tier checks must be enforced server-side; hiding a button in the UI is not access control.
- Preserve Pydantic validation, the existing error contract and database compatibility. Schema changes need migration/compatibility handling.
- Never commit real `.env` files, production data in `*.db`, logs, SMTP credentials or private keys.

### Testing and verification

There is currently no complete automated test suite. Before submitting, manually verify the affected flows and describe what you checked in the PR:

- registration / login / logout, forgot-password, code expiry and resend;
- boundaries between User / SVIP / Admin and admin-only operations;
- SSO authorize, one-time code + App Secret exchange, redirects and error paths;
- email-template preview, integration-style editing and preview;
- protected pages without login, invalid/revoked tokens, rate limiting.

If you add automated tests, include the command and results. State honestly which checks you did not run.

### Pull requests

1. Fork and create a focused branch, e.g. `fix/session-expiry` or `docs/security`.
2. One PR should solve one problem; avoid unrelated formatting or renaming.
3. Explain what changed, why, how you verified it, and link related issues.
4. Make sure no secrets, real user data or debug leftovers are included.

This is a volunteer-maintained personal project; response times may vary.
