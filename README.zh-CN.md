[English](README.md) | 简体中文

# 统一登录门户 · Unified Login Portal

[![FastAPI](https://img.shields.io/badge/FastAPI-后端-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?logo=sqlite&logoColor=white)
![原生 JS](https://img.shields.io/badge/前端-原生%20JS-f7df1e)
[![MIT 许可](https://img.shields.io/badge/许可-MIT-yellow.svg)](LICENSE)
[![最新版本](https://img.shields.io/github/v/release/Rainycrew/Unified-Login-Portal?display_name=tag)](https://github.com/Rainycrew/Unified-Login-Portal/releases)

一个开箱即用的**统一登录门户 + SSO 单点登录平台**。用户在一个站点注册登录后，即可免登录访问所有已接入的第三方应用；支持按等级（普通 / SVIP / 管理员）控制访问权限，并提供可在线定制的登录态展示组件，第三方网站只需**几行代码**即可接入。

采用 **FastAPI + SQLite + SMTP** 架构，前后端分离但前端零框架依赖（原生 HTML/CSS/JS），部署轻量、二次开发友好。

---

## 界面预览

![统一登录门户](docs/screenshots/portal-login.png)

![管理后台的邮件模板管理](docs/screenshots/portal-admin.png)

[▶ 观看 HowToUse 演示视频](HowToUse.mp4) · [English README](README.md)

---

## 功能特性

- **账号体系**：用户名/邮箱登录、邮箱验证码注册（用户名 + 姓名 + 邮箱 + 图形验证码 + 邮箱验证码双重校验）、忘记密码重置、自动登录（30 天免密）
- **安全**：密码 PBKDF2-SHA256 加盐哈希（绝不明文）、图形验证码、会话签名令牌、登录失败限流、令牌吊销、管理员密钥恒时比较
- **用户等级**：Lv1 普通用户 / Lv2 SVIP / Lv3 管理员，管理员可在后台修改
- **管理后台**：用户管理、邮件模板管理、应用管理、接入样式管理四大模块
- **SSO 单点登录**：OAuth2 授权码简化流程，一次性 code + App Secret 换取用户信息
- **等级权限控制**：每个应用可设「最低访问等级」，授权时校验，等级不足自动拦截
- **应用广场**：登录后按权限展示可访问的应用列表，等级不足的置灰
- **接入样式系统**：4 种预设样式 + 在线编写 HTML/CSS 实时预览，样式存数据库，应用可一键切换
- **极简接入**：`sso-client.js` 通用脚本，第三方站点几行代码接入，支持登录成功回调
- **登录回跳**：未登录访问第三方 → 跳门户登录 → 登录后自动跳回原页面（含参数与锚点）
- **国际化**：登录页与管理后台支持中英文切换

---

## 技术栈

| 层 | 技术 |
| --- | --- |
| 后端 | FastAPI · SQLAlchemy 2.0 · SQLite · pydantic-settings |
| 安全 | hashlib (PBKDF2-SHA256) · itsdangerous（会话签名） |
| 邮件 | SMTP（阿里云企业邮箱） · Jinja2 模板 |
| 前端 | 原生 HTML / CSS / JavaScript（零框架） |
| 部署 | uvicorn |

---

## 目录结构

```
UnifiedLoginPortal/
├── run.py                      # 启动入口（uvicorn，端口 5000）
├── requirements.txt            # 依赖清单
├── .env                        # 密钥配置（不提交）
├── .env.example                # 配置模板
├── backend/
│   ├── main.py                 # FastAPI 应用入口 + 页面路由（通用匹配 pages/*.html）
│   ├── config.py               # 配置（读取 .env）
│   ├── database.py             # 数据库引擎/会话/轻量迁移
│   ├── models.py               # ORM 模型
│   ├── schemas.py              # Pydantic 校验模型
│   ├── security.py             # 密码哈希 + 会话令牌
│   ├── captcha.py              # 图形验证码
│   ├── mailer.py               # SMTP 发送 + 模板渲染
│   ├── services.py             # 业务服务层
│   ├── seed.py                 # 种子数据（邮件模板 / 演示应用 / 预设样式）
│   ├── deps.py                 # 依赖注入
│   └── routers/
│       ├── auth.py             # 认证 + 应用广场接口
│       ├── admin.py            # 管理员 + 用户管理
│       ├── apps.py             # 应用管理（SSO 客户端）
│       ├── email_templates.py  # 邮件模板管理
│       ├── sso.py              # SSO 授权（authorize / token）
│       └── sso_styles.py       # 接入样式管理
├── pages/                      # 前端页面（任意 .html 均可通过 /文件名 访问）
│   ├── index.html              # 登录 / 注册 / 忘记密码
│   ├── dashboard.html          # 用户控制台（应用广场）
│   ├── admin.html              # 管理后台
│   └── sso-demo.html           # SSO 演示站
└── static/
    ├── css/style.css
    ├── js/
    │   ├── auth.js             # 登录页交互
    │   ├── dashboard.js        # 控制台交互
    │   ├── admin.js            # 后台交互
    │   ├── sso-client.js       # SSO 通用接入脚本（第三方站点用）
    │   └── i18n.js             # 中英文切换
    └── images/icon.png
```

---

## 快速开始

### 1. 安装依赖

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. 配置 `.env`

复制 `.env.example` 为 `.env`，填入真实值：

```env
SECRET_KEY=换成随机长字符串

# SMTP（阿里云免费域名邮箱）
SMTP_HOST=smtp.qiye.aliyun.com
SMTP_PORT=465
SMTP_USE_SSL=true
SMTP_USERNAME=yourname@yourdomain.com
SMTP_PASSWORD=你的SMTP授权码

# 管理员后台
ADMIN_USERNAME=admin
ADMIN_PASSWORD=admin123456
ADMIN_CONTACT_EMAIL=rainycrew@qq.com

# 管理员密钥登录（可选，留空则禁用该方式）
ADMIN_SECRET_KEY=
```

> 阿里云免费域名邮箱使用 `smtp.qiye.aliyun.com`。若使用 587 端口，请将 `SMTP_USE_SSL` 设为 `false`、`SMTP_USE_TLS` 设为 `true`。
> 未配置 SMTP 时进入「开发模式」，验证码会打印在控制台并回传给前端，便于本地测试。

### 3. 启动

```bash
python run.py
# 或
uvicorn backend.main:app --reload --port 5000
```

访问：

| 页面 | 地址 |
| --- | --- |
| 登录门户 | http://127.0.0.1:5000 |
| 管理后台 | http://127.0.0.1:5000/admin |
| SSO 演示 | http://127.0.0.1:5000/sso-demo |
| API 文档 | http://127.0.0.1:5000/docs |

---

## SSO 单点登录（第三方网站接入）

门户作为身份提供方（OAuth2 授权码简化流程），第三方网站不自行存密码，只信任门户登录态。

### 方式一：前端极简接入（几行代码）

在第三方页面引入通用脚本并初始化，**登录态展示样式由门户后台统一配置**：

```html
<script src="http://门户地址/static/js/sso-client.js"></script>
<script>
SSO.init({
  app_id: "你的AppID",
  app_secret: "你的AppSecret",   // 仅演示；生产请用方式二放服务端
  redirect_uri: "本页地址",
  onSuccess: function(user) {     // 登录成功回调，拿到用户信息
    console.log(user.name);       // 姓名
    console.log(user.level);      // 等级：1普通 / 2SVIP / 3管理员
    console.log(user.username);   // 用户名
    console.log(user.email);      // 邮箱
  }
});
</script>
```

脚本会自动完成：未登录跳门户 → 登录后回跳 → 换取用户信息 → 按后台配置的样式渲染登录态 UI。登录后也可随时用 `SSO.getUser()` 读取当前用户。

### 方式二：服务端安全接入（生产推荐）

`App Secret` 必须保存在你自己的后端，前端只负责跳转与回传 `code`：

```
① 用户访问你的受保护页且未登录
   → 302 跳转：GET /sso/authorize?app_id=<AppID>&redirect_uri=<回调地址>

② 用户在门户登录
   → 门户 302 跳回：你的回调地址?code=xxxxxxxx

③ 你的后端拿 code 调门户接口换用户信息：
   POST /sso/token
   { "app_id": "<AppID>", "app_secret": "<AppSecret>", "code": "<code>" }

④ 返回 { ok, user: { id, username, name, email, level, is_admin, ... } }
   → 存进你自己的 session，再渲染给前端
```

### 接入步骤总结

1. **注册应用**：管理后台「应用管理」→「新增应用」，填名称、简介、回调地址、最低等级，获得 `App ID` 与 `App Secret`。
2. **拿接入代码**：应用列表点「接入代码」，一键复制该应用的接入片段。
3. **选择展示样式**：应用列表「展示样式」下拉框一键切换（预设 + 自定义）。
4. **跳转授权 / 换 token**：按上述两种方式之一接入。

### 等级权限

- 每个应用可设置「最低访问等级」（Lv1 普通用户 / Lv2 SVIP / Lv3 管理员）。
- 授权时校验等级，等级不足则拒绝并提示所需等级。
- 登录后的「应用广场」只展示当前等级可访问的应用，等级不足的置灰。

> 说明：授权码一次性、5 分钟有效；`App Secret` 必须保存在第三方服务端，切勿暴露在前端。

---

## 接入样式系统

管理后台「接入样式」模块，用于统一管理第三方站点登录后的**登录态展示组件**：

- **预设样式**：胶囊（浮动）· 顶条（吸顶）· 极简（仅退出）· 不显示（静默登录），预设存在代码种子中
- **自定义样式**：在线编写 HTML 结构 + CSS 样式，存数据库，可增删改
- **实时预览**：边写边看，iframe 实时渲染
- **定位方式**：浮动（fixed）或随页面滚动（吸顶顶栏，带「回到顶部」按钮）
- **模板变量**：`{{avatar}}`（等级色头像）、`{{name}}`、`{{level}}`、`{{username}}`、`{{email}}`

---

## 邮件模板变量

在管理后台编辑邮件模板时，可使用以下变量：

| 变量 | 说明 |
| --- | --- |
| `{{ code }}` | 验证码 |
| `{{ username }}` | 用户名 |
| `{{ expires_minutes }}` | 验证码有效分钟数 |
| `{{ brand }}` | 品牌名 |
| `{{ admin_contact }}` | 管理员联系邮箱 |
| `{{ year }}` | 当前年份 |

---

## 安全说明

- 密码使用 PBKDF2-SHA256（20 万次迭代 + 随机盐）哈希存储，绝不明文。
- 会话使用签名 Cookie（itsdangerous），自动登录令牌存库可吊销。
- 图形验证码与邮箱验证码均一次性使用，且有明确时效。
- SSO 授权码一次性、短时效，App Secret 服务端校验。
- 管理员密钥登录使用恒时比较（hmac.compare_digest），防时序攻击。

---

## License

本项目基于 [MIT License](LICENSE) 开源。
