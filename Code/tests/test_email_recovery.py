import pytest
from app.api import recovery
from tests.conftest import login_client


@pytest.fixture
def outbox(monkeypatch):
    messages = []
    async def allow(*args):
        return True
    monkeypatch.setattr(recovery, "allow", allow)
    monkeypatch.setattr(recovery.mail, "RESET_PUBLIC_URL", "https://example.org")
    monkeypatch.setattr(recovery.mail, "SMTP_HOST", "smtp.example.org")
    monkeypatch.setattr(recovery.mail, "SMTP_FROM", "help@example.org")
    monkeypatch.setattr(recovery, "deliver", lambda address, token, minutes: messages.append(token))
    return messages


@pytest.mark.parametrize("key", ["active_email", "processor_email", "admin_email"])
async def test_reset_flow(client, seeded_users, outbox, key):
    email = seeded_users[key]
    old = {"email": email, "password": seeded_users["password"]}
    tokens = await login_client(client, old)
    assert (await client.post("/account/recovery/request", json={"email": email})).status_code == 202
    payload = {"token": outbox.pop(), "new_password": "New-test-only-123"}
    assert (await client.post("/account/recovery/reset", json=payload)).status_code == 200
    assert (await client.post("/account/recovery/reset", json=payload)).status_code == 400
    assert (await client.get("/api/v1/auth/me", headers={"Authorization": "Bearer " + tokens["access_token"]})).status_code == 401
    assert (await client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]})).status_code == 401
    assert (await client.post("/api/v1/auth/login", json=old)).status_code == 401
    await login_client(client, {"email": email, "password": payload["new_password"]})


async def test_unknown_email(client, outbox):
    assert (await client.post("/account/recovery/request", json={"email": "unknown@example.org"})).status_code == 202
    assert not outbox


async def test_pages(client):
    assert 'href="/account/recovery"' in (await client.get("/portal")).text
    page = await client.get("/account/recovery")
    assert page.status_code == 200 and 'id="reset-form"' in page.text


async def test_expired(client, seeded_users, outbox):
    import jwt
    await client.post("/account/recovery/request", json={"email":seeded_users["admin_email"]})
    secret = recovery.settings.SECRET_KEY.get_secret_value()
    claims = jwt.decode(outbox.pop(), secret, algorithms=["HS256"], audience=recovery.AUDIENCE)
    claims["exp"] = 1
    token = jwt.encode(claims, secret, algorithm="HS256")
    assert (await client.post("/account/recovery/reset", json={"token":token, "new_password":"new-pwd-for-test"})).status_code == 400
