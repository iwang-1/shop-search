import math


def ndcg_at(ranked_ids, rel, k=10):
    gains = [rel.get(i, 0) for i in ranked_ids[:k]]
    dcg = sum((2 ** g - 1) / math.log2(i + 2) for i, g in enumerate(gains))
    ideal = sorted(rel.values(), reverse=True)[:k]
    idcg = sum((2 ** g - 1) / math.log2(i + 2) for i, g in enumerate(ideal))
    return dcg / idcg if idcg else 0.0


def mrr(ranked_ids, rel, top_grade=3):
    for i, d in enumerate(ranked_ids):
        if rel.get(d, 0) >= top_grade:
            return 1 / (i + 1)
    return 0.0


def evaluate(index, queries, **kw):
    ndcgs, mrrs = [], []
    for q in queries:
        ids = [d for d, _ in index.search(q["q"], limit=10, **kw)]
        ndcgs.append(ndcg_at(ids, q["rel"])); mrrs.append(mrr(ids, q["rel"]))
    n = len(queries)
    return {"ndcg@10": round(sum(ndcgs) / n, 4), "mrr": round(sum(mrrs) / n, 4), "n": n}
