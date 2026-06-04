# Silver Guardian - Elder Care Platform / Silver Guardian 银发守护平台

Remote elder care platform. Monitor activity, detect scams, manage medications, handle tasks, and track health vitals.

远程银发守护平台。活动监测、防骗拦截、用药管理、远程代办、健康追踪。

## Features / 功能

- Activity monitoring & anomaly detection
- Behavioral fraud detection (8 scam types)
- Medication management & adherence
- Remote task management
- Health vitals tracking & trends
- Emergency SOS with geo-fencing
- Daily AI briefs
- Family member access control

- 活动监测与异常检测
- 行为防骗检测（8种诈骗类型）
- 用药管理与依从性追踪
- 远程代办管理
- 健康体征追踪与趋势分析
- 紧急SOS与电子围栏
- AI每日简报
- 家庭成员权限管理

## Tech Stack

- **Backend:** Python FastAPI + SQLAlchemy 2.0 (async) + PostgreSQL
- **Frontend:** React 19 + TypeScript + TailwindCSS + Vite + PWA
- **Auth:** JWT (HS256) + bcrypt + refresh token rotation
- **Rate Limiting:** slowapi (60 req/min global, 10/min auth)
- **AI:** DashScope (qwen-plus) - configurable via DASHSCOPE_MODEL env

## Quick Start

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env  # edit with your settings
uvicorn app.main:app --port 8003 --reload
```

API docs: http://localhost:8003/docs (development mode)

```bash
cd web
npm install
npm run dev
```

## Production

```bash
docker compose -f docker-compose.prod.yml up -d
# PostgreSQL + Redis + Nginx with SSL
```

Set all SECRET_KEY and DATABASE_URL env vars before starting.

## Tests

```bash
cd backend
python -m pytest tests/ -v
```

## License

MIT
