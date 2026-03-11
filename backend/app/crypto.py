"""
Fonctions cryptographiques du protocole loto vérifiable.
Alignées sur projet.py : h (SHA-256), t (grille déterministe), XOR.
"""
import hashlib
import random
from typing import List


def h(data: bytes | str) -> bytes:
    """Hachage public h — SHA-256, 256 bits."""
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha256(data).digest()


def t(hash_bits: bytes, nb_numeros: int = 6, total_boules: int = 49) -> List[int]:
    """
    Fonction publique t : associe une grille de loto à une empreinte,
    de manière déterministe et bien répartie.
    """
    random.seed(hash_bits)
    grille = sorted(random.sample(range(1, total_boules + 1), nb_numeros))
    return grille


def xor_bits(b1: bytes, b2: bytes) -> bytes:
    """XOR octet à octet (D et h(J) sont des digest SHA-256, 32 octets)."""
    return bytes(a ^ b for a, b in zip(b1, b2))


def compute_g_from_d_and_j(D: bytes, J: str) -> List[int]:
    """G = t(h(D XOR h(J))) — jour J."""
    h_J = h(J)
    X = h(xor_bits(D, h_J))
    return t(X)


def verify_draw(R_hex: str, D_hex: str, J: str, G: List[int]) -> dict:
    """
    Vérification publique indépendante : uniquement R, D, J, G.
    Retourne un dict avec checks booléens et détails.
    """
    R = bytes.fromhex(R_hex)
    D = bytes.fromhex(D_hex)
    if len(D) != 32:
        return {
            "valid": False,
            "h_D_equals_R": False,
            "g_matches": False,
            "error": "D doit faire 32 octets (256 bits)",
        }
    h_D = h(D)
    check_R = h_D == R
    G_recomputed = compute_g_from_d_and_j(D, J)
    check_G = G_recomputed == sorted(G)
    return {
        "valid": check_R and check_G,
        "h_D_equals_R": check_R,
        "g_matches": check_G,
        "R_hex_computed": h_D.hex(),
        "G_recomputed": G_recomputed,
    }
