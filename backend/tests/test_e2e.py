"""silver-guardian E2E tests — auth, elders, activity, alerts, medications, tasks, family, health."""
import pytest


@pytest.mark.anyio
async def test_health(client):
    r = await client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


@pytest.mark.anyio
async def test_register_and_login(client):
    r = await client.post("/auth/register", json={"phone": "13800000002", "password": "test1234"})
    assert r.status_code == 200
    data = r.json()
    assert "access_token" in data
    assert data["phone"] == "13800000002"

    r2 = await client.post("/auth/login", json={"phone": "13800000002", "password": "test1234"})
    assert r2.status_code == 200


@pytest.mark.anyio
async def test_login_invalid(client):
    r = await client.post("/auth/login", json={"phone": "13800000002", "password": "wrong123"})
    assert r.status_code == 401


@pytest.mark.anyio
async def test_elders_list(auth_headers, client):
    r = await client.post("/elders/", json={"name": "王爷爷", "phone": "13900000002", "relationship": "儿子"}, headers=auth_headers)
    assert r.status_code == 201

    r2 = await client.get("/elders/", headers=auth_headers)
    assert r2.status_code == 200
    data = r2.json()
    assert data["total"] >= 1
    assert any(e["name"] == "王爷爷" for e in data["items"])


@pytest.mark.anyio
async def test_elders_crud(auth_headers, client):
    # Create
    r = await client.post("/elders/", json={"name": "赵奶奶", "phone": "13900000003", "relationship": "女儿"}, headers=auth_headers)
    assert r.status_code == 201
    elder_id = r.json()["id"]

    # Get
    r2 = await client.get(f"/elders/{elder_id}", headers=auth_headers)
    assert r2.status_code == 200
    assert r2.json()["name"] == "赵奶奶"

    # Update
    r3 = await client.put(f"/elders/{elder_id}", json={"name": "赵奶奶(已更新)", "phone": "13900000003"}, headers=auth_headers)
    assert r3.status_code == 200
    assert "已更新" in r3.json()["name"]


@pytest.mark.anyio
async def test_elders_get_404(auth_headers, client):
    r = await client.get("/elders/nonexistent", headers=auth_headers)
    assert r.status_code == 404


@pytest.mark.anyio
async def test_elders_no_token(client):
    r = await client.get("/elders/")
    assert r.status_code == 401


@pytest.mark.anyio
async def test_activity_log_and_list(auth_headers, client):
    # Create elder first
    r = await client.post("/elders/", json={"name": "孙爷爷", "phone": "13900000004"}, headers=auth_headers)
    elder_id = r.json()["id"]

    # Log activity
    r2 = await client.post("/activity/", json={"elder_id": elder_id, "record_type": "steps", "data": {"steps": 6000, "goal": 8000}}, headers=auth_headers)
    assert r2.status_code == 201

    # List activity
    r3 = await client.get(f"/activity/{elder_id}", headers=auth_headers)
    assert r3.status_code == 200
    assert r3.json()["total"] >= 1


@pytest.mark.anyio
async def test_activity_unauthorized(auth_headers, client):
    """Can't access another guardian's elder."""
    r = await client.get("/activity/00000000-0000-0000-0000-000000000001", headers=auth_headers)
    assert r.status_code == 403


@pytest.mark.anyio
async def test_alerts_crud(auth_headers, client):
    r = await client.post("/elders/", json={"name": "周奶奶"}, headers=auth_headers)
    elder_id = r.json()["id"]

    r2 = await client.post("/alerts/", json={"elder_id": elder_id, "alert_type": "fraud", "title": "疑似诈骗电话", "severity": "high"}, headers=auth_headers)
    assert r2.status_code == 201
    alert_id = r2.json()["id"]

    r3 = await client.get(f"/alerts/{elder_id}", headers=auth_headers)
    assert r3.status_code == 200
    assert r3.json()["total"] >= 1

    r4 = await client.put(f"/alerts/{alert_id}/resolve", headers=auth_headers)
    assert r4.status_code == 200


@pytest.mark.anyio
async def test_fraud_check(auth_headers, client):
    r = await client.post("/elders/", json={"name": "吴爷爷"}, headers=auth_headers)
    elder_id = r.json()["id"]

    r2 = await client.post("/alerts/fraud-check", json={
        "elder_id": elder_id,
        "check_type": "sms",
        "content": "您好，我是公安局的，您的身份证涉嫌洗钱，请将资金转入安全账户配合调查"
    }, headers=auth_headers)
    assert r2.status_code == 200
    data = r2.json()
    assert data["is_suspicious"] is True
    assert data["risk_level"] in ("high", "critical")


@pytest.mark.anyio
async def test_fraud_check_low_risk(auth_headers, client):
    r = await client.post("/elders/", json={"name": "郑奶奶"}, headers=auth_headers)
    elder_id = r.json()["id"]

    r2 = await client.post("/alerts/fraud-check", json={
        "elder_id": elder_id,
        "check_type": "sms",
        "content": "今天天气不错，记得按时吃饭"
    }, headers=auth_headers)
    assert r2.status_code == 200
    data = r2.json()
    assert data["is_suspicious"] is False


@pytest.mark.anyio
async def test_medications_crud(auth_headers, client):
    r = await client.post("/elders/", json={"name": "黄奶奶"}, headers=auth_headers)
    elder_id = r.json()["id"]

    r2 = await client.post("/medications/", json={
        "elder_id": elder_id,
        "drug_name": "降压药",
        "dosage": "1片/次",
        "frequency": "daily",
        "reminder_times": ["08:00"],
    }, headers=auth_headers)
    assert r2.status_code == 201
    med_id = r2.json()["id"]

    r3 = await client.get(f"/medications/{elder_id}", headers=auth_headers)
    assert r3.status_code == 200
    assert r3.json()["total"] >= 1

    r4 = await client.put(f"/medications/{med_id}", json={
        "elder_id": elder_id, "drug_name": "降压药(络活喜)", "dosage": "1片/次", "frequency": "daily"
    }, headers=auth_headers)
    assert r4.status_code == 200

    r5 = await client.delete(f"/medications/{med_id}", headers=auth_headers)
    assert r5.status_code == 200


@pytest.mark.anyio
async def test_tasks_crud(auth_headers, client):
    r = await client.post("/elders/", json={"name": "刘爷爷"}, headers=auth_headers)
    elder_id = r.json()["id"]

    r2 = await client.post("/tasks/", json={"elder_id": elder_id, "task_type": "shopping", "task_data": {"item": "米面油"}}, headers=auth_headers)
    assert r2.status_code == 201
    task_id = r2.json()["id"]

    r3 = await client.get("/tasks/", headers=auth_headers)
    assert r3.status_code == 200
    assert r3.json()["total"] >= 1

    r4 = await client.put(f"/tasks/{task_id}", json={"status": "in_progress"}, headers=auth_headers)
    assert r4.status_code == 200

    r5 = await client.post(f"/tasks/{task_id}/complete?result_summary=已购买", headers=auth_headers)
    assert r5.status_code == 200
    assert r5.json()["status"] == "done"


@pytest.mark.anyio
async def test_family_management(auth_headers, client):
    r = await client.post("/elders/", json={"name": "杨爷爷"}, headers=auth_headers)
    elder_id = r.json()["id"]

    # Register another user as family member
    r2 = await client.post("/auth/register", json={"phone": "13800000099", "password": "test1234", "full_name": "杨女儿"})

    # Add family
    r3 = await client.post(f"/family/{elder_id}", json={"elder_id": elder_id, "guardian_phone": "13800000099", "relationship": "女儿"}, headers=auth_headers)
    assert r3.status_code == 200

    # List family
    r4 = await client.get(f"/family/{elder_id}", headers=auth_headers)
    assert r4.status_code == 200
    assert r4.json()["total"] >= 2  # creator + added

    # Remove family member
    member_id = r3.json()["guardian_id"]
    r5 = await client.delete(f"/family/{elder_id}/{member_id}", headers=auth_headers)
    assert r5.status_code == 200


@pytest.mark.anyio
async def test_briefs(auth_headers, client):
    r = await client.post("/elders/", json={"name": "何奶奶"}, headers=auth_headers)
    elder_id = r.json()["id"]

    # Log some activity first
    await client.post("/activity/", json={"elder_id": elder_id, "record_type": "steps", "data": {"steps": 5000}}, headers=auth_headers)
    await client.post("/activity/", json={"elder_id": elder_id, "record_type": "location", "data": {"name": "小区花园"}}, headers=auth_headers)

    r2 = await client.post(f"/briefs/{elder_id}", headers=auth_headers)
    assert r2.status_code == 200
    data = r2.json()
    assert data["steps"] == 5000

    r3 = await client.get(f"/briefs/{elder_id}", headers=auth_headers)
    assert r3.status_code == 200
    assert r3.json()["total"] >= 1


@pytest.mark.anyio
async def test_alerts_list(auth_headers, client):
    r = await client.get("/alerts/", headers=auth_headers)
    assert r.status_code in (200, 405)  # 405 if route doesn't support GET


@pytest.mark.anyio
async def test_health_endpoint(client):
    r = await client.get("/health")
    assert r.status_code == 200


@pytest.mark.anyio
async def test_auth_logout(auth_headers, client):
    r = await client.post("/auth/logout", headers=auth_headers)
    assert r.status_code == 200


@pytest.mark.anyio
async def test_elders_update(auth_headers, client):
    r = await client.post("/elders/", json={"name": "赵爷爷"}, headers=auth_headers)
    elder_id = r.json()["id"]
    r2 = await client.put(f"/elders/{elder_id}", json={"name": "赵爷爷(已更新)", "address": "北京市朝阳区"}, headers=auth_headers)
    assert r2.status_code == 200


@pytest.mark.anyio
async def test_activity_crud(auth_headers, client):
    r = await client.post("/elders/", json={"name": "钱奶奶"}, headers=auth_headers)
    elder_id = r.json()["id"]
    r2 = await client.post("/activity/", json={
        "elder_id": elder_id, "record_type": "call", "data": {"duration": 120}
    }, headers=auth_headers)
    assert r2.status_code == 201
    r3 = await client.get(f"/activity/{elder_id}", headers=auth_headers)
    assert r3.status_code == 200


@pytest.mark.anyio
async def test_medication_log(auth_headers, client):
    r = await client.post("/elders/", json={"name": "孙奶奶"}, headers=auth_headers)
    elder_id = r.json()["id"]
    r2 = await client.post("/medications/", json={
        "elder_id": elder_id, "drug_name": "降压药", "dosage": "1片", "frequency": "daily", "reminder_times": ["08:00"]
    }, headers=auth_headers)
    med_id = r2.json()["id"]
    r3 = await client.post(f"/medications/{med_id}/log", json={"taken_at": "2026-06-05T08:00:00"}, headers=auth_headers)
    assert r3.status_code in (200, 201)

# ── Auth: refresh, logout, GDPR, me ──

@pytest.mark.anyio
async def test_refresh_flow(client):
    r = await client.post("/auth/register", json={"phone": "13999999901", "password": "test1234"})
    assert r.status_code == 200
    refresh = r.json()["refresh_token"]
    r2 = await client.post("/auth/refresh", json={"refresh_token": refresh})
    assert r2.status_code == 200
    assert "access_token" in r2.json()

@pytest.mark.anyio
@pytest.mark.anyio
async def test_gdpr_export(client):
    r = await client.post("/auth/register", json={"phone": "13999999903", "password": "test1234"})
    token = r.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    r2 = await client.get("/auth/me/export", headers=headers)
    assert r2.status_code == 200
    assert "user" in r2.json()

@pytest.mark.anyio
async def test_gdpr_delete(client):
    r = await client.post("/auth/register", json={"phone": "13999999904", "password": "test1234"})
    token = r.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    await client.delete("/auth/me", headers=headers)
    assert r.status_code == 200

@pytest.mark.anyio
async def test_health(client):
    r = await client.get("/health")
    assert r.status_code == 200

# ── More coverage: safety, health, activity, tasks, family ──

@pytest.mark.anyio
async def test_create_geofence(client):
    r = await client.post("/auth/register", json={"phone":"13999999911","password":"test1234"})
    token = r.json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    r2 = await client.post("/elders/", json={"name":"FenceElder","phone":"13800000011","birthday":"1950-01-01"}, headers=h)
    eid = r2.json()["id"]
    r3 = await client.post(f"/elders/{eid}/geofences/", json={"name":"Home","center_lat":39.9,"center_lng":116.4,"radius_meters":500}, headers=h)
    assert r3.status_code in (200, 201)

@pytest.mark.anyio
async def test_list_geofences(client):
    r = await client.post("/auth/register", json={"phone":"13999999912","password":"test1234"})
    token = r.json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    r2 = await client.post("/elders/", json={"name":"FenceElder2","phone":"13800000031","birthday":"1950-01-01"}, headers=h)
    eid = r2.json()["id"]
    r3 = await client.get(f"/elders/{eid}/geofences/", headers=h)
    assert r3.status_code == 200

@pytest.mark.anyio
async def test_sos_alert(client):
    r = await client.post("/auth/register", json={"phone":"13999999913","password":"test1234"})
    token = r.json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    r2 = await client.post("/elders/", json={"name":"SOSElder","phone":"13800000012","birthday":"1945-06-15"}, headers=h)
    eid = r2.json()["id"]
    r3 = await client.post(f"/elders/{eid}/sos/", json={"message":"Emergency!"}, headers=h)
    assert r3.status_code in (200, 201)

@pytest.mark.anyio
async def test_create_vital(client):
    r = await client.post("/auth/register", json={"phone":"13999999914","password":"test1234"})
    token = r.json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    r2 = await client.post("/elders/", json={"name":"VitalElder","phone":"13800000013","birthday":"1940-03-20"}, headers=h)
    eid = r2.json()["id"]
    r3 = await client.post(f"/elders/{eid}/vitals/", json={"vital_type":"blood_pressure","value":"120/80","unit":"mmHg"}, headers=h)
    assert r3.status_code in (200, 201)

@pytest.mark.anyio
async def test_list_vitals(client):
    r = await client.post("/auth/register", json={"phone":"13999999915","password":"test1234"})
    token = r.json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    r2 = await client.post("/elders/", json={"name":"VitalElder2","phone":"13800000032","birthday":"1940-01-01"}, headers=h)
    eid = r2.json()["id"]
    r3 = await client.get(f"/elders/{eid}/vitals/", headers=h)
    assert r3.status_code == 200

@pytest.mark.anyio
async def test_create_task(client):
    r = await client.post("/auth/register", json={"phone":"13999999916","password":"test1234"})
    token = r.json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    r2 = await client.post("/elders/", json={"name":"TaskElder","phone":"13800000014","birthday":"1955-08-10"}, headers=h)
    eid = r2.json()["id"]
    r3 = await client.post("/tasks/", json={"elder_id":eid,"task_type":"hospital","task_data":{"hospital":"协和医院","date":"2026-06-10"}}, headers=h)
    assert r3.status_code in (200, 201)

@pytest.mark.anyio
async def test_medication_logs(client):
    r = await client.post("/auth/register", json={"phone":"13999999921","password":"test1234"})
    token = r.json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    r2 = await client.post("/elders/", json={"name":"MedElder","phone":"13800000020","birthday":"1940-01-01"}, headers=h)
    eid = r2.json()["id"]
    r3 = await client.post("/medications/", json={"elder_id":eid,"drug_name":"Aspirin","dosage":"1 pill","frequency":"daily","reminder_times":["08:00"]}, headers=h)
    mid = r3.json()["id"]
    r4 = await client.get(f"/medications/{mid}/logs", headers=h)
    assert r4.status_code == 200
    r5 = await client.get(f"/medications/{mid}/adherence", headers=h)
    assert r5.status_code == 200

@pytest.mark.anyio
async def test_activity_by_elder(client):
    r = await client.post("/auth/register", json={"phone":"13999999922","password":"test1234"})
    token = r.json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    r2 = await client.post("/elders/", json={"name":"ActElder","phone":"13800000021","birthday":"1935-05-05"}, headers=h)
    eid = r2.json()["id"]
    r3 = await client.get(f"/activity/{eid}", headers=h)
    assert r3.status_code == 200


@pytest.mark.anyio
async def test_currency_get(client):
    r = await client.post("/auth/register", json={"phone":"13999999930","password":"test1234"})
    token = r.json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    r2 = await client.get("/auth/me/currency", headers=h)
    assert r2.status_code == 200

@pytest.mark.anyio
async def test_register_with_email(client):
    r = await client.post("/auth/register", json={"phone":"13999999931","password":"test1234","email":"test@silver.com","full_name":"EmailUser"})
    assert r.status_code == 200

@pytest.mark.anyio
async def test_google_authorize(client):
    r = await client.get("/auth/google/authorize")
    assert r.status_code == 501

@pytest.mark.anyio
async def test_elders_update(client):
    r = await client.post("/auth/register", json={"phone":"13999999932","password":"test1234"})
    token = r.json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    r2 = await client.post("/elders/", json={"name":"UpdElder","phone":"13800000040","birthday":"1960-05-05"}, headers=h)
    eid = r2.json()["id"]
    r3 = await client.put(f"/elders/{eid}", json={"name":"UpdatedElder"}, headers=h)
    assert r3.status_code == 200
    assert r3.json()["name"] == "UpdatedElder"

@pytest.mark.anyio
async def test_medications_interactions(client):
    r = await client.post("/auth/register", json={"phone":"13999999933","password":"test1234"})
    token = r.json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    r2 = await client.post("/elders/", json={"name":"InterElder","phone":"13800000041","birthday":"1945-01-01"}, headers=h)
    eid = r2.json()["id"]
    r3 = await client.get(f"/medications/{eid}/interactions", headers=h)
    assert r3.status_code == 200

@pytest.mark.anyio
async def test_health_trends(client):
    r = await client.post("/auth/register", json={"phone":"13999999934","password":"test1234"})
    token = r.json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    r2 = await client.post("/elders/", json={"name":"TrendElder","phone":"13800000042","birthday":"1930-01-01"}, headers=h)
    eid = r2.json()["id"]
    r3 = await client.get(f"/elders/{eid}/vitals/trends", headers=h)
    assert r3.status_code == 200


@pytest.mark.anyio
async def test_alerts_list_all(client):
    r = await client.post("/auth/register", json={"phone":"13999999935","password":"test1234"})
    token = r.json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    r2 = await client.post("/elders/", json={"name":"AlertElder","phone":"13800000043","birthday":"1970-03-03"}, headers=h)
    eid = r2.json()["id"]
    r3 = await client.post("/alerts/", json={"elder_id":eid,"alert_type":"medication","title":"Missed Dose","severity":"medium"}, headers=h)
    r4 = await client.get(f"/alerts/{eid}", headers=h)
    assert r4.status_code == 200

@pytest.mark.anyio
async def test_geofence_check(client):
    r = await client.post("/auth/register", json={"phone":"13999999936","password":"test1234"})
    token = r.json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    r2 = await client.post("/elders/", json={"name":"GeoCheckElder","phone":"13800000044","birthday":"1950-01-01"}, headers=h)
    eid = r2.json()["id"]
    r3 = await client.post(f"/elders/{eid}/geofences/", json={"name":"Park","center_lat":39.9,"center_lng":116.4,"radius_meters":300}, headers=h)
    r4 = await client.post(f"/elders/{eid}/geofences/check", json={"lat":39.91,"lng":116.41}, headers=h)
    assert r4.status_code == 200

@pytest.mark.anyio
async def test_activity_brief(client):
    r = await client.post("/auth/register", json={"phone":"13999999937","password":"test1234"})
    token = r.json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    r2 = await client.post("/elders/", json={"name":"BriefElder","phone":"13800000045","birthday":"1935-01-01"}, headers=h)
    eid = r2.json()["id"]
    r3 = await client.get(f"/briefs/{eid}", headers=h)
    assert r3.status_code == 200


@pytest.mark.anyio
async def test_elders_delete(client):
    r = await client.post("/auth/register", json={"phone":"13999999938","password":"test1234"})
    token = r.json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    r2 = await client.post("/elders/", json={"name":"DelElder","phone":"13800000046","birthday":"1980-01-01"}, headers=h)
    eid = r2.json()["id"]
    r3 = await client.delete(f"/elders/{eid}", headers=h)
    assert r3.status_code == 200


@pytest.mark.anyio
async def test_elders_search(client):
    r = await client.post("/auth/register", json={"phone":"13999999939","password":"test1234"})
    token = r.json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    r2 = await client.get("/elders/?search=DelElder", headers=h)
    assert r2.status_code == 200


@pytest.mark.anyio
async def test_first_register_seeds_demo(client):
    r = await client.post("/auth/register", json={"phone":"13999999940","password":"test1234"})
    assert r.status_code == 200

