# AirScope — 全球城市空气质量监控平台

基于外部开放环境数据与合规采集流程的课程项目：Flask 后端 + SQLite 数据库 + 定时聚合任务，前端为单页 `air.html`（Tailwind + Chart.js）。

## 功能概览

- 实时监控约 20 座城市的 AQI 与 PM2.5、PM10、O₃、NO₂、SO₂、CO。
- 近 7 天 / 30 天 AQI 趋势（由小时级数据按本地日历日聚合）。
- 城市排行、对比图、健康建议与仪表盘。
- **数据来源（实时指标）**：[Open-Meteo Air Quality API](https://open-meteo.com/en/docs/air-quality-api)（按城市经纬度请求 JSON，无需 API Key）。
- **HTML 解析示例**：启动时尝试用 BeautifulSoup 抓取维基百科「Air quality index」条目中 EPA 分级表，写入 `reference_scrapes` 表，供 `/api/reference/aqi-bands` 查阅（作业中可写进「技术方案 / 爬虫」章节）。
- **合规记录**：启动时抓取 `aqicn.org` 与 `open-meteo.com` 的 `robots.txt` 片段写入 `compliance_log` 表，便于在课程报告中说明已检查 robots 与采集策略。

## 快速开始

```bash
cd "/path/to/Air quality monitoring"
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python -m backend.app
```

浏览器打开 `http://127.0.0.1:5000/`。首次启动会在后台线程拉取全部城市数据（默认约每座城市间隔 2 秒），**约 1 分钟内**界面可能先显示 0，待首轮写入完成后再刷新即可看到实时值。

### 环境变量（`.env`）

| 变量 | 说明 |
|------|------|
| `DATABASE_URL` | 默认 `sqlite:///instance/airscope.sqlite3` |
| `REQUEST_DELAY_SEC` | 城市间请求间隔，默认 `2` |
| `INGEST_INTERVAL_MINUTES` | 定时全量更新，默认 `30` |
| `WAQI_TOKEN` | 可选；若配置则可在后续版本中切换/补充 [WAQI API](https://aqicn.org/data-platform/token/) |
| `REFRESH_SECRET` | 若设置，则 `POST /api/refresh` 需带头 `X-Refresh-Secret` |

**切勿**将真实 Token 或密钥提交到公开 GitHub，仅通过环境变量注入。

### 仅前端 + 远程 API

若静态页托管在 Netlify / GitHub Pages，后端部署在 Railway / Render 等，打开：

`air.html?api=https://你的后端域名`（不要末尾斜杠）。

本地直接双击打开 `air.html`（`file://`）时，脚本默认请求 `http://127.0.0.1:5000`，便于联调。

## API 一览

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/health` | 健康检查 |
| GET | `/api/cities` | 前端主数据：城市列表 + 最新读数 + `history7d` / `history30d` |
| POST | `/api/refresh` | 触发立即全量采集（若配置了 `REFRESH_SECRET` 则需请求头） |
| GET | `/api/compliance-log?limit=20` | 最近合规/robots 记录 |
| GET | `/api/reference/aqi-bands` | 维基百科解析得到的参考分级（可能为空直至首次抓取成功） |

## 部署提示（作业「Live Deployment」）

1. **一体化部署**：将本仓库部署到 Railway / Render / Fly.io 等，启动命令 `python -m backend.app`，绑定 `PORT` 环境变量。
2. **前后端分离**：静态站点指向 `?api=` 你的后端 HTTPS 地址；后端需开启 CORS（本仓库已对 `/api/*` 放开）。

## 课程交付物对照

| 要求 | 说明 |
|------|------|
| PDF 报告 / 视频 / 在线链接 / GitHub | 报告与视频需自行录制与撰写；本仓库提供可部署代码与 README。 |
| `requirements.txt` | 已包含 Python 依赖。 |
| 合规与伦理 | 见页面「数据源与合规性说明」区块 + `compliance_log` 实现。 |

## 目录结构

```
├── air.html              # 前端单页
├── requirements.txt
├── backend/
│   ├── app.py            # Flask 入口与路由
│   ├── config.py
│   ├── cities.py         # 城市元数据与坐标
│   ├── db.py             # SQLite 与查询
│   ├── collectors/     # Open-Meteo、可选 WAQI API
│   ├── scrapers/       # robots 记录、维基百科 BS4
│   └── services/ingest.py
└── instance/             # 运行时自动创建，存放 .sqlite3（勿提交密钥）
```

## 免责声明

展示数据来自第三方开放接口与网页参考信息，仅供学习演示，不构成健康或出行建议。
