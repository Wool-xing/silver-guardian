# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

silver-guardian (银发守护平台) — 纯软件方案：子女用Web App远程守护父母——AI活动监测+防骗拦截+远程代办+用药提醒+电子围栏。

## Commands

```bash
# Backend
cd backend && uvicorn app.main:app --reload --port 8003
cd backend && python -m pytest -v
cd backend && docker compose -p silver-guardian up -d

# Frontend
cd web && npm run dev        # proxies /api → localhost:8003
cd web && npm run build
cd web && npm run test       # vitest
```

## Architecture

```
backend/app/
├── main.py                # FastAPI (port 8003)
├── config.py              # SILVERGUARDIAN_ prefix
├── api/
│   ├── auth.py            # /auth/register, /auth/login
│   ├── elders.py          # /elders/ CRUD + bind/unbind
│   ├── activity.py        # /activity/ logs + /briefs/ daily summary
│   ├── alerts.py          # /alerts/ security alerts
│   ├── medications.py     # /medications/ + medication logs
│   ├── tasks.py           # /tasks/ remote tasks
│   └── family.py          # /family/ members + permissions
├── models/__init__.py     # 12 tables: User, Elder, GuardianElder, ActivityLog, DailyBrief, Alert, Medication, MedicationLog, Task, GeoFence, GeoFenceLog, HealthVital
├── core/                  # database, security, middleware, limiter, logging, context, _shared_path
└── services/              # activity_analyzer, fraud_detector, brief_generator, medication_intelligence, ai_client
```

## Data Models

- **User**: id, phone, hashed_password, full_name
- **Elder**: id, phone, name, birthday, address, wechat_union_id, emergency_contacts(JSONB), medical_notes
- **GuardianElder**: guardian_id FK→users, elder_id FK→elders, relationship, permissions(JSONB)
- **ActivityLog**: elder_id FK, record_type(steps/location/call/sms), data(JSONB), recorded_at
- **DailyBrief**: elder_id FK, brief_date, steps, locations(JSONB), events(JSONB), ai_summary, anomaly_flag
- **Alert**: elder_id FK, alert_type, severity, title, description, is_resolved, resolved_by
- **Medication**: elder_id FK, drug_name, dosage, frequency, reminder_times(JSONB), start_date, end_date
- **MedicationLog**: medication_id FK, taken_at, confirmed_by
- **Task**: elder_id FK, guardian_id FK, task_type, task_data(JSONB), status, result_summary
- **GeoFence**: elder_id FK, name, lat, lng, radius_m, is_active
- **GeoFenceLog**: fence_id FK, elder_id FK, event_type(enter/exit), recorded_at
- **HealthVital**: elder_id FK, vital_type, value, unit, recorded_at

## Differentiated Features

- **Fraud detection** (`_shared/regional/fraud.py`): weighted risk scoring (0-100), phone number analysis, call pattern tracking, URL/shortened-link detection
- **Activity monitoring**: step tracking, location history, daily AI briefs
- **Medication reminders**: scheduled medication with adherence tracking
- **Geo-fencing**: electronic fence zones with enter/exit alerts
- **Health vitals**: blood pressure, blood sugar, heart rate tracking with trend analysis

## Ports

API 8003, PG 5436, Redis 6383
