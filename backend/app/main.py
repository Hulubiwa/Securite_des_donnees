"""
API Loto vérifiable — FastAPI.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db
from app.routers import draws, verify

app = FastAPI(
    title="Loto vérifiable",
    description="Protocole : veille (R=h(D)), jour J (G=t(h(D⊕h(J))))), vérification publique.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(draws.router, prefix="/api")
app.include_router(verify.router, prefix="/api")


@app.on_event("startup")
def startup():
    init_db()


@app.get("/api/health")
def health():
    return {"status": "ok"}
