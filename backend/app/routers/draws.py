"""CRUD tirages : veille, jour J, révélation D."""
import json
import secrets
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException

from app.crypto import compute_g_from_d_and_j, h
from app.database import db_session, init_db
from app.j_builder import build_j_from_gold_date
from app.schemas import DrawPublic, JourJCommit, VeilleCreate

router = APIRouter(prefix="/draws", tags=["draws"])


def _row_to_public(row, include_secret: bool = False) -> DrawPublic:
    G = json.loads(row["G_json"]) if row["G_json"] else None
    D_hex = row["D_hex"] if (include_secret or row["status"] == "revealed") else None
    # draw_date / gold_price ajoutés par migration — peuvent être NULL
    keys = row.keys()
    draw_date = row["draw_date"] if "draw_date" in keys else None
    gold_price = row["gold_price"] if "gold_price" in keys else None

    return DrawPublic(
        id=row["id"],
        journal_label=row["journal_label"],
        R_hex=row["R_hex"],
        status=row["status"],
        created_at=row["created_at"],
        draw_date=draw_date,
        gold_price=gold_price,
        J=row["J"],
        G=G,
        D_hex=D_hex,
    )


@router.post("", response_model=DrawPublic)
def veille_create(body: VeilleCreate):
    """
    Étape 1 — Veille : génération sécurisée de D (256 bits),
    publication de R = h(D).
    """
    init_db()
    D = secrets.token_bytes(32)
    R = h(D)
    draw_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        conn.execute(
            """
            INSERT INTO draws (id, journal_label, R_hex, D_hex, J, G_json, status, created_at)
            VALUES (?, ?, ?, ?, NULL, NULL, 'committed', ?)
            """,
            (draw_id, body.journal_label, R.hex(), D.hex(), now),
        )
    return DrawPublic(
        id=draw_id,
        journal_label=body.journal_label,
        R_hex=R.hex(),
        status="committed",
        created_at=now,
    )


@router.get("", response_model=list[DrawPublic])
def list_draws():
    init_db()
    with db_session() as conn:
        rows = conn.execute(
            "SELECT * FROM draws ORDER BY created_at DESC"
        ).fetchall()
    return [_row_to_public(r) for r in rows]


@router.get("/{draw_id}", response_model=DrawPublic)
def get_draw(draw_id: str):
    init_db()
    with db_session() as conn:
        row = conn.execute("SELECT * FROM draws WHERE id = ?", (draw_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Tirage introuvable")
    return _row_to_public(row, include_secret=False)


@router.post("/{draw_id}/jour-j", response_model=DrawPublic)
def jour_j_commit(draw_id: str, body: JourJCommit):
    """
    Étape 2 — Jour J : date + prix de l'or (USD).
    J = "gold_price={prix}|date={date}" construit côté serveur.
    G = t(h(D XOR h(J))).
    """
    init_db()
    try:
        J = build_j_from_gold_date(body.date, body.gold_price)
    except ValueError as e:
        raise HTTPException(400, str(e))
    with db_session() as conn:
        row = conn.execute("SELECT * FROM draws WHERE id = ?", (draw_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Tirage introuvable")
        if row["status"] != "committed":
            raise HTTPException(400, "Tirage déjà clôturé ou déjà tiré")
        D = bytes.fromhex(row["D_hex"])
        G = compute_g_from_d_and_j(D, J)
        conn.execute(
            """
            UPDATE draws SET J = ?, G_json = ?, status = 'drawn',
                draw_date = ?, gold_price = ?
            WHERE id = ?
            """,
            (J, json.dumps(G), body.date.strip(), float(body.gold_price), draw_id),
        )
        row = conn.execute("SELECT * FROM draws WHERE id = ?", (draw_id,)).fetchone()
    return _row_to_public(row, include_secret=False)


@router.post("/{draw_id}/reveal", response_model=DrawPublic)
def reveal_d(draw_id: str):
    """
    Étape 3 — Après tirage : publication de D (D_hex) pour vérification publique.
    """
    init_db()
    with db_session() as conn:
        row = conn.execute("SELECT * FROM draws WHERE id = ?", (draw_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Tirage introuvable")
        if row["status"] != "drawn":
            raise HTTPException(400, "Le tirage doit être effectué (jour J) avant révélation")
        conn.execute("UPDATE draws SET status = 'revealed' WHERE id = ?", (draw_id,))
        row = conn.execute("SELECT * FROM draws WHERE id = ?", (draw_id,)).fetchone()
    return _row_to_public(row, include_secret=True)
