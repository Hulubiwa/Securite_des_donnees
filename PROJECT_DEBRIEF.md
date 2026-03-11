# PROJECT_DEBRIEF.md

Documentation détaillée du projet **Loto vérifiable** — basée sur l’implémentation actuelle du dépôt (backend FastAPI, frontend Angular, Docker).

---

# 1. Objectif du projet

## But

Le projet implémente un **protocole de tirage de loto vérifiable** fondé sur des **fonctions de hachage** et un **engagement** sur un secret avant qu’une **donnée publique imprévisible** ne soit fixée le jour J. La source d’aléa retenue est le **prix de l’or en USD à une date donnée** : facile à recouper (cours publics), peu manipulable par l’organisateur seul, et simple à saisir en démo. La chaîne **`J`** n’est plus une une de journal mais une chaîne **canonique** dérivée de cette date et de ce prix ; le reste du protocole (`h(J)`, XOR, `G = t(h(D ⊕ h(J)))`) est **inchangé**.

## Principe du protocole (tel qu’implémenté)

1. **Génération d’un secret `D`**  
   L’organisateur tire un secret de **256 bits** (32 octets), gardé confidentiel au début.

2. **Publication de `R = h(D)`**  
   Avant le jour du tirage, seule l’empreinte **R** est publiée. Toute modification ultérieure de `D` changerait `h(D)` et serait détectable.

3. **Fixation de la donnée publique et construction de `J`**  
   Le jour J, on fixe une **date** (ex. `2026-02-13`) et le **prix de l’or en USD** (ex. `2874.35`). Le serveur construit une chaîne unique :  
   **`J = "gold_price=2874.35|date=2026-02-13"`**  
   Toute variation de format ou de valeur change `h(J)` et donc `G` — d’où l’importance de la **forme canonique** (voir `app/j_builder.py`).

4. **Calcul `G = t(h(D ⊕ h(J)))`**  
   - `h(J)` est un digest de 32 octets (SHA-256).  
   - `D` et `h(J)` sont XOR bit à bit (octet à octet).  
   - On hache le résultat : `X = h(D ⊕ h(J))`.  
   - La fonction **`t`** transforme ce digest en une **grille de 6 numéros** dans `[1..49]`, de façon **déterministe**.

5. **Révélation de `D` et de `G`**  
   Après le tirage, l’organisateur publie **`D`** (en hexadécimal) et la grille **`G`** est déjà connue. Le public peut recalculer `G` à partir de `D` et `J`.

6. **Vérification publique**  
   Quiconque vérifie :  
   - **`h(D) == R`** → le `D` révélé est bien celui engagé en veille ;  
   - **`t(h(D ⊕ h(J))) == G`** → la grille annoncée correspond au protocole, sans triche sur `D` ou `J`.

---

# 2. Architecture générale du projet

## Vue d’ensemble

| Couche | Technologie | Rôle |
|--------|-------------|------|
| **Frontend** | Angular (standalone, signals) | Interface de démonstration : création tirage, jour J, révélation, vérification manuelle |
| **Backend** | FastAPI (Python 3.12) | API REST, persistance SQLite, exécution du protocole et vérification sans état |
| **Docker** | `docker-compose` | Deux services : `backend` (uvicorn) + `frontend` (nginx + build Angular) |
| **Communication API** | HTTP JSON | Préfixe **`/api`** ; en Docker, nginx du frontend **proxy** `/api/` vers le conteneur backend |

## Schéma texte

```
Utilisateur (navigateur)
        ↓
Frontend Angular (nginx :8080)
        ↓  requêtes HTTP vers /api/...
        ↓  (proxy nginx → backend:8000)
API FastAPI (uvicorn)
        ↓
Routers draws + verify
        ↓
app/crypto.py (h, t, xor_bits, compute_g_from_d_and_j, verify_draw)
        ↓
SQLite (table draws) — persistance des tirages
```

## Pourquoi cette architecture

- **Séparation frontend / backend** : la logique cryptographique et la persistance restent côté serveur ; le frontend orchestre le scénario de démo.
- **FastAPI** : schémas Pydantic, documentation OpenAPI automatique (`/docs`), adapté à un projet académique clair et testable.
- **Angular + nginx** : SPA démontrable, même origine pour l’API via reverse proxy (pas de CORS à configurer côté navigateur en production Docker).
- **Docker** : reproductibilité pour la soutenance (`docker compose up --build`).

---

# 3. Structure du projet

## Arborescence réelle

```
Securite/
├── docker-compose.yml          # Orchestration backend + frontend + volume SQLite
├── README.md
├── DECISIONS_TECHNIQUES.md
├── PROJECT_DEBRIEF.md          # Ce document
├── projet.py                   # Script de référence (h, t, XOR, secrets) — hors API
├── inteface.py                 # Déprécié (Tkinter) — lève une erreur explicite
│
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── pytest.ini
│   ├── app/
│   │   ├── main.py             # Point d’entrée FastAPI, CORS, montage des routers
│   │   ├── crypto.py           # h, t, xor_bits, compute_g_from_d_and_j, verify_draw
│   │   ├── database.py         # SQLite, chemin DB (env LOTO_DB_PATH)
│   │   ├── schemas.py          # Modèles Pydantic + résolution J pour /verify
│   │   ├── j_builder.py        # Construction canonique J = gold_price|date
│   │   └── routers/
│   │       ├── draws.py        # Veille, jour-j, reveal, list/get draws
│   │       └── verify.py       # POST /verify sans base
│   ├── tests/
│   │   ├── conftest.py         # DB de test via LOTO_DB_PATH
│   │   ├── test_crypto.py
│   │   └── test_api.py
│   └── data/                   # loto.db (volume Docker monté sur /app/data)
│
└── frontend/
    ├── Dockerfile              # Build Node → nginx
    ├── nginx.conf              # SPA + proxy /api/ → backend:8000
    ├── package.json
    ├── angular.json
    ├── proxy.conf.json         # Dev local : proxy vers localhost:8000
    └── src/
        ├── main.ts
        ├── index.html
        ├── styles.css
        └── app/
            ├── app.config.ts
            ├── app.routes.ts   # Route '' → HomeComponent
            ├── app.component.ts # Layout (header, router-outlet)
            ├── api.service.ts  # Appels HTTP vers /api
            └── pages/home/
                ├── home.component.ts   # Logique veille / jour J / reveal / verify
                ├── home.component.html
                └── home.component.css
```

## Rôle des dossiers

- **`backend/app/`** : cœur métier. **`crypto.py`** concentre tout le protocole mathématique ; **`routers/draws.py`** enchaîne les étapes avec la base ; **`routers/verify.py`** expose la vérification **sans lecture SQLite**.
- **`backend/tests/`** : tests unitaires crypto + test d’intégration du flux API (veille → jour-j → reveal → verify).
- **`frontend/src/app/`** : une **seule page** métier (`HomeComponent`) qui enchaîne les appels API ; pas de dossier `services/` séparé : **`ApiService`** est à la racine de `app/`.
- **Pas de dossiers `docker/` ni `models/` dédiés** : Docker est à la racine (`docker-compose.yml`) ; les « modèles » sont les **schémas Pydantic** dans `backend/app/schemas.py` et l’interface TypeScript `Draw` / `VerifyResult` dans `api.service.ts`.

---

# 4. Backend (FastAPI)

## Structure

- **`app/main.py`** : instancie `FastAPI`, ajoute **CORS** (`allow_origins=["*"]`), inclut les routers avec préfixe **`/api`**, appelle **`init_db()`** au startup, expose **`GET /api/health`**.
- **Routers** :
  - **`draws.router`** : préfixe **`/draws`** → URLs finales **`/api/draws`**.
  - **`verify.router`** : préfixe **`/verify`** → **`/api/verify`**.

## Où est la logique du protocole ?

- **Algorithmes** : **`backend/app/crypto.py`** — `h`, `t`, `xor_bits`, `compute_g_from_d_and_j`, `verify_draw`.
- **Enchaînement veille / jour J / révélation** : **`backend/app/routers/draws.py`** — génération de `D`, stockage, transitions de statut, masquage de `D_hex` jusqu’à `revealed`.

## Endpoints réellement implémentés

Les chemins ci-dessous sont tous sous **`/api`**.

---

### `POST /api/draws` — Veille (création du tirage)

| | |
|--|--|
| **Rôle** | Créer un tirage : générer **`D = secrets.token_bytes(32)`**, calculer **`R = h(D)`**, enregistrer en base avec statut **`committed`**. Publier **R** ; **D** reste en base mais n’est pas renvoyé dans la réponse tant que non révélé. |
| **Entrées** | JSON : `{ "journal_label": "..." }` (choix public du journal, libellé libre). |
| **Sorties** | `DrawPublic` : `id`, `journal_label`, `R_hex`, `status`, `created_at` ; `J`, `G`, `D_hex` absents ou null. |
| **Déclenchement** | `INSERT` dans SQLite ; **aucune** exposition de `D_hex` au client à ce stade (réponse construite sans `D_hex`). |

---

### `GET /api/draws` — Liste des tirages

| | |
|--|--|
| **Rôle** | Lister tous les tirages (démo / suivi). |
| **Entrées** | Aucune. |
| **Sorties** | Tableau de `DrawPublic`. Pour chaque ligne, **`D_hex` n’est présent que si `status == "revealed"`** (voir `_row_to_public` dans `draws.py`). |
| **Déclenchement** | `SELECT` ordonné par `created_at` décroissant. |

---

### `GET /api/draws/{draw_id}` — Détail d’un tirage

| | |
|--|--|
| **Rôle** | Récupérer un tirage par UUID. |
| **Entrées** | `draw_id` (path). |
| **Sorties** | `DrawPublic` ; **404** si inconnu. |
| **Déclenchement** | Lecture seule ; `D_hex` masqué sauf après révélation. |

---

### `POST /api/draws/{draw_id}/jour-j` — Jour J (calcul de G)

| | |
|--|--|
| **Rôle** | Fournir **date** + **gold_price**. Le serveur construit **`J = f"gold_price={prix}|date={date}"`**, recharge **D**, calcule **`G = compute_g_from_d_and_j(D, J)`**, enregistre **J**, **draw_date**, **gold_price**, **G**, passe le statut à **`drawn`**. |
| **Entrées** | JSON : `{ "date": "2026-02-13", "gold_price": 2874.35 }`. |
| **Sorties** | `DrawPublic` avec **G**, **J**, **draw_date**, **gold_price** ; **D_hex** toujours absent tant que non révélé. |
| **Déclenchement** | **400** si statut ≠ `committed` ou date invalide. **404** si tirage absent. |

---

### `POST /api/draws/{draw_id}/reveal` — Révélation de D

| | |
|--|--|
| **Rôle** | Après le tirage, **publier** le secret : passage en statut **`revealed`** et inclusion de **`D_hex`** dans les réponses (même logique pour les GET suivants via `_row_to_public`). |
| **Entrées** | Aucun corps requis (corps vide `{}` côté client). |
| **Sorties** | `DrawPublic` avec **`D_hex`**, **R_hex**, **J**, **G** — tout ce qu’il faut pour **`POST /api/verify`**. |
| **Déclenchement** | **400** si statut ≠ `drawn`. Le **D** stocké dès la veille n’est pas « recalculé » : on expose simplement la valeur déjà en base. |

---

### `POST /api/verify` — Vérification indépendante

| | |
|--|--|
| **Rôle** | Vérifier **sans base** : **`h(D)==R`** et **`t(h(D⊕h(J)))==G`**. |
| **Entrées** | Soit **`J`** explicite (chaîne exacte), soit **`date`** + **`gold_price`** pour reconstruire **J** comme au jour J. Toujours **R_hex**, **D_hex**, **G**. |
| **Sorties** | `{ "valid", "h_D_equals_R", "g_matches", "J_used?", ... }` — **J_used** rappelle la chaîne effectivement hachée. |
| **Déclenchement** | **`resolve_j_for_verify`** puis **`verify_draw()`** — pas d’accès SQLite. |

---

### `GET /api/health`

| | |
|--|--|
| **Rôle** | Santé du service. |
| **Sorties** | `{ "status": "ok" }`. |

---

# 5. Implémentation du protocole dans le code

## 1. Veille du tirage

- **Fichier** : `backend/app/routers/draws.py`, fonction **`veille_create`**.
- **Code** : `D = secrets.token_bytes(32)` puis `R = h(D)` ; insertion avec `R_hex`, `D_hex` (stocké pour usage interne), `status='committed'`.
- **Effet** : l’organisateur s’engage sur **un seul** `D` ; le public ne voit que **R**.

## 2. Jour du tirage

- **Fichier** : `draws.py`, **`jour_j_commit`**.
- **Code** : `D = bytes.fromhex(row["D_hex"])` puis `G = compute_g_from_d_and_j(D, body.J)`.
- **`compute_g_from_d_and_j`** (dans `crypto.py`) :  
  `h_J = h(J)` → `X = h(xor_bits(D, h_J))` → `G = t(X)`.

## 3. Révélation

- **Fichier** : `draws.py`, **`reveal_d`**.
- **Code** : `UPDATE ... SET status = 'revealed'` ; la réponse utilise **`_row_to_public(..., include_secret=True)`** pour renvoyer **D_hex**.

## 4. Vérification

- **Fichier** : `crypto.py`, **`verify_draw`** ; exposé par **`routers/verify.py`**.
- **Code** :
  - `h_D = h(D)` ; `check_R = (h_D == R)`.
  - `G_recomputed = compute_g_from_d_and_j(D, J)` ; `check_G = (G_recomputed == sorted(G))`.
  - `valid = check_R and check_G`.

## Chaîne cryptographique récapitulée

| Étape | Où | Opération |
|-------|-----|-----------|
| Génération D | `draws.veille_create` | `secrets.token_bytes(32)` |
| Calcul R | idem + `crypto.h` | `R = h(D)` |
| Calcul h(J) | `crypto.compute_g_from_d_and_j` | `h_J = h(J)` |
| XOR | `crypto.xor_bits` | `D ⊕ h(J)` (32 octets) |
| Second hash | `crypto.h` sur le XOR | `X = h(D ⊕ h(J))` |
| Grille G | `crypto.t(X)` | `random.seed(X)` puis `sample(1..49, 6)` trié |
| Vérif R | `verify_draw` | `h(D)` comparé à `R` |
| Vérif G | `verify_draw` | même pipeline que jour J, comparé à `G` |

---

# 6. Fonctions cryptographiques

Toutes dans **`backend/app/crypto.py`**.

## Fonction **h**

```python
def h(data: bytes | str) -> bytes:
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha256(data).digest()
```

- **Librairie** : **`hashlib`** (standard Python).
- **Pourquoi** : SHA-256 est une primitive classique pour engagement et dérivation déterministe ; sortie **32 octets** alignée sur le secret **D** (256 bits).
- **Usage** : `h(D)`, `h(J)`, `h(D ⊕ h(J))`.

## Fonction **XOR** (`xor_bits`)

```python
def xor_bits(b1: bytes, b2: bytes) -> bytes:
    return bytes(a ^ b for a, b in zip(b1, b2))
```

- **Contrainte** : **D** et **h(J)** ont la même longueur (32 octets) ; le XOR est **octet à octet**.
- **Pas de librairie externe** : logique bitwise minimale.

## Fonction **t**

```python
def t(hash_bits: bytes, nb_numeros: int = 6, total_boules: int = 49) -> List[int]:
    random.seed(hash_bits)
    grille = sorted(random.sample(range(1, total_boules + 1), nb_numeros))
    return grille
```

- **Librairie** : **`random`** (standard). **Attention** : la reproductibilité dépend du fait que **`random.seed(bytes)`** en Python fixe l’état du PRNG de façon déterministe pour une même séquence d’octets — c’est ce qui permet à un tiers de recalculer **G** à l’identique.
- **Transformation hash → grille** : le digest sert de **graine** ; `random.sample` tire **6 entiers distincts** dans **1..49**, puis **tri** — d’où une grille stable et vérifiable.

---

# 7. Frontend Angular

## Structure

- **Standalone** : pas de `NgModule` racine classique ; **`bootstrapApplication(AppComponent, ...)`** dans `main.ts`.
- **Routing** : `app.routes.ts` — route **`''`** charge **`HomeComponent`** en lazy.
- **HTTP** : `provideHttpClient()` dans `main.ts` ; base URL **`/api`** (même host en Docker grâce à nginx).

## Composants principaux

| Composant | Fichier | Rôle |
|-----------|---------|------|
| **AppComponent** | `app.component.ts` | En-tête, `router-outlet`, pied de page |
| **HomeComponent** | `pages/home/home.component.ts` | Toute la démo : veille, jour J, reveal, liste tirages, vérification |

## Écrans (sections dans `home.component.html`)

1. **Veille** : champ `journal_label` + bouton **`ApiService.veille()`** → `POST /api/draws`.
2. **Tirage (jour J)** : si statut `committed`, champs **date** + **prix de l’or** + bouton **`jourJ(id, date, goldPrice)`** → `POST .../jour-j` avec `{ date, gold_price }` ; affichage **Date**, **Prix or**, **J**, **R**, **G** (puis **D** après révélation).
3. **Révélation** : bouton **`reveal()`** quand `drawn` → `POST .../reveal` ; affichage de **D_hex** une fois `revealed`.
4. **Vérification** : champs **R, D, J, G** + **`runVerify()`** → `POST /api/verify` ; bouton **« Remplir depuis tirage révélé »** qui copie les champs du tirage sélectionné.

## Appels API

Centralisés dans **`api.service.ts`** :

- `listDraws()` → `GET /api/draws`
- `veille(label)` → `POST /api/draws` body `{ journal_label }`
- `jourJ(id, date, goldPrice)` → `POST /api/draws/{id}/jour-j` body `{ date, gold_price }`
- `reveal(id)` → `POST /api/draws/{id}/reveal` body `{}`
- `verify({ R_hex, D_hex, J, G })` → `POST /api/verify`

---

# 8. Docker

## Services dockerisés

- **Backend** : image **Python 3.12-slim**, `uvicorn app.main:app --host 0.0.0.0 --port 8000`. Le code est copié dans `/app` ; SQLite vit dans **`/app/data`**.
- **Frontend** : build **Node 22** (`ng build`), puis image **nginx:alpine** qui sert **`dist/loto-verifiable/browser`** et applique **`nginx.conf`**.

## `docker-compose.yml`

```yaml
services:
  backend:
    build: ./backend
    ports: "8000:8000"
    volumes:
      - loto-data:/app/data   # persistance SQLite

  frontend:
    build: ./frontend
    ports: "8080:80"
    depends_on:
      - backend

volumes:
  loto-data:
```

## Communication entre conteneurs

- Le **frontend** appelle **`http://backend:8000/api/...`** uniquement **côté nginx** (directive **`proxy_pass http://backend:8000/api/`**). Le navigateur ne parle qu’au port **8080** ; les requêtes `/api/*` sont relayées au service nommé **`backend`** sur le réseau Docker par défaut.

---

# 9. Persistance des données

- **Base utilisée** : **SQLite**, fichier **`loto.db`** (chemin par défaut `backend/data/loto.db`, surcharge possible via **`LOTO_DB_PATH`**).
- **Table `draws`** (créée dans `database.init_db`) :

  - `id`, `journal_label`, `R_hex`, `D_hex`, `J`, `G_json`, `status`, `created_at`, **`draw_date`**, **`gold_price`** (migration ALTER TABLE).

- **Pas de JSON fichier** pour les tirages : tout passe par **SQLite** ; **G** est sérialisé en **JSON** dans la colonne **`G_json`**.
- **Volume Docker** : `loto-data` monté sur **`/app/data`** pour conserver la base entre redémarrages.

---

# 10. Mode vérification indépendante

Une personne extérieure n’a besoin que de :

- **R** — empreinte publiée en veille (`R_hex`),
- **D** — secret révélé (`D_hex`),
- **J** — soit la **chaîne exacte** `gold_price=…|date=…`, soit **date + gold_price** pour la reconstruire comme le serveur,
- **G** — grille de 6 numéros.

## Comment le système confirme

1. **`h(D) == R`** : si faux, `D` n’est pas celui engagé (ou `R` a été modifié).
2. **Recalcul de G** :  
   `h_J = h(J)` → `X = h(D ⊕ h_J)` → `G' = t(X)`.  
   Si **`G' != G`** (après tri de `G`), la grille annoncée ne correspond pas au protocole.

L’endpoint **`POST /api/verify`** implémente exactement cela dans **`verify_draw`** sans consulter la base. Un tiers peut aussi réimplémenter **`h`**, **`t`**, **`xor_bits`** dans un autre langage **à condition** de reproduire le même comportement de **`random.seed(bytes)`** et **`random.sample`** — d’où l’importance de documenter **t** (section 6).

---

# 11. Lancement du projet

## Commande

```bash
docker compose up --build
```

(ou `docker-compose up --build` selon l’installation.)

## URLs

| Service | URL |
|---------|-----|
| **Frontend** | http://localhost:8080 |
| **API directe** | http://localhost:8000 |
| **Swagger / OpenAPI** | http://localhost:8000/docs |

En développement local sans Docker : backend `uvicorn` sur le port **8000**, frontend `ng serve` avec **`proxy.conf.json`** vers **8000**.

---

# 12. Scénario complet de démonstration

1. **Lancer le projet** : `docker compose up --build` ; ouvrir **http://localhost:8080**.
2. **Générer le tirage (veille)** : saisir un libellé de journal → **Créer engagement** → noter **R** affiché (et l’**id** du tirage sélectionné).
3. **Publier R** : **R** est déjà la « publication » ; en base le tirage est en **`committed`**.
4. **Récupérer J** : coller le texte exact de la une (ou un texte fixé pour la démo) dans le textarea **Jour J**.
5. **Calculer G** : cliquer **Effectuer le tirage** → le backend calcule et affiche **G** ; statut **`drawn`**.
6. **Révéler D** : **Révéler D (publication)** → la réponse inclut **D_hex** ; statut **`revealed`**.
7. **Vérifier** : soit **Remplir depuis tirage révélé** puis **Vérifier**, soit appeler **`POST /api/verify`** avec le JSON `{ R_hex, D_hex, J, G }` — **valid: true** si tout est cohérent.

---

# 13. Limites et améliorations possibles

## Limites techniques

- **`random.seed(hash_bytes)`** : dépend de la version Python / implémentation du Mersenne Twister — pour une interopérabilité maximale, une **dérivation déterministe** explicite (ex. interpréter le hash comme entiers et tirer sans `random`) serait plus portable.
- **SQLite + un seul processus** : pas de haute disponibilité ; suffisant pour une démo.
- **CORS ouvert** (`*`) : acceptable en démo, à restreindre en production.
- **Pas d’authentification** : n’importe qui peut créer des tirages ou appeler `/verify` — voulu pour la vérification publique ; un vrai déploiement ajouterait des rôles (organisateur vs public).

## Améliorations possibles

- **Horodatage signé** de **R** (ex. publication sur un journal / blockchain) pour prouver l’antériorité sans faire confiance au serveur seul.
- **Export** d’un « bulletin de vérification » (PDF/JSON) avec **R, D, J, G** pour archivage.
- **Tests** : plus de cas limites (J vide, G mal formé, D_hex invalide).
- **Frontend** : route dédiée « Vérifier uniquement » pour les auditeurs sans liste de tirages.

## Évolutions futures

- Remplacer **t** par une construction **sans PRNG Python** (HKDF + permutation fixe des 49 boules).
- API **versionnée** (`/api/v1/...`) et schémas de statut plus riches (annulation, second tirage).
- Conteneur **read-only** pour le backend + sauvegardes chiffrées de `loto.db`.

---

*Document généré à partir du code du dépôt — backend `app/crypto.py`, `app/routers/draws.py`, `app/routers/verify.py`, frontend `api.service.ts` et `home.component.ts`, `docker-compose.yml`, `nginx.conf`.*
