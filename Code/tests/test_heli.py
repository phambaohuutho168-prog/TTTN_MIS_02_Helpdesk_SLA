import json
from types import SimpleNamespace

import pytest

from app.api.v1.routes import heli as heli_route
from app.core.config import settings
from app.models.comment import Comment
from app.models.ticket import Ticket
from app.models.ticket_assignment import TicketAssignment
from app.models.ticket_status import TicketStatus
from tests.conftest import login_client


class FakeRedis:
    def __init__(self, count: int = 1) -> None:
        self.count = count

    async def eval(self, *_args, **_kwargs) -> int:
        return self.count


class FakeHTTPResponse:
    def __init__(self, status_code: int, payload: dict) -> None:
        self.status_code = status_code
        self._payload = payload

    def json(self) -> dict:
        return self._payload


def _gemini_json_client(body_dict: dict, capture: list[dict] | None = None):
    class FakeAsyncClient:
        def __init__(self, *args, **kwargs) -> None:
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb) -> None:
            return None

        async def post(self, url: str, headers: dict, json: dict):
            if capture is not None:
                capture.append({"url": url, "headers": headers, "json": json})
            return FakeHTTPResponse(
                200,
                {
                    "candidates": [
                        {
                            "content": {
                                "parts": [
                                    {"text": __import__("json").dumps(body_dict, ensure_ascii=False)}
                                ]
                            }
                        }
                    ]
                },
            )

    return FakeAsyncClient


@pytest.fixture
def heli_env(monkeypatch):
    monkeypatch.setattr(settings, "HELI_API_KEY", type(settings.HELI_API_KEY)("test-heli-key"))
    monkeypatch.setattr(settings, "HELI_MODEL", "gemini-2.5-flash")
    monkeypatch.setattr(heli_route, "redis_client", FakeRedis(1))


async def _seed_ticket_with_comment(session_factory, seeded_users):
    async with session_factory() as session:
        in_progress = TicketStatus(
            status_code="IN_PROGRESS",
            status_name="Đang xử lý",
            is_terminal=False,
            description="Đang xử lý",
        )
        session.add(in_progress)
        await session.flush()

        ticket = Ticket(
            ticket_code="TK-HELI-001",
            requester_id=seeded_users["active_user_id"],
            category_id=seeded_users["active_category_id"],
            priority_id=seeded_users["active_priority_id"],
            current_status_code="IN_PROGRESS",
            title="Lỗi đường truyền mạng phòng F&B",
            description="Không thể kết nối mạng nội bộ tại khu vực F&B từ 8h sáng.",
        )
        session.add(ticket)
        await session.flush()

        assignment = TicketAssignment(
            ticket_id=ticket.ticket_id,
            assignee_id=seeded_users["processor_user_id"],
            assigned_by=seeded_users["admin_user_id"],
            is_current=True,
            reason="Phân công ban đầu",
        )
        session.add(assignment)
        session.add_all(
            [
                Comment(
                    ticket_id=ticket.ticket_id,
                    author_id=seeded_users["active_user_id"],
                    content="Tôi đã thử khởi động lại switch nhưng vẫn lỗi.",
                    visibility="PUBLIC",
                    comment_type="REPLY",
                ),
                Comment(
                    ticket_id=ticket.ticket_id,
                    author_id=seeded_users["processor_user_id"],
                    content="GHI CHÚ NỘI BỘ BÍ MẬT: kiểm tra port 24.",
                    visibility="INTERNAL",
                    comment_type="SYSTEM_NOTE",
                ),
            ]
        )
        await session.commit()
        return ticket.ticket_id


async def test_heli_classify_ticket_and_rbac(
    client,
    seeded_users,
    credentials,
    processor_credentials,
    heli_env,
    monkeypatch,
):
    captured: list[dict] = []
    monkeypatch.setattr(
        heli_route.httpx,
        "AsyncClient",
        _gemini_json_client(
            {
                "category_id": seeded_users["active_category_id"],
                "priority_id": seeded_users["active_priority_id"],
                "reason": "Sự cố phần mềm nghiệp vụ.",
                "missing_info": "Thiếu thông báo lỗi cụ thể.",
            },
            capture=captured,
        ),
    )

    requester = await login_client(client, credentials)
    response = await client.post(
        "/api/v1/heli/classify-ticket",
        headers={"Authorization": f"Bearer {requester['access_token']}"},
        json={
            "title": "Lỗi đăng nhập ứng dụng",
            "description": "Không thể đăng nhập vào hệ thống bán hàng từ sáng nay.",
        },
    )
    assert response.status_code == 200, response.text
    data = response.json()["data"]
    assert data["category_id"] == seeded_users["active_category_id"]
    assert data["priority_id"] == seeded_users["active_priority_id"]
    assert captured[0]["headers"]["x-goog-api-key"] == "test-heli-key"

    processor = await login_client(client, processor_credentials)
    forbidden = await client.post(
        "/api/v1/heli/classify-ticket",
        headers={"Authorization": f"Bearer {processor['access_token']}"},
        json={
            "title": "Lỗi đăng nhập ứng dụng",
            "description": "Không thể đăng nhập vào hệ thống bán hàng từ sáng nay.",
        },
    )
    assert forbidden.status_code == 403


async def test_heli_suggest_assignment_admin_only_and_validates_assignee(
    client,
    session_factory,
    seeded_users,
    credentials,
    admin_credentials,
    processor_credentials,
    heli_env,
    monkeypatch,
):
    ticket_id = await _seed_ticket_with_comment(session_factory, seeded_users)

    monkeypatch.setattr(
        heli_route.httpx,
        "AsyncClient",
        _gemini_json_client(
            {
                "assignee_id": seeded_users["processor_user_id"],
                "reason": "Nhân sự thuộc bộ phận CNTT và có tải xử lý phù hợp.",
                "workload_note": "Đang phụ trách 1 ticket mở.",
            }
        ),
    )

    admin = await login_client(client, admin_credentials)
    res = await client.post(
        f"/api/v1/heli/tickets/{ticket_id}/suggest-assignment",
        headers={"Authorization": f"Bearer {admin['access_token']}"},
    )
    assert res.status_code == 200, res.text
    data = res.json()["data"]
    assert data["assignee_id"] == seeded_users["processor_user_id"]
    assert data["assignee_email"] == seeded_users["processor_email"]
    assert data["open_tickets"] == 1

    requester = await login_client(client, credentials)
    req_forbidden = await client.post(
        f"/api/v1/heli/tickets/{ticket_id}/suggest-assignment",
        headers={"Authorization": f"Bearer {requester['access_token']}"},
    )
    assert req_forbidden.status_code == 403

    processor = await login_client(client, processor_credentials)
    proc_forbidden = await client.post(
        f"/api/v1/heli/tickets/{ticket_id}/suggest-assignment",
        headers={"Authorization": f"Bearer {processor['access_token']}"},
    )
    assert proc_forbidden.status_code == 403

    monkeypatch.setattr(
        heli_route.httpx,
        "AsyncClient",
        _gemini_json_client({"assignee_id": 999999, "reason": "Không hợp lệ"}),
    )
    invalid_ai = await client.post(
        f"/api/v1/heli/tickets/{ticket_id}/suggest-assignment",
        headers={"Authorization": f"Bearer {admin['access_token']}"},
    )
    assert invalid_ai.status_code == 503
    assert invalid_ai.json()["code"] == "AI_INVALID_SUGGESTION"


async def test_heli_suggest_reply_hides_internal_comments_from_requester(
    client,
    session_factory,
    seeded_users,
    credentials,
    processor_credentials,
    heli_env,
    monkeypatch,
):
    ticket_id = await _seed_ticket_with_comment(session_factory, seeded_users)

    captured_req: list[dict] = []
    monkeypatch.setattr(
        heli_route.httpx,
        "AsyncClient",
        _gemini_json_client(
            {
                "reply": "Em đã kiểm tra đèn nguồn modem vẫn sáng bình thường ạ.",
                "missing_info": "",
            },
            capture=captured_req,
        ),
    )
    requester = await login_client(client, credentials)
    req_res = await client.post(
        f"/api/v1/heli/tickets/{ticket_id}/suggest-reply",
        headers={"Authorization": f"Bearer {requester['access_token']}"},
        json={"draft": "đèn nguồn vẫn sáng", "visibility": "INTERNAL"},
    )
    assert req_res.status_code == 200, req_res.text
    sent_payload = captured_req[0]["json"]["contents"][0]["parts"][0]["text"]
    assert "GHI CHÚ NỘI BỘ BÍ MẬT" not in sent_payload
    assert json.loads(sent_payload)["target_visibility"] == "PUBLIC"

    captured_proc: list[dict] = []
    monkeypatch.setattr(
        heli_route.httpx,
        "AsyncClient",
        _gemini_json_client(
            {
                "reply": "Bộ phận IT đã tiếp nhận và đang kiểm tra switch khu vực F&B.",
                "missing_info": "Vui lòng cho biết số phòng hoặc vị trí quầy cụ thể.",
            },
            capture=captured_proc,
        ),
    )
    processor = await login_client(client, processor_credentials)
    proc_res = await client.post(
        f"/api/v1/heli/tickets/{ticket_id}/suggest-reply",
        headers={"Authorization": f"Bearer {processor['access_token']}"},
        json={"draft": "", "visibility": "PUBLIC"},
    )
    assert proc_res.status_code == 200, proc_res.text
    assert "Bộ phận IT" in proc_res.json()["data"]["reply"]
    assert "GHI CHÚ NỘI BỘ BÍ MẬT" in captured_proc[0]["json"]["contents"][0]["parts"][0]["text"]


async def test_heli_suggest_knowledge_and_dashboard_insights(
    client,
    seeded_users,
    credentials,
    admin_credentials,
    heli_env,
    monkeypatch,
):
    monkeypatch.setattr(
        heli_route.httpx,
        "AsyncClient",
        _gemini_json_client(
            {
                "category_id": seeded_users["active_category_id"],
                "summary": "Hướng dẫn xử lý lỗi không đăng nhập được phần mềm.",
                "content": "1. Triệu chứng\nKhông đăng nhập được.\n2. Cách xử lý\nKiểm tra mạng và liên hệ IT.",
            }
        ),
    )

    requester = await login_client(client, credentials)
    kb_forbidden = await client.post(
        "/api/v1/heli/suggest-knowledge",
        headers={"Authorization": f"Bearer {requester['access_token']}"},
        json={"title": "Khắc phục lỗi đăng nhập"},
    )
    assert kb_forbidden.status_code == 403

    admin = await login_client(client, admin_credentials)
    kb_res = await client.post(
        "/api/v1/heli/suggest-knowledge",
        headers={"Authorization": f"Bearer {admin['access_token']}"},
        json={"title": "Khắc phục lỗi đăng nhập", "draft_content": "Kiểm tra mật khẩu"},
    )
    assert kb_res.status_code == 200, kb_res.text
    assert kb_res.json()["data"]["category_id"] == seeded_users["active_category_id"]
    assert "Triệu chứng" in kb_res.json()["data"]["content"]

    monkeypatch.setattr(
        heli_route.httpx,
        "AsyncClient",
        _gemini_json_client(
            {
                "summary": "Hệ thống có 0 ticket trong kỳ lọc.",
                "risks": ["Chưa ghi nhận ticket quá hạn SLA."],
                "recommendations": ["Tiếp tục theo dõi định kỳ."],
            }
        ),
    )
    dash_res = await client.post(
        "/api/v1/heli/dashboard-insights?from=2026-11-01T00:00:00Z&to=2026-11-30T23:59:59Z",
        headers={"Authorization": f"Bearer {admin['access_token']}"},
    )
    assert dash_res.status_code == 200, dash_res.text
    dash_data = dash_res.json()["data"]
    assert "0 ticket" in dash_data["summary"]
    assert "quá hạn SLA" in dash_data["risks"]

    dash_forbidden = await client.post(
        "/api/v1/heli/dashboard-insights?from=2026-11-01T00:00:00Z&to=2026-11-30T23:59:59Z",
        headers={"Authorization": f"Bearer {requester['access_token']}"},
    )
    assert dash_forbidden.status_code == 403


async def test_heli_rate_limit_and_missing_key(
    client,
    credentials,
    monkeypatch,
):
    requester = await login_client(client, credentials)
    monkeypatch.setattr(settings, "HELI_API_KEY", type(settings.HELI_API_KEY)(""))
    no_key = await client.post(
        "/api/v1/heli/classify-ticket",
        headers={"Authorization": f"Bearer {requester['access_token']}"},
        json={"title": "Lỗi máy in văn phòng", "description": "Không thể in tài liệu từ máy tính."},
    )
    assert no_key.status_code == 503
    assert no_key.json()["code"] == "HELI_NOT_CONFIGURED"

    monkeypatch.setattr(settings, "HELI_API_KEY", type(settings.HELI_API_KEY)("test-heli-key"))
    monkeypatch.setattr(heli_route, "redis_client", FakeRedis(9))
    limited = await client.post(
        "/api/v1/heli/classify-ticket",
        headers={"Authorization": f"Bearer {requester['access_token']}"},
        json={"title": "Lỗi máy in văn phòng", "description": "Không thể in tài liệu từ máy tính."},
    )
    assert limited.status_code == 429
    assert limited.json()["code"] == "HELI_RATE_LIMIT"


async def test_heli_ui_controls_and_safe_dom_scripts(client):
    portal_html = (await client.get("/portal")).text
    admin_html = (await client.get("/admin")).text
    dashboard_html = (await client.get("/dashboard")).text

    for eid in (
        "ticket-ai-classify-btn",
        "ticket-ai-solution-btn",
        "ticket-ai-assign-btn",
        "ticket-ai-assign-result",
        "ticket-ai-reply-btn",
        "ticket-ai-reply-result",
        "kb-ai-suggest-btn",
        "kb-ai-suggest-result",
    ):
        assert f'id="{eid}"' in portal_html

    assert 'id="kb-ai-suggest-btn"' in admin_html
    assert 'id="kb-ai-suggest-result"' in admin_html
    assert 'id="heli-dashboard-insights-btn"' in dashboard_html
    assert 'id="heli-dashboard-insights"' in dashboard_html

    for asset in (
        "/static/portal-tickets.js",
        "/static/knowledge.js",
        "/static/dashboard.js",
        "/static/heli.css",
    ):
        res = await client.get(asset)
        assert res.status_code == 200
        if asset.endswith(".js"):
            assert "innerHTML" not in res.text
            assert "localStorage" not in res.text
