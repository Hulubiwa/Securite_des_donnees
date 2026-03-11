# Décisions techniques — Loto vérifiable

## Backend FastAPI

- **Pourquoi FastAPI** : schémas Pydantic, OpenAPI auto, async possible, léger pour une démo académique.
- **Persistance SQLite** : un fichier, pas de service externe, suffisant pour lister les tirages et rejouer le flux en cours.
- **`D` jamais renvoyé avant `reveal`** : évite de casser le modèle d’engagement avant publication volontaire ; après révélation, `GET` / réponse inclut `D_hex` pour copier dans `/api/verify`.

## Cryptographie alignée sur `projet.py`

- **`h`** : SHA-256 sur bytes ou UTF-8 ; digest 32 octets.
- **`t`** : `random.seed(hash_bytes)` puis `random.sample(1..49, 6)` trié — **doit rester identique** partout pour que la vérification soit reproductible.
- **XOR** : `D` et `h(J)` sont tous deux 32 octets ; XOR octet à octet puis `h` sur le résultat.

## Génération de `D`

- **`secrets.token_bytes(32)`** à la place de `random.getrandbits` : meilleure source d’aléa cryptographique pour un engagement.

## Source publique J : prix de l’or + date

- **Ancienne variante** : `J` = texte libre (une de journal) — sensible aux erreurs de saisie.
- **Variante actuelle** : `J` est **construit côté serveur** :  
  `J = "gold_price={usd}|date={YYYY-MM-DD}"`  
  Stockage en base de `draw_date`, `gold_price` et de `J` (audit).  
- **Intérêt** : donnée vérifiable sur des sites publics, format court, démo pédagogique simple.  
- **`app/j_builder.py`** : format canonique (évite le bruit float) pour que la vérification recalcule le même `h(J)`.

## Vérification indépendante

- **Endpoint `POST /api/verify`** sans base : `R_hex`, `D_hex`, `G` + soit **`J`** explicite, soit **`date`** + **`gold_price`** (reconstruction de `J`).  
- Réponse peut inclure **`J_used`** pour contrôle visuel.

## Frontend Angular

- **Standalone + signals** : structure simple, un seul écran démontrable (veille → jour J → reveal → verify).
- **Proxy nginx en Docker** : le navigateur appelle `/api` sur le même origin (port 8080) ; nginx reverse-proxy vers `backend:8000`.

## Tkinter

- **`inteface.py`** conservé comme archive ; l’interface finale est web (Angular + nginx).

## Docker

- **Backend** : image Python slim, volume `/app/data` pour SQLite.
- **Frontend** : build Node 22 puis nginx pour servir le SPA et proxy API.

## Tests

- **Tests crypto** : déterminisme de `h`/`t`, pipeline complet, cas falsifié.
- **Tests API** : flux E2E en mémoire via `LOTO_DB_PATH` pointant vers un fichier temporaire.
