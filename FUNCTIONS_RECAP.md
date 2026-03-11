# FUNCTIONS_RECAP

Récapitulatif pédagogique des fonctions importantes du projet **Loto vérifiable** (backend FastAPI, crypto, API).  
Tiré du code réel dans `backend/app/`.

---

## 1. Fonctions cryptographiques

Toutes dans **`backend/app/crypto.py`**. Elles implémentent le cœur mathématique du protocole : **aucune** ne dépend de la base de données.

---

### `h`

| | |
|--|--|
| **Fichier** | `backend/app/crypto.py` |
| **Signature** | `h(data: bytes \| str) -> bytes` |
| **Rôle** | Calculer l’empreinte SHA-256 d’une donnée (texte ou octets). |
| **Entrées** | `data` : chaîne UTF-8 ou `bytes`. |
| **Sortie** | 32 octets (digest SHA-256). |
| **Explication simple** | C’est la fonction de hachage « publique » du protocole : on l’utilise pour **R = h(D)**, pour **h(J)**, et pour hacher le résultat du XOR. Même entrée → même sortie ; impossible de retrouver l’entrée à partir de la sortie. |
| **Phrase orale** | *« h, c’est notre SHA-256 : elle transforme n’importe quoi en une empreinte fixe de 256 bits, et c’est ça qu’on publie pour s’engager sur D sans le révéler. »* |

---

### `xor_bits`

| | |
|--|--|
| **Fichier** | `backend/app/crypto.py` |
| **Signature** | `xor_bits(b1: bytes, b2: bytes) -> bytes` |
| **Rôle** | Faire un OU exclusif **octet par octet** entre deux suites de même longueur. |
| **Entrées** | `b1`, `b2` : typiquement **D** (32 octets) et **h(J)** (32 octets). |
| **Sortie** | 32 octets. |
| **Explication simple** | On mélange le secret **D** avec l’empreinte du tirage **J** de façon réversible si on connaît les deux, mais imprévisible si on ne connaît qu’un seul côté. C’est l’étape « D ⊕ h(J) » du protocole. |
| **Phrase orale** | *« Le XOR mélange D et h(J) : comme ça, la grille dépend à la fois du secret engagé à l’avance et de la donnée publique du jour J. »* |

---

### `t`

| | |
|--|--|
| **Fichier** | `backend/app/crypto.py` |
| **Signature** | `t(hash_bits: bytes, nb_numeros=6, total_boules=49) -> List[int]` |
| **Rôle** | Transformer un digest (32 octets) en une **grille de 6 numéros** entre 1 et 49, **toujours la même** pour le même digest. |
| **Entrées** | `hash_bits` : en pratique le résultat de `h(D ⊕ h(J))` ; paramètres optionnels pour le nombre de numéros et la plage. |
| **Sortie** | Liste de 6 entiers triés, ex. `[3, 12, 18, 25, 33, 41]`. |
| **Explication simple** | On utilise le digest comme **graine** du générateur pseudo-aléatoire Python, puis on tire 6 numéros **sans remise** dans 1..49. Comme la graine est fixée par le hash, **tout le monde peut recalculer la même grille** à partir des mêmes D et J. |
| **Phrase orale** | *« t, c’est la fonction qui transforme le hash en grille de loto de façon déterministe : même hash, même grille, donc vérifiable par n’importe qui. »* |

---

### `compute_g_from_d_and_j`

| | |
|--|--|
| **Fichier** | `backend/app/crypto.py` |
| **Signature** | `compute_g_from_d_and_j(D: bytes, J: str) -> List[int]` |
| **Rôle** | Appliquer la formule du jour J : **G = t(h(D XOR h(J)))**. |
| **Entrées** | `D` : secret 32 octets ; `J` : chaîne (ex. `gold_price=...|date=...`). |
| **Sortie** | Grille **G** (6 numéros). |
| **Explication simple** | Enchaîne tout le pipeline : hacher J, XOR avec D, hacher le résultat, passer dans **t**. C’est **la** fonction qui dit « quelle grille sort pour ce D et ce J ». |
| **Phrase orale** | *« compute_g_from_d_and_j, c’est toute la chaîne du jour J en une fonction : à partir de D et de la chaîne J, on obtient G sans aucune place pour tricher si D a été engagé avant. »* |

---

### `verify_draw`

| | |
|--|--|
| **Fichier** | `backend/app/crypto.py` |
| **Signature** | `verify_draw(R_hex: str, D_hex: str, J: str, G: List[int]) -> dict` |
| **Rôle** | Vérifier **sans base de données** que le tirage est cohérent. |
| **Entrées** | `R_hex`, `D_hex` (hex), `J` (chaîne exacte), `G` (6 numéros). |
| **Sortie** | Dictionnaire avec `valid`, `h_D_equals_R`, `g_matches`, et optionnellement `G_recomputed`, `R_hex_computed`, `error`. |
| **Explication simple** | 1) Vérifie que **D** fait bien 32 octets. 2) Vérifie **h(D) == R** (l’engagement tient). 3) Recalcule **G** avec `compute_g_from_d_and_j(D, J)` et compare à **G** fourni. Si les deux sont vrais, `valid` est vrai. |
| **Phrase orale** | *« verify_draw, c’est le contrôle public : avec R, D, J et G, n’importe qui peut vérifier que personne n’a changé D après coup et que la grille annoncée est bien celle du protocole. »* |

---

## 2. Fonctions backend / logique métier

---

### `build_j_from_gold_date`

| | |
|--|--|
| **Fichier** | `backend/app/j_builder.py` |
| **Signature** | `build_j_from_gold_date(date_str: str, gold_price: float) -> str` |
| **Rôle** | Construire la chaîne **J** de façon **canonique** à partir de la date et du prix de l’or. |
| **Entrées** | `date_str` au format `YYYY-MM-DD` ; `gold_price` > 0. |
| **Sortie** | Ex. `"gold_price=2874.35|date=2026-02-13"`. |
| **Explication simple** | Évite les variations de format (espaces, float bizarres) pour que **h(J)** soit identique partout — jour J et vérification doivent produire **exactement** la même chaîne. |
| **Phrase orale** | *« build_j_from_gold_date fixe une seule façon d’écrire J à partir du prix et de la date, sinon deux personnes pourraient calculer deux h(J) différents pour le même tirage. »* |

---

### `resolve_j_for_verify`

| | |
|--|--|
| **Fichier** | `backend/app/schemas.py` |
| **Signature** | `resolve_j_for_verify(body: VerifyRequest) -> str` |
| **Rôle** | Obtenir la chaîne **J** à utiliser pour `verify_draw` : soit le client envoie **J** en clair, soit **date** + **gold_price** et on reconstruit **J** comme au jour J. |
| **Entrées** | Objet `VerifyRequest` (Pydantic). |
| **Sortie** | Chaîne **J**. |
| **Explication simple** | Permet de vérifier sans recopier la longueur de **J** : il suffit de resaisir date et prix comme au tirage. |
| **Phrase orale** | *« resolve_j_for_verify, c’est soit on prend J tel quel, soit on le reconstruit à l’identique avec date et prix d’or. »* |

---

### `_row_to_public`

| | |
|--|--|
| **Fichier** | `backend/app/routers/draws.py` |
| **Signature** | `_row_to_public(row, include_secret: bool = False) -> DrawPublic` |
| **Rôle** | Convertir une ligne SQLite en réponse API ; **masque D_hex** tant que le tirage n’est pas `revealed`. |
| **Entrées** | `row` (sqlite3.Row) ; `include_secret` pour forcer l’affichage de **D_hex** après révélation. |
| **Sortie** | Modèle `DrawPublic` (JSON). |
| **Explication simple** | C’est la couche qui évite de fuiter **D** avant l’heure : tant que le statut n’est pas « revealed », **D_hex** vaut `null` dans l’API. |
| **Phrase orale** | *« _row_to_public, c’est ce qui décide si on renvoie D au client ou pas : tant qu’on n’a pas révélé, D reste côté serveur seulement. »* |

---

### `veille_create`

| | |
|--|--|
| **Fichier** | `backend/app/routers/draws.py` |
| **Décorateur** | `POST ""` sur le router `/draws` → **`POST /api/draws`** |
| **Rôle** | **Étape 1 — Veille** : créer le secret **D** (256 bits avec `secrets.token_bytes(32)`), calculer **R = h(D)**, enregistrer en base, retourner **R** sans **D**. |
| **Entrées** | Body `VeilleCreate` : `journal_label` (libellé public). |
| **Sortie** | `DrawPublic` avec `id`, `R_hex`, `status='committed'`, sans `D_hex`. |
| **Explication simple** | C’est l’engagement : on publie seulement **R**, donc on s’engage sur un **D** précis sans le montrer. |
| **Phrase orale** | *« veille_create, c’est l’étape veille : on tire D avec secrets, on publie R = h(D), et on garde D en base pour plus tard. »* |

---

### `jour_j_commit`

| | |
|--|--|
| **Fichier** | `backend/app/routers/draws.py` |
| **Décorateur** | `POST /{draw_id}/jour-j` → **`POST /api/draws/{id}/jour-j`** |
| **Rôle** | **Étape 2 — Jour J** : à partir de **date** et **gold_price**, construire **J**, charger **D** depuis la base, calculer **G = compute_g_from_d_and_j(D, J)**, sauver **J**, **G**, **draw_date**, **gold_price**, passer en `drawn`. |
| **Entrées** | `draw_id` ; body `JourJCommit` : `date`, `gold_price`. |
| **Sortie** | `DrawPublic` avec **G**, **J**, **draw_date**, **gold_price** ; toujours sans **D_hex**. |
| **Explication simple** | C’est le moment où la donnée publique (prix + date) entre en jeu et **fige** la grille sans que **D** soit encore publié. |
| **Phrase orale** | *« jour_j_commit, c’est le jour J : on construit J à partir du prix de l’or et de la date, on calcule G avec D déjà engagé, et on enregistre tout sauf D. »* |

---

### `reveal_d`

| | |
|--|--|
| **Fichier** | `backend/app/routers/draws.py` |
| **Décorateur** | `POST /{draw_id}/reveal` → **`POST /api/draws/{id}/reveal`** |
| **Rôle** | **Étape 3 — Révélation** : passer le tirage en `revealed` et **exposer D_hex** dans les réponses pour que tout le monde puisse vérifier. |
| **Entrées** | `draw_id` uniquement (pas de body). |
| **Sortie** | `DrawPublic` avec **D_hex** rempli. |
| **Explication simple** | **D** était déjà stocké ; on ne fait que changer le statut et inclure **D_hex** dans `_row_to_public(..., include_secret=True)`. |
| **Phrase orale** | *« reveal_d, c’est quand on publie enfin D : après ça, n’importe qui peut refaire les calculs avec R, D, J et G. »* |

---

### `verify_independent`

| | |
|--|--|
| **Fichier** | `backend/app/routers/verify.py` |
| **Décorateur** | `POST ""` sur router `/verify` → **`POST /api/verify`** |
| **Rôle** | Point d’entrée HTTP de la vérification : résout **J** puis appelle **`verify_draw`**. |
| **Entrées** | Body `VerifyRequest` : **R_hex**, **D_hex**, **G** + (**J** ou **date** + **gold_price**). |
| **Sortie** | `VerifyResponse` + champ **J_used** pour montrer quelle chaîne a été hachée. |
| **Explication simple** | Aucune lecture SQLite : purement calculatoire, pour prouver qu’on peut auditer sans faire confiance au serveur. |
| **Phrase orale** | *« verify_independent, c’est l’endpoint qui dit oui ou non : tirage valide, sans même regarder la base. »* |

---

### `init_db` / `db_session`

| | |
|--|--|
| **Fichier** | `backend/app/database.py` |
| **Rôle** | **`init_db`** : crée la table `draws` si besoin et ajoute les colonnes **draw_date** / **gold_price** (migration). **`db_session`** : context manager pour transaction SQLite (commit / rollback). |
| **Phrase orale** | *« init_db prépare SQLite ; db_session encapsule les écritures pour ne pas laisser la base dans un état incohérent si une étape plante. »* |

---

## 3. Endpoints API

Préfixe commun : **`/api`**. Les routers sont montés dans **`backend/app/main.py`**.

| Route | Méthode | Fonction Python | Rôle dans le protocole |
|-------|---------|-----------------|-------------------------|
| `/api/draws` | **POST** | `veille_create` | Veille : engagement **R = h(D)**. |
| `/api/draws` | **GET** | `list_draws` | Liste des tirages (suivi / démo). |
| `/api/draws/{draw_id}` | **GET** | `get_draw` | Détail d’un tirage (D masqué si pas révélé). |
| `/api/draws/{draw_id}/jour-j` | **POST** | `jour_j_commit` | Jour J : **J** depuis or+date → **G** calculé et stocké. |
| `/api/draws/{draw_id}/reveal` | **POST** | `reveal_d` | Révélation de **D** pour vérification publique. |
| `/api/verify` | **POST** | `verify_independent` | Vérification sans DB : **h(D)=R** et **G** recalculé = **G** annoncé. |
| `/api/health` | **GET** | `health` | Santé du service (pas lié au protocole crypto). |

**Détail rapide par endpoint**

- **POST /api/draws** — Appelle **`h`**, **`secrets.token_bytes`**, insertion SQL. Protocole : **publication de R**.
- **GET /api/draws** / **GET /api/draws/{id}** — Lecture SQL + **`_row_to_public`** (masquage de D).
- **POST /api/draws/.../jour-j** — **`build_j_from_gold_date`** puis **`compute_g_from_d_and_j`**. Protocole : **fixation de J et calcul de G**.
- **POST /api/draws/.../reveal** — Update statut + **`_row_to_public(..., include_secret=True)`**. Protocole : **publication de D**.
- **POST /api/verify** — **`resolve_j_for_verify`** puis **`verify_draw`**. Protocole : **preuve que le tirage est honnête**.

---

## 4. Fonctions secondaires

| Fonction | Fichier | Rôle court |
|----------|---------|------------|
| `get_connection` | `database.py` | Ouvre SQLite, crée le dossier data si besoin. |
| `_column_exists` | `database.py` | Évite de refaire `ALTER TABLE` si la colonne existe déjà. |
| `startup` | `main.py` | Au démarrage FastAPI, appelle **`init_db`**. |
| `health` | `main.py` | Retourne `{"status": "ok"}`. |
| `VerifyRequest.j_or_gold` | `schemas.py` | Validateur Pydantic : impose **J** ou **date+gold_price**. |
| `buildJFromGoldDate` | `frontend/.../api.service.ts` | Côté Angular, aperçu de **J** (doit coller au backend pour la même date/prix). |
| **ApiService** (méthodes) | `api.service.ts` | `veille`, `jourJ`, `reveal`, `verify`, `listDraws` : simples appels HTTP vers les routes ci-dessus. |

---

## 5. Résumé final — Les 5 fonctions à savoir expliquer à l’oral

1. **`h`** — *« SHA-256 : on s’en sert pour publier R sans révéler D, et pour hacher J et le XOR. »*

2. **`compute_g_from_d_and_j`** — *« C’est la formule du jour J : à partir de D et J, on obtient G de façon déterministe, donc vérifiable. »*

3. **`verify_draw`** — *« Avec R, D, J et G, on vérifie que D n’a pas changé et que la grille est bien celle du protocole, sans base de données. »*

4. **`veille_create`** — *« En veille on génère D, on publie seulement R = h(D), comme ça l’organisateur est engagé avant de connaître J. »*

5. **`jour_j_commit`** — *« Le jour J on fixe J via prix de l’or et date, on calcule G avec D déjà stocké : la grille ne peut pas être inventée après coup. »*

---

*Document basé sur les fichiers `backend/app/crypto.py`, `j_builder.py`, `schemas.py`, `routers/draws.py`, `routers/verify.py`, `database.py`, `main.py` et `frontend/src/app/api.service.ts`.*
