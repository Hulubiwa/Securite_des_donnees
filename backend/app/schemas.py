"""Schémas Pydantic — API REST."""
from typing import List, Optional
from pydantic import BaseModel, Field, model_validator

from app.j_builder import build_j_from_gold_date


class VeilleCreate(BaseModel):
    """Veille : libellé public (ex. session / loto du jour)."""
    journal_label: str = Field(..., min_length=1, description="Ex: Loto session février 2026")


class DrawPublic(BaseModel):
    id: str
    journal_label: str
    R_hex: str
    status: str
    created_at: str
    draw_date: Optional[str] = None
    gold_price: Optional[float] = None
    J: Optional[str] = None
    G: Optional[List[int]] = None
    D_hex: Optional[str] = None


class JourJCommit(BaseModel):
    """Jour J : date + prix de l'or (USD) — J construit côté serveur."""
    date: str = Field(..., min_length=10, max_length=10, description="YYYY-MM-DD")
    gold_price: float = Field(..., gt=0, description="Prix spot or en USD")


class VerifyRequest(BaseModel):
    """
    Vérification indépendante.
    Soit J explicite, soit date + gold_price (reconstruction canonique de J).
    """
    R_hex: str
    D_hex: str
    G: List[int] = Field(..., min_length=6, max_length=6)
    J: Optional[str] = None
    date: Optional[str] = None
    gold_price: Optional[float] = None

    @model_validator(mode="after")
    def j_or_gold(self):
        if self.J and self.J.strip():
            return self
        if self.date and self.gold_price is not None:
            return self
        raise ValueError("Fournir soit J, soit date + gold_price")


def resolve_j_for_verify(body: "VerifyRequest") -> str:
    if body.J and body.J.strip():
        return body.J.strip()
    return build_j_from_gold_date(body.date.strip(), body.gold_price)


class VerifyResponse(BaseModel):
    valid: bool
    h_D_equals_R: bool
    g_matches: bool
    R_hex_computed: Optional[str] = None
    G_recomputed: Optional[List[int]] = None
    error: Optional[str] = None
    J_used: Optional[str] = None  # pour audit : chaîne effectivement hachée
