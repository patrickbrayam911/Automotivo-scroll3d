import cv2, json, sys, numpy as np
S = '/tmp/claude-1000/s/568014029479/scratchpad/emb'
seq = [f'{S}/dv/{i:03d}.png' for i in range(140, 193)] + [f'{S}/cn/{i:03d}.png' for i in range(1, 121)]
def idx(kind, n): return (n - 140) if kind == 'dv' else 53 + (n - 1)
frames = [cv2.imread(p) for p in seq]

# targets: name -> (seed index, (x,y,w,h))
T = json.load(open(f'{S}/seeds.json'))

def run(seed_i, box, rng):
    tr = cv2.TrackerCSRT_create() if hasattr(cv2, 'TrackerCSRT_create') else cv2.legacy.TrackerCSRT_create()
    tr.init(frames[seed_i], tuple(int(v) for v in box))
    out = {}
    for i in rng:
        ok, b = tr.update(frames[i])
        if not ok: break
        out[i] = [float(v) for v in b]
    return out

res = {}
for name, (kind, n, box) in T.items():
    si = idx(kind, n)
    boxes = {si: box}
    boxes.update(run(si, box, range(si + 1, len(frames))))
    boxes.update(run(si, box, range(si - 1, -1, -1)))
    res[name] = {str(k): v for k, v in sorted(boxes.items())}
json.dump({'seq': seq, 'boxes': res}, open(f'{S}/tracks.json', 'w'))

# overlay sheet every 6th frame
col = [(255,0,255),(0,255,255),(0,255,0),(0,128,255),(255,255,0)]
thumbs = []
for i in range(0, len(frames), 6):
    im = frames[i].copy()
    for c, (name, bx) in enumerate(res.items()):
        if str(i) in bx:
            x, y, w, h = map(int, bx[str(i)]); cv2.rectangle(im, (x, y), (x + w, y + h), col[c % 5], 2)
    cv2.putText(im, str(i), (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)
    thumbs.append(cv2.resize(im, (320, 180)))
while len(thumbs) % 6: thumbs.append(np.zeros_like(thumbs[0]))
rows = [np.hstack(thumbs[r:r + 6]) for r in range(0, len(thumbs), 6)]
cv2.imwrite(f'{S}/track_sheet.png', np.vstack(rows))
print({k: (min(map(int, v)), max(map(int, v))) for k, v in res.items()})
