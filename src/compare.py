from features import inputs, records, train_model
import numpy as np
import csv, json
from pathlib import Path
from collections import Counter, defaultdict


def smooth(r, k, p):
    # Offline, same continuous track only. Split on missing or nonconsecutive frames.
    tracks = defaultdict(list)
    for j, i in enumerate(k):
        tracks[r[i]["track"]].append((int(r[i]["frame"]), j))
    ans = p.copy()
    for seq in tracks.values():
        frames, ids = np.array(seq).T
        for u in np.split(ids, np.where(np.diff(frames) != 1)[0] + 1):
            if len(u) > 1:
                a = np.pad(p[u], (4, 4), mode="edge")
                ans[u] = np.convolve(
                    a, np.array([1, 2, 3, 4, 5, 4, 3, 2, 1]) / 25, "valid"
                )
    return ans


changes = {
    (int(x["episode"]), x["frame"], x["pose"]): x for x in records("Decisions.csv")
}

rules = {}
for line in Path("ranges.txt").read_text().splitlines():
    e, b, parts = line.split(" ", 2)
    key = int(e), int(b)
    assert key not in rules
    a = np.zeros(1600, dtype=int)
    for tag, part in zip([1, -1], parts.split("|")):
        for term in part.split():
            v = [int(t) // 100 * 40 + int(t) % 100 for t in term.split("-")]
            a[v[0] : v[-1] + 1] = tag
    rules[key] = a


def metrics(y, p):
    tn, fp, fn, tp = np.bincount(2 * y + p, minlength=4).tolist()
    return dict(
        tn=tn,
        fp=fp,
        fn=fn,
        tp=tp,
        BA=round(50 * (tn / (tn + fp) + tp / (tp + fn)), 2),
        precision=round(100 * tp / (tp + fp), 2),
        recall=round(100 * tp / (tp + fn), 2),
    )


D = {}
results = {}
for e in (11, 12):
    r, k, g, h = inputs(e)
    frames = list(records(f"frames{e}.csv"))
    V = defaultdict(Counter)
    seen = set()
    for j, t in enumerate(records(f"index{e}.csv")):
        b, x, z, f, i = map(
            int, [t[a] for a in ("sheet", "row", "column", "frame", "input_row")]
        )
        assert j == 1600 * b + 40 * x + z and i not in seen
        seen.add(i)
        val = {-1: "?", 0: "0", 1: "1"}[rules[e, b][40 * x + z]]
        if i < 0:
            assert -i == f and frames[f - 1]["detections"] == "0"
            val = "no_pose"
        else:
            assert all(r[i][c] == t[c] for c in ("frame", "pose", "track"))
            row = r[i]
            row["before"] = val
            decision = changes.get((e, row["frame"], row["pose"]))
            if decision:
                assert decision["consecutive"] == val
                val = decision["decision"]
            row["visual"] = val
        V[f][val] += 1
    assert len(V) == len(frames) and len(seen) == len(r) + sum(
        v["no_pose"] for v in V.values()
    )
    old = {
        (a["frame"], a["pose"]): a["label"]
        for a in records("reviews.csv")
        if int(a["episode"]) == e
    }

    def num(x):
        return -1 if x == "?" else int(x)

    y = np.array([num(r[i]["visual"]) for i in k])
    audit = np.array([num(old.get((r[i]["frame"], r[i]["pose"]), "?")) for i in k])
    D[e] = r, k, g, h, V, frames, y, audit
for e in (11, 12):
    r, k, g, h, V, frames, y, audit = D[e]
    _, _, G, H, _, _, Y, A = D[23 - e]
    out = results[e] = dict(
        tiles=sum(sum(v.values()) for v in V.values()),
        poses=len(r),
        visual=dict(sum(V.values(), Counter())),
        usable=int(sum(y >= 0)),
        positive=int(sum(y == 1)),
    )
    old_y = np.array([int(r[i]["before"]) if r[i]["before"] != "?" else -1 for i in k])
    RR, KK = D[23 - e][:2]
    before = np.array(
        [int(RR[i]["before"]) if RR[i]["before"] != "?" else -1 for i in KK]
    )

    def fit(y0, h1, h2):
        ix = np.flatnonzero(y0 >= 0)
        return train_model(G, h1, ix, y0[ix])(g, h2)

    baseline = fit(before, H, h)
    updated = fit(Y, H, h)
    native = fit(
        Y, np.load(f"hog{23-e}.npy").astype(float), np.load(f"hog{e}.npy").astype(float)
    )
    # Compare to previous predictions against identical adjudicated references.
    probs = {
        "prior": baseline,
        "corrected": updated,
        "native": native,
        "temporal": smooth(r, k, updated),
        "combined": smooth(r, k, (updated + native) / 2),
    }
    from sklearn.ensemble import HistGradientBoostingClassifier

    def design(g, h, hh, mat):
        return np.c_[g, h @ mat[0], hh @ mat[1]]

    HH = np.load(f"hog{23-e}.npy").astype(float)
    hh = np.load(f"hog{e}.npy").astype(float)
    mat = [np.linalg.eigh(np.cov(v.T))[1][:, -16:] for v in (H, HH)]
    X = design(G, H, HH, mat)
    xt = design(g, h, hh, mat)
    clf = HistGradientBoostingClassifier(
        max_iter=100,
        max_leaf_nodes=15,
        min_samples_leaf=65,
        learning_rate=0.065,
        l2_regularization=3,
        early_stopping=False,
        random_state=11,
        class_weight="balanced",
    )
    clf.fit(X[Y >= 0], Y[Y >= 0])
    tree = clf.predict_proba(xt)[:, 1]
    probs["tree"] = smooth(r, k, tree)
    probs["ensemble"] = smooth(r, k, (tree + updated) / 2)
    use = y >= 0
    for name, v in probs.items():
        z = (v >= 0.5).astype(int)
        out[name] = metrics(y[use], z[use])
        out[name]["F1"] = round(
            200
            * out[name]["tp"]
            / (2 * out[name]["tp"] + out[name]["fp"] + out[name]["fn"]),
            2,
        )
        q = use & (old_y == y)
        out[name]["unchanged_BA"] = metrics(y[q], z[q])["BA"]
        print(e, name, out[name], flush=True)
    prior = (baseline >= 0.5).astype(int)
    prob = probs["tree"]
    p = (prob >= 0.5).astype(int)
    counts = Counter()
    status = Counter()
    for j, i in enumerate(k):
        r[i].update(
            probability=round(prob[j], 7),
            down=int(p[j]),
            prior=int(prior[j]),
            earlier_review="?" if audit[j] < 0 else int(audit[j]),
        )
        counts[int(r[i]["frame"])] += int(p[j])
    with open(f"labels{e}.csv", "w", newline="") as f:
        w = csv.DictWriter(
            f, list(dict.fromkeys(list(r[0]) + ["prior", "earlier_review"]))
        )
        w.writeheader()
        w.writerows(r)
    with open(f"timeline{e}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "frame",
                "pts_ms",
                "detections",
                "tracked",
                "linked",
                "scored",
                "down",
                "visual_down",
                "visual_level",
                "unclear",
                "visual_status",
            ]
        )
        for a in frames:
            n = int(a["frame"])
            v = V[n]
            assert sum(v.values()) == max(1, int(a["detections"]))
            label = (
                "no_pose"
                if v["no_pose"]
                else "down_visible" if v["1"] else "unclear" if v["?"] else "level_up"
            )
            status[label] += 1
            w.writerow(
                list(a.values())[:6] + [counts[n], v["1"], v["0"], v["?"], label]
            )
    out.update(
        frames=dict(status),
        scored=len(k),
        flags=int(sum(p)),
        flag_frames=sum(v > 0 for v in counts.values()),
    )
    print(e, out["usable"], out["positive"], out["flags"], out["flag_frames"])
Path("results.json").write_text(json.dumps(results, indent=2))
