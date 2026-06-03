# wechat-oasub

[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![uv](https://img.shields.io/badge/uv-package%20manager-6f42c1)](https://docs.astral.sh/uv/)

通过 mitmproxy 代理捕获微信读书的 `skey`，自动拉取已关注公众号的最新文章，并推送到飞书群机器人。

## 功能

- 🔑 自动捕获微信读书的认证 `skey`（无需手动抓包）
- 📡 自动设置/恢复 macOS 系统代理
- 📰 拉取指定公众号昨天发布的最新文章
- 🚀 将文章列表格式化为飞书卡片并推送到群机器人

## 环境要求

- **操作系统**：macOS（系统代理设置依赖 `networksetup`）
- **Python**：>= 3.11
- **包管理器**：[uv](https://docs.astral.sh/uv/)
- **App**：微信读书 macOS 客户端

## 安装

```bash
# 克隆仓库
git clone https://github.com/syfun/weread-mp-pull.git
cd weread-mp-pull

# 安装依赖
uv sync
```

## 配置

复制示例配置并填入你的信息：

```bash
cp config.example.json config.json
```

编辑 `config.json`：

```json
{
  "vid": "your_vid_here",
  "network_service": "Wi-Fi",
  "proxy_host": "127.0.0.1",
  "proxy_port": 8080,
  "webhooks": [
    "https://open.feishu.cn/open-apis/bot/v2/hook/xxxxxxxxxx"
  ],
  "mp_list": [
    {
      "name": "公众号名称",
      "book_id": "MP_WXS_xxxxxxxxxxx"
    }
  ]
}
```

| 字段 | 说明 |
|------|------|
| `vid` | 微信读书用户标识。通过 `./get_vid.sh` 自动捕获，仅需执行一次 |
| `daily_title` | 推送日报的标题，默认 `资讯日报` |
| `skill_api_key` | 微信读书 Skill API Key，用于同步书架数据, 从[微信读书 AI Skills](https://weread.qq.com/r/weread-skills) |
| `network_service` | macOS 网络服务名称，通过 `networksetup -listallnetworkservices` 查看 |
| `proxy_host` | mitmdump 代理监听地址，默认 `127.0.0.1` |
| `proxy_port` | mitmdump 代理监听端口，默认 `8080`（需与 `run.sh` 中一致） |
| `webhooks` | 飞书群机器人 Webhook 地址，支持配置多个 |
| `mp_list` | 要拉取的公众号列表，`name` 为显示名称，`book_id` 为公众号 ID, 可以按照后文的方式同步 |

> **前提条件**：`mp_list` 中的公众号必须已加入微信读书书架（在微信读书中搜索并点击「加入书架」），否则无法拉取文章。

## 首次配置（仅一次）

`vid` 是用户的固定标识，只需捕获一次：

```bash
./get_vid.sh
```

脚本会自动打开微信读书、捕获 `vid` 并写入 `config.json`，完成后退出。

### 同步公众号列表

编辑 `config.json`，填入 `skill_api_key`（从微信读书开放平台获取），然后运行：

```bash
uv run list_books.py
```

脚本会自动从书架中提取已加入的公众号，更新 `config.json` 中的 `mp_list`。

## 日常使用

每次拉取文章时运行：

```bash
./run.sh
```

脚本会自动完成以下步骤：

| 步骤 | 操作 | 说明 |
|------|------|------|
| 1 | 开启系统代理 | 将 HTTP/HTTPS 代理指向 `127.0.0.1:8080` |
| 2 | 启动 mitmdump + 打开微信读书 | 自动捕获 skey，捕获成功后自动关闭 |
| 3 | 关闭系统代理 | 恢复网络设置 |
| 4 | 运行 main.py | 拉取文章并推送到飞书 |

> 运行期间可在微信读书中正常浏览，当 skey 被捕获后脚本自动继续执行。按 `Ctrl+C` 可随时中断，脚本会自动恢复代理设置并关闭微信读书。

## 工作原理

```mermaid
flowchart LR
    A[开启系统代理] --> B[启动 mitmdump<br/>监听 8080 端口]
    B --> C[打开微信读书]
    C --> D{捕获 skey}
    D -->|成功| E[关闭微信读书]
    E --> F[关闭系统代理]
    F --> G[请求公众号文章]
    G --> H[推送到飞书]
```

`weread_skey.py` 作为 mitmdump 插件，拦截所有发往 `i.weread.qq.com` 的请求，从请求头或登录响应中提取 `skey` 并写入本地文件，随后自动关闭 mitmdump。

## 项目结构

```
wechat-oasub/
├── run.sh                # 日常运行：捕获 skey + 拉取文章
├── get_vid.sh            # 首次配置：捕获 vid（仅需运行一次）
├── list_books.py         # 同步书架公众号列表到 config.json
├── main.py               # 主程序：拉取文章、推送飞书
├── sys_proxy.py          # macOS 系统代理开关
├── weread_skey.py        # mitmdump 插件：捕获 skey
├── weread_vid.py         # mitmdump 插件：捕获 vid
├── config.example.json   # 配置文件模板
├── config.json           # 本地配置（所有配置项，需自行创建）
├── pyproject.toml        # 项目依赖配置
├── uv.lock               # 依赖锁定文件
└── .python-version       # Python 版本声明
```

## 免责说明

本项目仅供个人学习和技术研究使用，请遵守以下约定：

- **非商业用途** — 本项目不得用于任何商业目的，因商业使用产生的任何法律纠纷与作者无关。
- **遵守平台规范** — 使用前请确保你的行为符合微信读书及相关平台的服务条款与用户协议。
- **数据安全** — 捕获的 `skey` 通过环境变量传递，不会写入任何文件，使用完毕即销毁。`vid` 和 `skill_api_key` 仅保存在本地 `config.json` 中。
- **风险自担** — 使用者需对自身行为负责，作者不承担因使用本项目造成的任何损失（包括但不限于账号被限制、数据泄露等）。

## License

MIT
