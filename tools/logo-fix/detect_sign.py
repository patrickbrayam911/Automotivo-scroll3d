import cv2, json, numpy as np
d = json.load(open('tracks.json')); tb = d['boxes']['sign']
def path(i): return f'dv/{140+i:03d}.png' if i <= 52 else f'cn/{i-52:03d}.png'

def detect(i, pc, pa, pb):
    im = cv2.imread(path(i)).astype(np.int16); B, G, R = im[..., 0], im[..., 1], im[..., 2]; lum = (B + G + R) / 3
    navy = ((B - R > 2) & (lum < 100)).astype(np.uint8) * 255
    k = max(3, int(pa / 14)) | 1
    navy = cv2.morphologyEx(navy, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    cnts, _ = cv2.findContours(navy, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    pts = []
    for c in cnts:
        if cv2.contourArea(c) < 6: continue
        m = cv2.moments(c); cx, cy = m['m10'] / max(m['m00'], 1e-6), m['m01'] / max(m['m00'], 1e-6)
        # keep blobs whose centre lies inside the predicted plaque, and that do not extend far outside it
        if ((cx - pc[0]) / (pa / 2)) ** 2 + ((cy - pc[1]) / (pb * 0.9)) ** 2 > 1.0: continue
        x, y, w, h = cv2.boundingRect(c)
        if w > pa * 1.3 or h > pb * 1.5: continue
        pts.append(c.reshape(-1, 2))
    if not pts: return None
    hull = cv2.convexHull(np.vstack(pts))
    if len(hull) < 5: return None
    (ex, ey), (a1, a2), ang = cv2.fitEllipse(hull)
    if a1 < a2: a1, a2 = a2, a1; ang += 90
    ang = ((ang + 90) % 180) - 90
    if not (0.7 < a1 / pa < 1.2) or not (1.6 < a1 / a2 < 3.8): return None
    return [ex, ey, a1 * 1.10, a2 * 1.12, ang]   # hull is the dark interior; grow to the ring

res = {}
def sweep(rng, seed):
    c, a, b = seed; vel = (0, 0, 1)
    for i in rng:
        pred = (c[0] + vel[0], c[1] + vel[1]); pa = a * vel[2]; pb = b * vel[2]
        r = detect(i, pred, pa * 1.05, pb * 1.1)
        if r is None: print('lost at', i); break
        res[i] = r
        nc = (r[0], r[1]); na, nb = r[2] / 1.10, r[3] / 1.12
        vel = (nc[0] - c[0], nc[1] - c[1], na / a); c, a, b = nc, na, nb

# seed from the clear frame 82 (conn 30): plaque interior ~ 164x64 around (470,218)
sweep(range(82, 124), ((470, 218), 150, 56))
sweep(range(81, 56, -1), ((470, 218), 150, 56))
json.dump(res, open('sign_ell.json', 'w'))
print(len(res), min(res), max(res))
for k in sorted(res)[::6]: print(k, [round(v, 1) for v in res[k]])
