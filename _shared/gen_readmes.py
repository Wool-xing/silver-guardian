"""Generate bilingual READMEs for all 5 products."""
import pathlib

readmes = {
    'subsai': {
        'en_title': 'SubsAI - Subscription Manager',
        'zh_title': 'SubsAI 订阅管家',
        'en_desc': 'AI-powered subscription management. Import bills, detect subscriptions, get optimization suggestions and renewal alerts.',
        'zh_desc': 'AI驱动个人订阅管理。账单导入、订阅检测、优化建议、到期提醒。',
        'port': '8000',
        'features_en': '- Multi-source bill import (Alipay, WeChat, bank CSV)\n- AI bill parsing with LLM\n- Subscription detection & tracking\n- Price monitoring & market comparison\n- Smart alerts (trial ending, price change, unused)\n- Budget planner\n- Spending analytics & trends\n- Mobile app (React Native)',
        'features_zh': '- 多源账单导入\n- AI智能账单解析\n- 订阅自动检测与追踪\n- 价格监控与市场比价\n- 智能提醒（试用到期、价格变动、闲置检测）\n- 预算规划\n- 消费分析与趋势\n- 移动端App（React Native）',
    },
    'smb-ai-os': {
        'en_title': 'SMB AI Business OS',
        'zh_title': 'SMB AI经营OS',
        'en_desc': 'AI-powered small business management. Manage products, orders, customers, inventory, expenses, and get AI business insights.',
        'zh_desc': 'AI驱动小商户经营管理。商品、订单、客户、库存、支出管理，AI经营洞察。',
        'port': '8004',
        'features_en': '- Product & inventory management\n- Order tracking (multi-channel)\n- Customer management with RFM segmentation\n- Expense tracking\n- AI business insights & forecasts\n- Inventory forecasting\n- Cash flow projection\n- Churn prediction\n- Product bundle recommendations\n- Break-even analysis',
        'features_zh': '- 商品与库存管理\n- 订单追踪（多渠道）\n- 客户管理与RFM分层\n- 支出管理\n- AI经营洞察与预测\n- 库存预测\n- 现金流预测\n- 客户流失预测\n- 产品捆绑推荐\n- 盈亏平衡分析',
    },
    'virtue': {
        'en_title': 'Virtue - Virtual Employer',
        'zh_title': 'Virtue 虚拟雇主',
        'en_desc': 'All-in-one freelancer financial platform. Aggregate income, diagnose insurance gaps, estimate taxes, and build skill profiles.',
        'zh_desc': '自由职业者一站式金融平台。收入聚合、保障诊断、税务估算、技能画像。',
        'port': '8001',
        'features_en': '- Multi-platform income aggregation\n- Income classification & analytics\n- Smart tax estimation (progressive rates)\n- Social insurance gap diagnosis\n- Skill market matching (14 skills)\n- Contract generator (4 templates)\n- Income anomaly detection\n- Tax checklist generator',
        'features_zh': '- 多平台收入聚合\n- 收入分类与分析\n- AI智能税务估算\n- 社保缺口诊断\n- 技能市场匹配（14项技能）\n- 合同生成器（4种模板）\n- 收入异常检测\n- 税务清单生成',
    },
    'pettrust': {
        'en_title': 'PetTrust - Pet Healthcare Transparency',
        'zh_title': 'PetTrust 宠物医疗透明化平台',
        'en_desc': 'Pet healthcare price comparison and transparency. Search prices, compare hospitals, resolve disputes with AI, and manage pet profiles.',
        'zh_desc': '宠物医疗价格透明化平台。价格搜索、多院比价、AI争议鉴定、宠物档案管理。',
        'port': '8002',
        'features_en': '- Price search across hospitals\n- Hospital comparison & ranking\n- AI dispute assessment\n- Pet health timeline\n- Vaccination schedule\n- Insurance plan comparison (5 plans)\n- Treatment cost estimator (12 procedures)\n- Hospital reputation scoring\n- Pet wellness score',
        'features_zh': '- 跨医院价格搜索\n- 医院比价与排名\n- AI争议鉴定\n- 宠物健康时间线\n- 疫苗接种计划\n- 保险方案对比（5种方案）\n- 治疗费用估算（12项医疗项目）\n- 医院声誉评分\n- 宠物健康评分',
    },
    'silver-guardian': {
        'en_title': 'Silver Guardian - Elder Care Platform',
        'zh_title': 'Silver Guardian 银发守护平台',
        'en_desc': 'Remote elder care platform. Monitor activity, detect scams, manage medications, handle tasks, and track health vitals.',
        'zh_desc': '远程银发守护平台。活动监测、防骗拦截、用药管理、远程代办、健康追踪。',
        'port': '8003',
        'features_en': '- Activity monitoring & anomaly detection\n- Behavioral fraud detection (8 scam types)\n- Medication management & adherence\n- Remote task management\n- Health vitals tracking & trends\n- Emergency SOS with geo-fencing\n- Daily AI briefs\n- Family member access control',
        'features_zh': '- 活动监测与异常检测\n- 行为防骗检测（8种诈骗类型）\n- 用药管理与依从性追踪\n- 远程代办管理\n- 健康体征追踪与趋势分析\n- 紧急SOS与电子围栏\n- AI每日简报\n- 家庭成员权限管理',
    },
}

TEMPLATE = """# {en_title} / {zh_title}

{en_desc}

{zh_desc}

## Features / 功能

{features_en}

{features_zh}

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
uvicorn app.main:app --port {port} --reload
```

API docs: http://localhost:{port}/docs (development mode)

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
"""

for slug, data in readmes.items():
    content = TEMPLATE.format(**data)
    pathlib.Path(f'D:/项目文件/五个项目/{slug}/README.md').write_text(content, encoding='utf-8')
    print(f'OK: {slug}')

print('All READMEs generated')
