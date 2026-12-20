import numpy as np, csv, json
from pathlib import Path


def records(f):
    with open(f, encoding="utf-8-sig") as g:
        yield from csv.DictReader(g)


def inputs(e):
    rows = list(records(f"poses{e}.csv"))
    landmarks = [json.loads(r["landmarks"]) for r in records(f"Landmarks {e}.csv")]
    geo = []
    keys = []
    tracks = []
    for i, r in enumerate(rows):
        if r["down"] == "":
            continue
        f = int(r["frame"])
        k = int(r["pose"])
        n, a, b, l, t = landmarks[f - 1][k][:5]
        ear = max((a, b), key=lambda u: u[2])
        w = abs(l[0] - t[0])
        cx = (l[0] + t[0]) / 2
        cy = (l[1] + t[1]) / 2
        # signed heights and orientation-invariant lateral offsets
        geo.append(
            [
                (n[1] - cy) / w,
                (n[1] - ear[1]) / w,
                (n[1] - (a[1] + b[1]) / 2) / w,
                abs(n[0] - cx) / w,
                abs(a[0] - b[0]) / w,
                abs(a[1] - b[1]) / w,
                abs(n[0] - ear[0]) / w,
                abs(l[1] - t[1]) / w,
                min(a[2], b[2]),
                n[2],
                np.log(w),
            ]
        )
        keys.append(i)
        tracks.append(int(r["track"]))
    g = np.array(geo)
    h = np.load(f"blocks{e}.npy").astype(float)
    assert len(h) == len(g)
    # Fit appearance representation on every eligible view of the training episode.
    u = np.array(tracks)
    seq = np.arange(len(u))
    order = np.lexsort((seq, u))
    ids = u[order]
    lo = np.maximum.accumulate(np.where(np.r_[True, ids[:-1] != ids[1:]], seq, 0))
    hi = np.minimum.accumulate(
        np.where(np.r_[ids[:-1] != ids[1:], True], seq, len(u) - 1)[::-1]
    )[::-1]
    v = g[order, :3]
    s = np.vstack([np.zeros(3), v.cumsum(axis=0)])
    L = np.maximum(lo, seq - 3)
    H = np.minimum(hi, seq + 3) + 1
    avg = (s[H] - s[L]) / (H - L)[:, None]
    tmp = np.zeros((len(g), 6))
    tmp[order] = np.c_[avg, v - avg]
    return rows, np.array(keys), np.c_[g, tmp], h


def train_model(g, h, idx, y):
    # Training-episode-only PCA. All scored views enter the unsupervised step.
    mu = h.mean(0)
    mat = np.linalg.eigh(np.cov(h.T))[1][:, -12:]

    def feat(a, b):
        return np.c_[a, (b - mu) @ mat]

    x = feat(g, h)
    m = x.mean(0)
    sd = np.maximum(x.std(0), 1e-5)

    def design(a):
        return np.c_[np.ones(len(a)), np.clip((a - m) / sd, -3, 3)]

    X = design(x[idx])
    beta = np.zeros(X.shape[1])
    weights = np.where(y == 1, 0.5 / y.mean(), 0.5 / (1 - y.mean()))
    sigmoid = lambda t: 1 / (1 + np.exp(-np.clip(t, -35, 35)))
    for step in range(800):
        residual = weights * (sigmoid(X @ beta) - y)
        beta -= 0.12 * (X.T @ residual / len(y) + 0.035 * np.r_[0, beta[1:]])
    return lambda a, b: sigmoid(design(feat(a, b)) @ beta)
