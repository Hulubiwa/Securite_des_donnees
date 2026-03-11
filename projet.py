"""
Script de référence — logique alignée avec backend/app/crypto.py.
Pour la démo : utiliser docker compose + interface Angular.
"""
import hashlib
import random
import secrets


def h(data):
    if isinstance(data, str):
        data = data.encode()
    return hashlib.sha256(data).digest()


def t(hash_bits, nb_numeros=6, total_boules=49):
    random.seed(hash_bits)
    return sorted(random.sample(range(1, total_boules + 1), nb_numeros))


def xor_bits(b1, b2):
    return bytes(a ^ b for a, b in zip(b1, b2))


if __name__ == "__main__":
    # 256 bits sécurisés (comme le backend)
    D = secrets.token_bytes(32)
    R = h(D)
    print("--- Veille ---")
    print("R =", R.hex())

    J = "Le Monde - Edition du 13 Fevrier 2026 - Titre: L'IA révolutionne le loto"
    h_J = h(J)
    X = h(xor_bits(D, h_J))
    G = t(X)
    print("--- Jour J ---")
    print("J =", repr(J))
    print("G =", G)

    print("--- Vérification ---")
    print("h(D)==R", h(D) == R)
    print("t(h(D XOR h(J)))==G", t(h(xor_bits(D, h(J)))) == G)
