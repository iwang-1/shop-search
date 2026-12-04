from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from .data import catalogue
from .index import Index


def create_app(docs=None):
    docs = docs or catalogue()
    idx = Index(docs)
    app = FastAPI()
    app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET"])

    @app.get("/search")
    def search(q: str = Query("", max_length=200), brand: str | None = None, min_price: float | None = None,
               max_price: float | None = None, limit: int = Query(10, ge=1, le=50)):
        hits = idx.search(q, rating_prior=0.1, brand=brand, min_price=min_price, max_price=max_price, limit=limit)
        return {"query": q, "facets": {"brand": idx.facets(q)}, "results": [{**idx.docs[i], "score": s} for i, s in hits]}

    @app.get("/suggest")
    def suggest(prefix: str = Query("", min_length=1, max_length=50)):
        return {"suggestions": idx.suggest(prefix)}

    @app.get("/healthz")
    def health(): return "ok"

    return app


app = create_app()
