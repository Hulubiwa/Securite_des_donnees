"""Tests minimaux — cohérence h, t, XOR et vérification."""
import secrets

from app.crypto import h, t, xor_bits, compute_g_from_d_and_j, verify_draw


def test_h_deterministic():
    assert h("hello") == h("hello")
    assert h("hello") != h("hello!")


def test_t_deterministic():
    digest = h("seed")
    assert t(digest) == t(digest)
    assert len(t(digest)) == 6
    assert all(1 <= n <= 49 for n in t(digest))


def test_xor_and_g_pipeline():
    D = secrets.token_bytes(32)
    J = "Une du journal — test"
    G = compute_g_from_d_and_j(D, J)
    R_hex = h(D).hex()
    D_hex = D.hex()
    r = verify_draw(R_hex, D_hex, J, G)
    assert r["valid"] is True
    assert r["h_D_equals_R"] is True
    assert r["g_matches"] is True


def test_verify_fails_if_d_tampered():
    D = secrets.token_bytes(32)
    J = "Journal"
    G = compute_g_from_d_and_j(D, J)
    R_hex = h(D).hex()
    D_bad = (int.from_bytes(D, "big") ^ 1).to_bytes(32, "big").hex()
    r = verify_draw(R_hex, D_bad, J, G)
    assert r["valid"] is False
