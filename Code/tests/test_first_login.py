import pytest
from tests.conftest import login_client

LOGIN = "/api/v1/auth/login"
CHANGE = "/account/first-login"


@pytest.mark.parametrize("role", ["requester_role_id", "processor_role_id", "admin_role_id"])
async def test_first_login(client, admin_credentials, seeded_users, role):
    admin = await login_client(client, admin_credentials)
    headers = {"Authorization": "Bearer " + admin["access_token"]}
    creds = {"email": "first@example.com", "password": "Temp-Pass-123"}
    res = await client.post("/api/v1/admin/users", headers=headers, json={
        **creds, "full_name": "First Login", "role_ids": [seeded_users[role]],
        "department_id": seeded_users["department_id"],
    })
    assert res.status_code == 201, res.text
    res = await client.post(LOGIN, json=creds)
    assert res.status_code == 403 and res.json()["code"] == "FIRST_PASSWORD_REQUIRED"
    proof = res.headers["X-First-Login"]
    assert (await client.get("/api/v1/auth/me", headers={"Authorization": "Bearer " + proof})).status_code == 401
    body = {"challenge": proof, "new_password": creds["password"]}
    assert (await client.post(CHANGE, json=body)).status_code == 422
    body["new_password"] = "Personal-Pass-123"
    assert (await client.post(CHANGE, json=body)).status_code == 200
    assert (await client.post(CHANGE, json=body)).status_code == 401
    assert (await client.post(LOGIN, json=creds)).status_code == 401
    await login_client(client, {**creds, "password": body["new_password"]})


async def test_admin_issues_temp_to_existing_account(client, credentials, admin_credentials, seeded_users):
    old = await login_client(client, credentials)
    admin = await login_client(client, admin_credentials)
    res = await client.post(f"/api/v1/admin/users/{seeded_users['active_user_id']}/reset-password",
                            headers={"Authorization": "Bearer " + admin["access_token"]},
                            json={"new_password": "Temporary-Pass-2"})
    assert res.is_success, res.text
    assert (await client.get("/api/v1/auth/me", headers={"Authorization":"Bearer "+old["access_token"]})).status_code == 401
    assert (await client.post(LOGIN, json={**credentials,"password":"Temporary-Pass-2"})).status_code == 403


async def test_email_recovery_completes_first_login(client, seeded_users, session_factory):
    recovery = pytest.importorskip("app.api.recovery")
    from app.models.user import User
    async with session_factory() as db:
        user = await db.get(User, seeded_users["active_user_id"])
        user.must_change_password = True
        token = recovery.issue(user)
        await db.commit()
    data = {"token": token, "new_password": seeded_users["password"]}
    assert (await client.post("/account/recovery/reset", json=data)).status_code == 422
    data["new_password"] = "Personal-from-email-123"
    assert (await client.post("/account/recovery/reset", json=data)).is_success
    await login_client(client, {"email": seeded_users["active_email"], "password": data["new_password"]})
