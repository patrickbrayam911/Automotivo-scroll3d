import cv2, json, os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = '/tmp/claude-1000/s/568014029479/scratchpad/emb'
d = json.load(open(f'{S}/tracks.json'))
VALID = {'carA': (21, 101), 'suv': (76, 92), 'cream': (81, 95), 'white': (28, 44)}
# emblem size relative to tracked box (w, h)
REL = {'carA': (.40, .42), 'suv': (.40, .42), 'cream': (.40, .42), 'white': (.40, .42)}
SIGN_TEXT = '--blank' not in sys.argv

def smoothed(bx, lo, hi, k=2):
    ks = [i for i in range(lo, hi + 1) if str(i) in bx]
    arr = {i: np.array(bx[str(i)]) for i in ks}
    out = {}
    for i in ks:
        win = [arr[j] for j in range(i - k, i + k + 1) if j in arr]
        out[i] = np.mean(win, axis=0)
    return out

boxes = {n: smoothed(d['boxes'][n], *VALID[n]) for n in VALID}
boxes['sign'] = {int(k): v for k, v in json.load(open(f'{S}/sign_sm.json')).items()}
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def fix_emblem(img, b, rel):
    x, y, w, h = map(float, b); cx, cy = x + w / 2, y + h / 2
    ax, ay = w * rel[0] / 2, h * rel[1] / 2
    m = np.zeros(img.shape[:2], np.uint8)
    cv2.ellipse(m, (int(round(cx)), int(round(cy))), (max(2, int(ax)), max(2, int(ay))), 0, 0, 360, 255, -1)
    m = cv2.dilate(m, np.ones((3, 3), np.uint8))
    out = cv2.inpaint(img, m, 4, cv2.INPAINT_TELEA)
    # feather + match the soft focus of the surroundings
    out = np.where(m[..., None] > 0, cv2.GaussianBlur(out, (3, 3), 0), out)
    return out

def fix_sign(img, e):
    cx, cy, A, Bv, ang = map(float, e)
    ax, ay = A / 2, Bv / 2                      # outer plaque semi-axes
    w = A
    m = np.zeros(img.shape[:2], np.uint8)
    cv2.ellipse(m, (int(round(cx)), int(round(cy))), (max(2, int(ax * .82)), max(2, int(ay * .74))), ang, 0, 360, 255, -1)
    out = cv2.inpaint(img, m, 5, cv2.INPAINT_TELEA)
    ring = np.zeros_like(m); cv2.ellipse(ring, (int(cx), int(cy)), (max(2, int(ax * .9)), max(2, int(ay * .85))), ang, 0, 360, 255, -1)
    px = img[ring > 0].reshape(-1, 3); lum = px.mean(1); navy = np.median(px[lum < np.percentile(lum, 45)], 0)
    fill = np.zeros_like(img); fill[:] = navy
    g = np.linspace(1.10, .92, img.shape[0])[:, None, None]
    fill = np.clip(fill * g, 0, 255).astype(np.uint8)
    soft = cv2.GaussianBlur(m, (0, 0), max(1, w / 120)).astype(np.float32)[..., None] / 255
    out = (out * (1 - soft) + fill * soft).astype(np.uint8)
    if SIGN_TEXT and w > 30:
        # "Go Imports" in the page's cream, sized to the plaque
        H = int(ay * 2 * .62); pil = Image.new('L', (int(ax * 2), int(ay * 2)), 0)
        dr = ImageDraw.Draw(pil); fs = max(6, int(H * .78))
        f = ImageFont.truetype(FONT, fs)
        while dr.textlength('Go Imports', font=f) > ax * 2 * .74 and fs > 6:
            fs -= 1; f = ImageFont.truetype(FONT, fs)
        dr.text((ax, ay), 'Go Imports', font=f, fill=255, anchor='mm')
        pil = pil.filter(ImageFilter.GaussianBlur(max(.4, w / 260)))
        a = np.asarray(pil, np.float32)[..., None] / 255 * .92
        x0, y0 = int(cx - ax), int(cy - ay)
        hh, ww = a.shape[:2]
        ys, xs = max(0, y0), max(0, x0); ye, xe = min(img.shape[0], y0 + hh), min(img.shape[1], x0 + ww)
        if ye > ys and xe > xs:
            cream = np.array([220, 231, 243], np.float32)  # BGR of #F3E7DC
            reg = out[ys:ye, xs:xe].astype(np.float32); aa = a[ys - y0:ye - y0, xs - x0:xe - x0]
            out[ys:ye, xs:xe] = (reg * (1 - aa) + cream * aa).astype(np.uint8)
    return out

def process(i, img):
    for n, bb in boxes.items():
        if i in bb:
            img = fix_sign(img, bb[i]) if n == 'sign' else fix_emblem(img, bb[i], REL[n])
    return img

os.makedirs(f'{S}/dv_fix', exist_ok=True); os.makedirs(f'{S}/cn_fix', exist_ok=True)
for n in range(193):
    img = cv2.imread(f'{S}/dv/{n:03d}.png')
    if n >= 140: img = process(n - 140, img)
    cv2.imwrite(f'{S}/dv_fix/{n:03d}.png', img)
for n in range(121):
    img = cv2.imread(f'{S}/cn/{n:03d}.png')
    i = 52 if n == 0 else 53 + n - 1           # conn frame 0 == dive frame 192
    img = process(i, img)
    cv2.imwrite(f'{S}/cn_fix/{n:03d}.png', img)
print('ok')
