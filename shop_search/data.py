"""Synthetic catalogue + judged queries. Relevance is computed from the generating attributes, never from the ranker."""
import itertools, random

BRANDS = ["Nimbus", "Aero", "Terra", "Lumen", "Cobalt", "Vertex", "Harbor", "Quill"]
TYPES = ["sneakers", "backpack", "headphones", "blender", "jacket", "keyboard", "kettle", "sunglasses", "watch", "lamp"]
ADJ = ["wireless", "leather", "waterproof", "compact", "ergonomic", "vintage", "insulated", "foldable"]
COLORS = ["black", "white", "red", "blue", "green", "silver"]


def catalogue(n=2000, seed=1):
    rnd = random.Random(seed)
    combos = list(itertools.product(BRANDS, ADJ, COLORS, TYPES))
    rnd.shuffle(combos)
    return [{"id": i, "brand": b, "adj": a, "color": c, "type": t, "title": f"{b} {a} {c} {t}",
             "price": round(rnd.uniform(9, 400), 2), "merchant_rating": round(rnd.uniform(3, 5), 1)}
            for i, (b, a, c, t) in enumerate(combos[:n])]


def typo(word, rnd):
    i = rnd.randrange(1, len(word) - 1)
    kind = rnd.choice(["drop", "swap", "sub"])
    if kind == "drop":
        return word[:i] + word[i + 1:]
    if kind == "swap":
        return word[:i] + word[i + 1] + word[i] + word[i + 2:]
    return word[:i] + rnd.choice("aeiou") + word[i + 1:]


def judged_queries(cat, n=150, seed=2, typo_rate=0.5):
    """Each query is "<adj> <type>" (optionally "<color> <adj> <type>"), with a typo in the type word half the time.
    Graded relevance: 3 = all query attributes match, 2 = type + one attribute, 1 = type only, else 0."""
    rnd = random.Random(seed)
    out = []
    for _ in range(n):
        attrs = {"type": rnd.choice(TYPES), "adj": rnd.choice(ADJ)}
        if rnd.random() < 0.4:
            attrs["color"] = rnd.choice(COLORS)
        words = [attrs.get("color"), attrs["adj"], attrs["type"]]
        had_typo = rnd.random() < typo_rate
        if had_typo:
            words[-1] = typo(words[-1], rnd)
        rel = {}
        for p in cat:
            if p["type"] != attrs["type"]:
                continue
            other = [k for k in attrs if k != "type"]
            hit = sum(p[k] == attrs[k] for k in other)
            rel[p["id"]] = 3 if hit == len(other) else (2 if hit >= 1 else 1)
        out.append({"q": " ".join(w for w in words if w), "typo": had_typo, "rel": rel})
    return out
