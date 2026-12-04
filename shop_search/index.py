import math, re
from collections import defaultdict

TOKEN = re.compile(r"[a-z0-9]+")


def stem(t):  # tiny suffix stripper: "sneakers"->"sneaker", "watches"->"watch"
    for suf, rep in (("ies", "y"), ("ches", "ch"), ("sses", "ss"), ("s", "")):
        if t.endswith(suf) and len(t) > len(suf) + 2:
            return t[: -len(suf)] + rep
    return t


def tokenize(s): return [stem(t) for t in TOKEN.findall(s.lower())]


def deletes(w):  # symmetric-delete: all strings with one char removed (plus the word itself)
    return {w} | {w[:i] + w[i + 1:] for i in range(len(w))}


class Index:
    """BM25 over title with field boost for brand, optional typo tolerance (edit distance 1 via symmetric delete)
    and a small merchant-rating prior."""
    def __init__(self, docs, k1=1.2, b=0.75):
        self.docs, self.k1, self.b = {d["id"]: d for d in docs}, k1, b
        self.postings = defaultdict(dict)       # term -> {doc_id: tf}
        self.len = {}
        for d in docs:
            toks = tokenize(d["title"]) + tokenize(d["brand"])      # brand counted twice = light boost
            self.len[d["id"]] = len(toks)
            for t in toks:
                self.postings[t][d["id"]] = self.postings[t].get(d["id"], 0) + 1
        self.avg = sum(self.len.values()) / len(self.len)
        self.del_index = defaultdict(set)
        for term in self.postings:
            for dl in deletes(term):
                self.del_index[dl].add(term)

    def correct(self, term):
        """Known term -> itself; else the most frequent known term within edit distance 1 (or None)."""
        if term in self.postings:
            return term
        cands = {c for dl in deletes(term) for c in self.del_index.get(dl, ())}
        cands = {c for c in cands if _lev1(term, c)}
        return max(cands, key=lambda c: len(self.postings[c])) if cands else None

    def search(self, q, typo=True, rating_prior=0.0, brand=None, min_price=None, max_price=None, limit=10):
        terms = []
        for t in tokenize(q):
            c = self.correct(t) if typo else (t if t in self.postings else None)
            if c:
                terms.append(c)
        n, scores = len(self.docs), defaultdict(float)
        for t in terms:
            post = self.postings[t]
            idf = math.log(1 + (n - len(post) + 0.5) / (len(post) + 0.5))
            for did, tf in post.items():
                scores[did] += idf * tf * (self.k1 + 1) / (tf + self.k1 * (1 - self.b + self.b * self.len[did] / self.avg))
        out = []
        for did, s in scores.items():
            d = self.docs[did]
            if brand and d["brand"].lower() != brand.lower(): continue
            if min_price is not None and d["price"] < min_price: continue
            if max_price is not None and d["price"] > max_price: continue
            out.append((s * (1 + rating_prior * (d["merchant_rating"] - 4)), did))
        out.sort(key=lambda x: (-x[0], x[1]))
        return [(did, round(s, 4)) for s, did in out[:limit]]

    def facets(self, q, typo=True):
        hits = self.search(q, typo=typo, limit=10_000)
        counts = defaultdict(int)
        for did, _ in hits:
            counts[self.docs[did]["brand"]] += 1
        return dict(sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])))

    def suggest(self, prefix, limit=5):
        p = prefix.lower()
        titles = sorted({d["title"] for d in self.docs.values() if any(w.startswith(p) for w in d["title"].split())})
        return titles[:limit]


def _lev1(a, b):
    if a == b: return True
    if abs(len(a) - len(b)) > 1: return False
    if len(a) == len(b):                    # substitution or adjacent transposition
        diff = [i for i in range(len(a)) if a[i] != b[i]]
        return len(diff) == 1 or (len(diff) == 2 and diff[1] == diff[0] + 1 and a[diff[0]] == b[diff[1]] and a[diff[1]] == b[diff[0]])
    s, l = (a, b) if len(a) < len(b) else (b, a)
    return any(l[:i] + l[i + 1:] == s for i in range(len(l)))
