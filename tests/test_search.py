import pytest
from fastapi.testclient import TestClient
from shop_search import data, index, evaluate
from shop_search.api import create_app

CAT = data.catalogue()
IDX = index.Index(CAT)
Q = data.judged_queries(CAT)


def test_exact_attribute_query_ranks_matching_products_first():
    hits = IDX.search("waterproof sneakers", limit=5)
    assert all(IDX.docs[i]["type"] == "sneakers" for i, _ in hits)
    assert all(IDX.docs[i]["adj"] == "waterproof" for i, _ in hits)


def test_typo_tolerance_and_its_switch():
    assert IDX.correct("sneeker") == "sneaker"   # search() stems first, so correct() sees stems
    on = IDX.search("sneekers", typo=True, limit=3)
    off = IDX.search("sneekers", typo=False, limit=3)
    assert on and all(IDX.docs[i]["type"] == "sneakers" for i, _ in on) and off == []


@pytest.mark.parametrize("a,b,ok", [("sneaker", "sneeker", True), ("watch", "wtach", True), ("lamp", "lam", True), ("lamp", "lampxx", False), ("abc", "abc", True)])
def test_edit_distance_one(a, b, ok):
    assert index._lev1(a, b) is ok


def test_filters_and_facets():
    hits = IDX.search("blender", brand="Aero", max_price=100, limit=50)
    assert hits and all(IDX.docs[i]["brand"] == "Aero" and IDX.docs[i]["price"] <= 100 for i, _ in hits)
    f = IDX.facets("blender")
    assert sum(f.values()) == len(IDX.search("blender", limit=10_000)) and list(f.values()) == sorted(f.values(), reverse=True)


def test_suggest_by_prefix():
    s = IDX.suggest("sneak")
    assert s and all("sneak" in t for t in s)


def test_typo_tolerance_improves_relevance_on_typo_queries_and_does_not_hurt_clean_ones():
    typo_q = [q for q in Q if q["typo"]]; clean_q = [q for q in Q if not q["typo"]]
    on, off = evaluate.evaluate(IDX, typo_q, typo=True), evaluate.evaluate(IDX, typo_q, typo=False)
    assert on["ndcg@10"] > off["ndcg@10"] + 0.2
    assert evaluate.evaluate(IDX, clean_q, typo=True)["ndcg@10"] >= evaluate.evaluate(IDX, clean_q, typo=False)["ndcg@10"] - 0.01
    print("\nEVAL typo queries   typo-on:", on, " typo-off:", off)
    print("EVAL clean queries  typo-on:", evaluate.evaluate(IDX, clean_q, typo=True))


def test_ndcg_math():
    assert evaluate.ndcg_at([1, 2], {1: 3, 2: 0}) == pytest.approx(1.0)
    assert evaluate.ndcg_at([2, 1], {1: 3, 2: 0}) < 0.7
    assert evaluate.mrr([5, 6, 7], {7: 3}) == pytest.approx(1 / 3)


def test_api_search_validation_and_shape():
    c = TestClient(create_app(CAT))
    r = c.get("/search", params={"q": "leather jacket", "limit": 3}).json()
    assert len(r["results"]) == 3 and "brand" in r["facets"] and r["results"][0]["type"] == "jacket"
    assert c.get("/search", params={"q": "x", "limit": 500}).status_code == 422
    assert c.get("/search", params={"q": "zzzzzzzz"}).json()["results"] == []
    assert c.get("/suggest", params={"prefix": ""}).status_code == 422
