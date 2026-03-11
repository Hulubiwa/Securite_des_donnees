# Loto vérifiable — démonstration académique

Protocole : **veille** (`R = h(D)`), **jour J** (`G = t(h(D ⊕ h(J)))`), **vérification publique** sans confiance dans le serveur.

## Lancement rapide (Docker)

```bash
docker compose up --build
```

- **Frontend** : http://localhost:8080  
- **API** : http://localhost:8000 — doc OpenAPI : http://localhost:8000/docs  

La persistance SQLite est dans le volume Docker `loto-data`.

## Développement local

### Backend

```bash
cd backend
pip install -r requirements.txt
set LOTO_DB_PATH=./data/loto.db   # Windows — optionnel
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend (Angular)

Si `npm install` échoue sur les versions Angular 20, ajuster `package.json` vers `@angular/*@^19` et relancer.

```bash
cd frontend
npm install --legacy-peer-deps
npm start
```

Le proxy envoie `/api` vers `http://localhost:8000`.

### Tests backend

```bash
cd backend
set LOTO_DB_PATH=%TEMP%\loto_test.db
python -m pytest tests -v
```

## API REST (rappel)

| Méthode | Endpoint | Rôle |
|--------|----------|------|
| `POST` | `/api/draws` | Veille : `{ "journal_label": "..." }` → crée tirage, retourne `R_hex` |
| `POST` | `/api/draws/{id}/jour-j` | Jour J : `{ "date": "YYYY-MM-DD", "gold_price": 2874.35 }` → construit `J`, calcule `G` |
| `POST` | `/api/draws/{id}/reveal` | Publie `D_hex` (après tirage) |
| `POST` | `/api/verify` | Vérification **indépendante** : `{ R_hex, D_hex, G }` + soit `J` soit `date` + `gold_price` |

## Ancien code

- `projet.py` — script de référence (logique alignée avec `backend/app/crypto.py`).
- `inteface.py` — **interface Tkinter dépréciée** ; l’interface de démonstration est l’app Angular.

## Consigne respectée

1. **Veille** : journal choisi publiquement, `D` sur 256 bits (`secrets.token_bytes(32)`), `R = h(D)` publié.  
2. **Jour J** : `J` = une du journal, `G = t(h(D XOR h(J)))`.  
3. **Après tirage** : publication de `D` et `G`.  
4. **Vérification** : quiconque vérifie `h(D) == R` et `t(h(D XOR h(J))) == G` sans accès à la base.
