import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app

@pytest.mark.anyio
async def test_endpoints_create_and_read():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        # Create
        resp = await client.post("/users", json={"email": "t@x.com", "name": "T"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["id"] == 1
        assert data["email"] == "t@x.com"

        # Read
        resp2 = await client.get(f"/users/{data['id']}")
        assert resp2.status_code == 200
        read_data = resp2.json()
        assert read_data == data

        # List
        resp3 = await client.get("/users?skip=0&limit=10")
        assert resp3.status_code == 200
        lst = resp3.json()
        assert isinstance(lst, list) and len(lst) >= 1
