"""Region-aware demo data seeding.

RegionSeeder ABC → seed_hospitals(db) / seed_demo_business(db, user_id)
Each region provides locale-appropriate demo data.
"""
from abc import ABC, abstractmethod
from datetime import datetime, timezone, date, timedelta
import random


class RegionSeeder(ABC):
    """Abstract region seeder — provides locale-appropriate demo data."""

    @abstractmethod
    def get_region_code(self) -> str:
        ...

    @abstractmethod
    async def seed_hospitals(self, db) -> list:
        """Seed pet hospitals + price records for region. Returns list of hospital IDs."""
        ...

    @abstractmethod
    def get_demo_products(self) -> list[dict]:
        """Return demo product dicts for smb-ai-os."""
        ...

    @abstractmethod
    def get_demo_customers(self) -> list[dict]:
        """Return demo customer dicts."""
        ...

    @abstractmethod
    def get_income_platforms(self) -> list[str]:
        """Return income platform names for virtue."""
        ...

    @abstractmethod
    def get_demo_subscriptions(self) -> list[dict]:
        """Return demo subscriptions for subsai."""
        ...


# ── China region ──────────────────────────────────────────────────

CN_HOSPITALS = [
    {"name": "瑞鹏宠物医院(朝阳总院)", "city": "北京", "district": "朝阳区", "lat": 39.92, "lng": 116.46, "rating_avg": 4.5, "review_count": 328, "verified": True},
    {"name": "芭比堂宠物医院(海淀分院)", "city": "北京", "district": "海淀区", "lat": 39.96, "lng": 116.30, "rating_avg": 4.3, "review_count": 215, "verified": True},
    {"name": "宠爱国际动物医院(静安旗舰店)", "city": "上海", "district": "静安区", "lat": 31.23, "lng": 121.45, "rating_avg": 4.7, "review_count": 502, "verified": True},
    {"name": "艾贝尔宠物医院(浦东分院)", "city": "上海", "district": "浦东新区", "lat": 31.24, "lng": 121.54, "rating_avg": 4.2, "review_count": 187, "verified": True},
    {"name": "瑞派宠物医院(天河总院)", "city": "广州", "district": "天河区", "lat": 23.13, "lng": 113.36, "rating_avg": 4.4, "review_count": 276, "verified": False},
    {"name": "联合宠物医院(南山分院)", "city": "深圳", "district": "南山区", "lat": 22.54, "lng": 113.95, "rating_avg": 4.6, "review_count": 198, "verified": True},
    {"name": "美联众合动物医院(西湖分院)", "city": "杭州", "district": "西湖区", "lat": 30.27, "lng": 120.15, "rating_avg": 4.1, "review_count": 143, "verified": False},
    {"name": "派特宠物医院(武侯分院)", "city": "成都", "district": "武侯区", "lat": 30.58, "lng": 104.06, "rating_avg": 4.3, "review_count": 165, "verified": True},
    {"name": "纳吉亚宠物医院(江北分院)", "city": "重庆", "district": "江北区", "lat": 29.57, "lng": 106.55, "rating_avg": 4.0, "review_count": 98, "verified": False},
    {"name": "恒爱宠物医院(鼓楼分院)", "city": "南京", "district": "鼓楼区", "lat": 32.06, "lng": 118.78, "rating_avg": 4.5, "review_count": 210, "verified": True},
]

CN_PROCEDURES = [
    ("常规体检", 200, 500), ("疫苗(猫三联)", 120, 280), ("疫苗(犬五联)", 150, 300),
    ("血液生化12项", 300, 800), ("X光(单部位)", 150, 400), ("B超(腹部)", 260, 600),
    ("洁牙(基础)", 400, 1200), ("绝育手术(公猫)", 350, 900), ("绝育手术(母猫)", 600, 1500),
    ("绝育手术(公犬)", 500, 1200), ("驱虫(体内)", 50, 150), ("驱虫(体外)", 80, 200),
]

CN_PRODUCTS = [
    {"name": "招牌咖啡", "category": "饮品", "cost_price": 15, "sell_price": 38, "stock_qty": 100, "min_stock": 20},
    {"name": "抹茶拿铁", "category": "饮品", "cost_price": 12, "sell_price": 35, "stock_qty": 80, "min_stock": 15},
    {"name": "提拉米苏", "category": "甜品", "cost_price": 18, "sell_price": 48, "stock_qty": 20, "min_stock": 5},
    {"name": "三明治", "category": "轻食", "cost_price": 12, "sell_price": 35, "stock_qty": 15, "min_stock": 5},
    {"name": "牛角包", "category": "烘焙", "cost_price": 8, "sell_price": 22, "stock_qty": 45, "min_stock": 10},
    {"name": "芝士蛋糕", "category": "甜品", "cost_price": 22, "sell_price": 58, "stock_qty": 8, "min_stock": 3},
    {"name": "鸡肉沙拉", "category": "轻食", "cost_price": 15, "sell_price": 42, "stock_qty": 12, "min_stock": 3},
    {"name": "美式咖啡", "category": "饮品", "cost_price": 10, "sell_price": 28, "stock_qty": 120, "min_stock": 25},
]

CN_CUSTOMERS = [
    {"name": "王姐", "phone": "13900001111", "wechat": "wangjie_coffee", "tags": ["常客", "会员"], "total_orders": 32, "total_spent": 1456, "notes": "每天早上8:30来买招牌咖啡"},
    {"name": "李先生", "phone": "13700002222", "tags": ["新客"], "total_orders": 3, "total_spent": 126, "notes": "附近写字楼上班"},
    {"name": "赵小姐", "phone": "13500003333", "wechat": "zhaoxx_sweet", "tags": ["甜品爱好者", "会员"], "total_orders": 18, "total_spent": 890},
    {"name": "钱大爷", "phone": "13300004444", "tags": ["常客"], "total_orders": 45, "total_spent": 1680, "notes": "每天下午来买牛角包+咖啡"},
    {"name": "周经理", "phone": "13100005555", "wechat": "zhou_office", "tags": ["企业客户"], "total_orders": 8, "total_spent": 2450, "notes": "公司团购，每次10杯起"},
]

CN_INCOME_PLATFORMS = ["zhihu", "wechat", "upwork", "alipay", "douyin", "xiaohongshu"]

CN_SUBSCRIPTIONS = [
    {"merchant_name": "Netflix", "amount": 15.99, "billing_cycle": "monthly", "status": "active"},
    {"merchant_name": "Spotify", "amount": 9.99, "billing_cycle": "monthly", "status": "active"},
    {"merchant_name": "iCloud+ 200GB", "amount": 21.00, "billing_cycle": "monthly", "status": "active"},
    {"merchant_name": "ChatGPT Plus", "amount": 20.00, "billing_cycle": "monthly", "status": "active"},
    {"merchant_name": "Amazon Prime", "amount": 288.00, "billing_cycle": "yearly", "status": "active"},
]

# ── US / International region ─────────────────────────────────────

INTL_HOSPITALS = [
    {"name": "VCA Animal Hospital (West LA)", "city": "Los Angeles", "district": "West LA", "lat": 34.05, "lng": -118.44, "rating_avg": 4.3, "review_count": 412, "verified": True},
    {"name": "Banfield Pet Hospital (Midtown)", "city": "New York", "district": "Manhattan", "lat": 40.75, "lng": -73.99, "rating_avg": 4.1, "review_count": 356, "verified": True},
    {"name": "BluePearl Pet Hospital (Loop)", "city": "Chicago", "district": "The Loop", "lat": 41.88, "lng": -87.63, "rating_avg": 4.5, "review_count": 289, "verified": True},
    {"name": "MedVet Silicon Valley", "city": "San Jose", "district": "Silicon Valley", "lat": 37.34, "lng": -121.89, "rating_avg": 4.4, "review_count": 198, "verified": True},
    {"name": "Thrive Pet Healthcare (Uptown)", "city": "Dallas", "district": "Uptown", "lat": 32.78, "lng": -96.80, "rating_avg": 4.2, "review_count": 176, "verified": True},
    {"name": "Blue Cross Animal Hospital", "city": "London", "district": "Victoria", "lat": 51.50, "lng": -0.14, "rating_avg": 4.4, "review_count": 310, "verified": True},
    {"name": "Greencross Vets (CBD)", "city": "Sydney", "district": "CBD", "lat": -33.87, "lng": 151.21, "rating_avg": 4.3, "review_count": 245, "verified": True},
    {"name": "AniCura Tierklinik", "city": "Berlin", "district": "Mitte", "lat": 52.52, "lng": 13.40, "rating_avg": 4.6, "review_count": 187, "verified": True},
    {"name": "Toronto Animal Health (Downtown)", "city": "Toronto", "district": "Downtown", "lat": 43.65, "lng": -79.38, "rating_avg": 4.1, "review_count": 155, "verified": False},
    {"name": "Advanced PetCare (City Centre)", "city": "Singapore", "district": "Central", "lat": 1.29, "lng": 103.85, "rating_avg": 4.5, "review_count": 280, "verified": True},
]

INTL_PROCEDURES = [
    ("Wellness Exam", 50, 85), ("Vaccine (FVRCP)", 25, 55), ("Vaccine (DHPP)", 30, 60),
    ("Blood Panel (CBC+Chem)", 120, 300), ("X-Ray (1 view)", 100, 250), ("Ultrasound (abdominal)", 200, 500),
    ("Dental Cleaning", 300, 900), ("Neuter (cat, male)", 150, 400), ("Spay (cat, female)", 250, 600),
    ("Neuter (dog, male)", 200, 500), ("Fecal Exam", 30, 75), ("Heartworm Test", 35, 80),
]

INTL_PRODUCTS = [
    {"name": "Signature Latte", "category": "Beverages", "cost_price": 2.00, "sell_price": 5.50, "stock_qty": 100, "min_stock": 20},
    {"name": "Matcha Latte", "category": "Beverages", "cost_price": 1.80, "sell_price": 5.00, "stock_qty": 80, "min_stock": 15},
    {"name": "Tiramisu", "category": "Desserts", "cost_price": 2.50, "sell_price": 7.00, "stock_qty": 20, "min_stock": 5},
    {"name": "Club Sandwich", "category": "Food", "cost_price": 1.80, "sell_price": 5.00, "stock_qty": 15, "min_stock": 5},
    {"name": "Croissant", "category": "Bakery", "cost_price": 1.20, "sell_price": 3.50, "stock_qty": 45, "min_stock": 10},
    {"name": "Cheesecake", "category": "Desserts", "cost_price": 3.00, "sell_price": 8.50, "stock_qty": 8, "min_stock": 3},
    {"name": "Caesar Salad", "category": "Food", "cost_price": 2.20, "sell_price": 6.00, "stock_qty": 12, "min_stock": 3},
    {"name": "Americano", "category": "Beverages", "cost_price": 1.50, "sell_price": 4.00, "stock_qty": 120, "min_stock": 25},
]

INTL_CUSTOMERS = [
    {"name": "Alice Johnson", "phone": "212-555-0101", "tags": ["regular", "member"], "total_orders": 32, "total_spent": 210.50, "notes": "Comes in every morning for a latte"},
    {"name": "Bob Smith", "phone": "212-555-0202", "tags": ["new"], "total_orders": 3, "total_spent": 18.00, "notes": "Works at nearby office building"},
    {"name": "Clara Davis", "phone": "212-555-0303", "tags": ["dessert lover", "member"], "total_orders": 18, "total_spent": 132.00},
    {"name": "David Wilson", "phone": "212-555-0404", "tags": ["regular"], "total_orders": 45, "total_spent": 246.00, "notes": "Afternoon croissant + coffee"},
    {"name": "Emma Brown", "phone": "212-555-0505", "tags": ["corporate"], "total_orders": 8, "total_spent": 360.00, "notes": "Company catering, 10+ drinks per order"},
]

INTL_INCOME_PLATFORMS = ["upwork", "fiverr", "toptal", "patreon", "substack", "etsy"]

INTL_SUBSCRIPTIONS = [
    {"merchant_name": "Netflix", "amount": 15.99, "billing_cycle": "monthly", "status": "active"},
    {"merchant_name": "Spotify", "amount": 9.99, "billing_cycle": "monthly", "status": "active"},
    {"merchant_name": "Amazon Prime", "amount": 139.00, "billing_cycle": "yearly", "status": "active"},
    {"merchant_name": "ChatGPT Plus", "amount": 20.00, "billing_cycle": "monthly", "status": "active"},
    {"merchant_name": "Disney+", "amount": 13.99, "billing_cycle": "monthly", "status": "active"},
]


class ChinaRegionSeeder(RegionSeeder):
    def get_region_code(self) -> str:
        return "CN"

    async def seed_hospitals(self, db) -> list:
        from sqlalchemy import select
        from app.models import PetHospital, PriceRecord

        existing = (await db.execute(select(PetHospital).limit(1))).scalars().first()
        if existing:
            return []

        random.seed(42)
        hospitals = []
        for hd in CN_HOSPITALS:
            h = PetHospital(**hd)
            db.add(h)
            hospitals.append(h)
        await db.flush()

        for h in hospitals:
            for proc_name, price_min, price_max in random.sample(CN_PROCEDURES, 6):
                for species in ["猫", "狗"]:
                    db.add(PriceRecord(
                        hospital_id=h.id,
                        procedure_name=proc_name,
                        pet_species=species,
                        price=round(random.uniform(price_min, price_max), 2),
                        source_type=random.choice(["ugc", "official", "crawl"]),
                        reported_at=datetime.now(timezone.utc),
                    ))
        await db.flush()
        return [h.id for h in hospitals]

    def get_demo_products(self) -> list[dict]:
        return CN_PRODUCTS

    def get_demo_customers(self) -> list[dict]:
        return CN_CUSTOMERS

    def get_income_platforms(self) -> list[str]:
        return CN_INCOME_PLATFORMS

    def get_demo_subscriptions(self) -> list[dict]:
        return CN_SUBSCRIPTIONS


class DefaultRegionSeeder(RegionSeeder):
    def get_region_code(self) -> str:
        return "XX"

    async def seed_hospitals(self, db) -> list:
        from sqlalchemy import select
        from app.models import PetHospital, PriceRecord

        existing = (await db.execute(select(PetHospital).limit(1))).scalars().first()
        if existing:
            return []

        random.seed(42)
        hospitals = []
        for hd in INTL_HOSPITALS:
            h = PetHospital(**hd)
            db.add(h)
            hospitals.append(h)
        await db.flush()

        for h in hospitals:
            for proc_name, price_min, price_max in random.sample(INTL_PROCEDURES, 6):
                for species in ["Cat", "Dog"]:
                    db.add(PriceRecord(
                        hospital_id=h.id,
                        procedure_name=proc_name,
                        pet_species=species,
                        price=round(random.uniform(price_min, price_max), 2),
                        source_type=random.choice(["ugc", "official", "crawl"]),
                        reported_at=datetime.now(timezone.utc),
                    ))
        await db.flush()
        return [h.id for h in hospitals]

    def get_demo_products(self) -> list[dict]:
        return INTL_PRODUCTS

    def get_demo_customers(self) -> list[dict]:
        return INTL_CUSTOMERS

    def get_income_platforms(self) -> list[str]:
        return INTL_INCOME_PLATFORMS

    def get_demo_subscriptions(self) -> list[dict]:
        return INTL_SUBSCRIPTIONS


_SEEDERS: dict[str, RegionSeeder] = {
    "CN": ChinaRegionSeeder(),
    "XX": DefaultRegionSeeder(),
}


def get_region_seeder(region_code: str = "XX") -> RegionSeeder:
    return _SEEDERS.get(region_code, _SEEDERS["XX"])
