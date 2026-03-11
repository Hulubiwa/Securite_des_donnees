"""Tests API — flux veille / jour J (or+date) / reveal / verify."""
import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_health():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get("/api/health")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_veille_jour_j_reveal_verify():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/api/draws",
            json={"journal_label": "Loto or — février 2026"},
        )
        assert r.status_code == 200
        draw = r.json()
        assert draw["R_hex"] and len(draw["R_hex"]) == 64
        assert draw["D_hex"] is None
        draw_id = draw["id"]

        r2 = await client.post(
            f"/api/draws/{draw_id}/jour-j",
            json={"date": "2026-02-13", "gold_price": 2874.35},
        )
        assert r2.status_code == 200
        drawn = r2.json()
        assert drawn["G"] is not None and len(drawn["G"]) == 6
        assert drawn["D_hex"] is None
        assert drawn["J"] == "gold_price=2874.35|date=2026-02-13"
        assert drawn["draw_date"] == "2026-02-13"
        assert abs(drawn["gold_price"] - 2874.35) < 1e-6

        r3 = await client.post(f"/api/draws/{draw_id}/reveal")
        assert r3.status_code == 200
        revealed = r3.json()
        assert revealed["D_hex"] is not None

        # Vérification avec J explicite
        r4 = await client.post(
            "/api/verify",
            json={
                "R_hex": revealed["R_hex"],
                "D_hex": revealed["D_hex"],
                "J": revealed["J"],
                "G": revealed["G"],
            },
        )
        assert r4.status_code == 200
        assert r4.json()["valid"] is True

        # Vérification avec date + gold_price uniquement
        r5 = await client.post(
            "/api/verify",
            json={
                "R_hex": revealed["R_hex"],
                "D_hex": revealed["D_hex"],
                "date": "2026-02-13",
                "gold_price": 2874.35,
                "G": revealed["G"],
            },
        )
        assert r5.status_code == 200
        assert r5.json()["valid"] is True
        assert r5.json()["J_used"] == "gold_price=2874.35|date=2026-02-13"
