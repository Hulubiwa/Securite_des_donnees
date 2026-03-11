"""
Construction canonique de J à partir du prix de l'or et de la date.
Protocole inchangé : h(J), XOR, G = t(h(D XOR h(J))).
"""
import re


def build_j_from_gold_date(date_str: str, gold_price: float) -> str:
    """
    J = "gold_price={prix}|date={YYYY-MM-DD}"
    Format stable pour h(J) reproductible à la vérification.
    """
    date_str = date_str.strip()
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", date_str):
        raise ValueError("date doit être au format YYYY-MM-DD")
    # Éviter les artefacts float (ex. 2874.3499999)
    if gold_price == int(gold_price):
        gp_str = str(int(gold_price))
    else:
        gp_str = format(float(gold_price), ".10f").rstrip("0").rstrip(".")
    return f"gold_price={gp_str}|date={date_str}"
