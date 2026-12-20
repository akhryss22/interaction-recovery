"""Track every eligible pose in consecutive MediaPipe detections, then classify posture."""

import csv, json, math, collections, numpy as np
from pathlib import Path


def read(name):
    with open(name, encoding="utf-8-sig") as f:
        yield from csv.DictReader(f)


def fit(e):
    train = [
        r
        for r in read("sample.csv")
        if r["status"] == "usable" and int(r["episode"]) != e
    ]
    X = np.array([[float(r["nose_shoulders"]), float(r["nose_ear"])] for r in train])
    y = np.array([int(r["down"]) for r in train])
    m = X.mean(0)
    sd = X.std(0)
    z = np.c_[np.ones(len(y)), (X - m) / sd]
    beta = np.zeros(3)
    for _ in range(1000):
        g = z.T @ (1 / (1 + np.exp(-z @ beta)) - y) / len(y)
        beta -= 0.1 * (g + 0.1 * np.r_[0, beta[1:]])

    def predict(x):
        t = beta[0] + ((x - m) / sd) @ beta[1:]
        return 1 / (1 + math.exp(-max(-50, min(50, t))))

    return predict


def width(p):
    return abs(p[3][0] - p[4][0])


def feature(p):
    n, l, r, s, t = p[:5]
    ear = max([l, r], key=lambda a: a[2])
    w = width(p)
    if min(a[2] for a in (n, s, t, ear)) < 0.5 or w <= 50:
        return None
    return [(n[1] - (s[1] + t[1]) / 2) / w, (n[1] - ear[1]) / w]


def dist(a, b):
    scale = max(100, (width(a) + width(b)) / 2)
    return sum(math.dist(a[i][:2], b[i][:2]) for i in [0, 3, 4]) / (3 * scale)


def associate(old, new):
    # Require a reciprocal nearest match with clear separation in both directions.
    pairs = {(i, j): dist(p, q) for i, p in old.items() for j, q in new.items()}
    links = {}
    for (i, j), v in pairs.items():
        if v > 0.48:
            continue
        if all(c > v + 0.10 for (k, l), c in pairs.items() if (k == i) != (l == j)):
            links[j] = i
    return links


def run(e):
    predict = fit(e)
    last = {}
    idx = 0
    length = collections.Counter()
    counts = collections.Counter()
    prev = -1
    labels = {
        int(r["frame"]): r
        for r in read("sample.csv")
        if r["status"] == "usable" and int(r["episode"]) == e
    }
    conf = [0] * 4
    with open(f"frames{e}.csv", "w", newline="") as f, open(
        f"poses{e}.csv", "w", newline=""
    ) as g:
        fw = csv.writer(f)
        pw = csv.writer(g)
        fw.writerow("frame pts_ms reset detections tracked linked scored down".split())
        pw.writerow(
            "frame pose track linked nose_x nose_y Lx Ly Rx Ry probability down".split()
        )
        for n, r in enumerate(read(f"Landmarks {e}.csv"), 1):
            t = int(r["time_ms"]) + 105
            assert n == int(r["frame0"]) + 1 and t > prev
            prev = t
            reset = int(float(r["change"]) >= 25)
            det = json.loads(r["landmarks"])
            assert len(det) == int(r["poses"])
            eligible = {
                j: p
                for j, p in enumerate(det)
                if min(p[i][2] for i in (0, 3, 4)) >= 0.5
            }
            links = associate({} if reset else last, eligible)
            current = {}
            scored = down = 0
            for j, p in enumerate(det):
                tid = ""
                if j in eligible:
                    if j not in links:
                        idx += 1
                    tid = links.get(j, idx)
                    assert tid not in current
                    current[tid] = p
                    length[tid] += 1
                x = feature(p)
                prob = flag = ""
                if x is not None:
                    prob = predict(x)
                    flag = int(prob >= 0.5)
                    scored += 1
                    down += flag
                    if (
                        n in labels
                        and abs(p[0][0] - float(labels[n]["anchor_x"])) <= 100
                    ):
                        a = labels[n]
                        assert np.allclose(
                            x, [float(a["nose_shoulders"]), float(a["nose_ear"])]
                        )
                        conf[2 * int(a["down"]) + flag] += 1
                pw.writerow(
                    [
                        n,
                        j,
                        tid,
                        int(j in links),
                        *[v for k in (0, 3, 4) for v in p[k][:2]],
                        round(prob, 6) if prob != "" else "",
                        flag,
                    ]
                )
            last = current
            fw.writerow([n, t, reset, len(det), len(current), len(links), scored, down])
            counts.update(
                dict(
                    frames=1,
                    resets=reset,
                    detected_frames=int(bool(det)),
                    detections=len(det),
                    track_frames=int(bool(current)),
                    tracked=len(current),
                    linked=len(links),
                    linked_frames=int(bool(links)),
                    scored_frames=int(scored > 0),
                    scored=scored,
                    down=down,
                    down_frames=int(down > 0),
                )
            )
    assert n == {11: 31970, 12: 31980}[e] and sum(conf) == len(labels)
    counts.update(
        dict(
            tracks=idx,
            multiframe=sum(v > 1 for v in length.values()),
            longest=max(length.values()),
        )
    )
    assert counts["tracked"] == counts["linked"] + idx
    print(e, dict(counts), "TN FP FN TP", conf)
    return dict(counts, confusion=conf)


summary = {e: run(e) for e in [11, 12]}
Path("summary.json").write_text(json.dumps(summary, indent=2))
