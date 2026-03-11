"""Vérification publique sans état — R, D, J (ou date+gold_price), G."""
from fastapi import APIRouter

from app.crypto import verify_draw
from app.schemas import VerifyRequest, VerifyResponse, resolve_j_for_verify

router = APIRouter(prefix="/verify", tags=["verify"])


@router.post("", response_model=VerifyResponse)
def verify_independent(body: VerifyRequest):
    """
    Vérifie h(D)==R et t(h(D XOR h(J)))==G.
    J peut être fourni en clair ou reconstruit via date + gold_price (même canonique que jour-j).
    """
    try:
        J = resolve_j_for_verify(body)
        result = verify_draw(body.R_hex, body.D_hex, J, body.G)
    except ValueError as e:
        return VerifyResponse(
            valid=False,
            h_D_equals_R=False,
            g_matches=False,
            error=str(e),
        )
    return VerifyResponse(
        valid=result["valid"],
        h_D_equals_R=result["h_D_equals_R"],
        g_matches=result["g_matches"],
        R_hex_computed=result.get("R_hex_computed"),
        G_recomputed=result.get("G_recomputed"),
        error=result.get("error"),
        J_used=J,
    )
