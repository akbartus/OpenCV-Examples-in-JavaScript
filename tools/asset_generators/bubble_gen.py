# Generates photo-like bubble answer sheets (own work): flat sheet -> pencil marks -> perspective onto a table,
# shadow, lighting gradient, sensor noise, JPEG.
import numpy as np, cv2, math, sys
OPTS = 'ABCDE'
SHEETS = {'sheet1': 'CADEB', 'sheet2': 'CABEB', 'sheet3': 'AADCB', 'sheet4': 'CEDEA', 'sheet5': 'BACDE', 'sheet_blank': '     '}
SW, SH = 850, 1100
def flat_sheet(answers, rng):
    s = np.full((SH, SW), 250, np.float32)
    f = cv2.FONT_HERSHEY_SIMPLEX
    cv2.putText(s, 'Science quiz - answer sheet', (70, 70), f, 0.8, 60, 2, cv2.LINE_AA)
    cv2.putText(s, 'Name: ____________________   Class: ______', (70, 110), f, 0.6, 90, 1, cv2.LINE_AA)
    cv2.putText(s, 'Fill one circle per question completely with a pencil.', (70, 1040), f, 0.55, 110, 1, cv2.LINE_AA)
    rows = [200, 330, 460, 590, 720]
    xs = [250, 370, 490, 610, 730]
    R = 36
    for q, y in enumerate(rows):
        cv2.putText(s, str(q + 1), (150, y + 14), f, 1.1, 40, 3, cv2.LINE_AA)
        for j, x in enumerate(xs):
            cv2.circle(s, (x, y), R, 35, 4, cv2.LINE_AA)
            (tw, th), _ = cv2.getTextSize(OPTS[j], f, 0.9, 2)
            cv2.putText(s, OPTS[j], (x - tw // 2, y + th // 2), f, 0.9, 50, 2, cv2.LINE_AA)
            if answers[q] == OPTS[j]:
                # pencil fill: many short graphite strokes inside the circle
                mark = np.zeros_like(s)
                for k in range(260):
                    a = rng.uniform(0, 2 * math.pi); rr = R * 0.92 * math.sqrt(rng.uniform(0, 1))
                    px, py = x + rr * math.cos(a), y + rr * math.sin(a)
                    ang = rng.normal(0.6, 0.25); L = rng.uniform(8, 26)
                    p1 = (int(px - L * math.cos(ang)), int(py - L * math.sin(ang)))
                    p2 = (int(px + L * math.cos(ang)), int(py + L * math.sin(ang)))
                    cv2.line(mark, p1, p2, float(rng.uniform(0.5, 1.0)), 3, cv2.LINE_AA)
                circ = np.zeros_like(s); cv2.circle(circ, (x, y), R + 2, 1.0, -1, cv2.LINE_AA)
                mark = np.clip(mark, 0, 1) * cv2.GaussianBlur(circ, (5, 5), 0)
                s = s * (1 - 0.72 * mark) + rng.normal(0, 4, s.shape) * mark
    return s
def photo(sheet, rng, W=600, H=800):
    # table: dark, slightly textured
    base = rng.normal(0, 1, (H // 8, W // 8)).astype(np.float32)
    tex = cv2.resize(cv2.GaussianBlur(base, (0, 0), 1.5), (W, H)) * 6 + rng.normal(0, 3, (H, W))
    table = np.dstack([62 + tex, 70 + tex, 78 + tex]).astype(np.float32)   # BGR, grey-brown
    # where the sheet lands
    # a mildly tilted phone: small rotation, slight keystone (top edge a bit shorter), a few px of jitter
    w, h, ang = 372, 481, math.radians(rng.uniform(-5, 5))
    k = rng.uniform(0.01, 0.03)
    base = np.array([[-w / 2 * (1 - k), -h / 2], [w / 2 * (1 - k), -h / 2], [w / 2, h / 2], [-w / 2, h / 2]])
    R = np.array([[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]])
    c = (base @ R.T + [W / 2 + rng.uniform(-15, 15), H / 2 + rng.uniform(-10, 20)] + rng.normal(0, 3, (4, 2))).astype(np.float32)
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [SW, 0], [SW, SH], [0, SH]]), c)
    warped = cv2.warpPerspective(sheet, M, (W, H), flags=cv2.INTER_AREA)
    mask = cv2.warpPerspective(np.ones((SH, SW), np.float32), M, (W, H), flags=cv2.INTER_LINEAR)
    shadow = cv2.GaussianBlur(cv2.warpAffine(mask, np.float32([[1, 0, 6], [0, 1, 9]]), (W, H)), (0, 0), 8)
    table *= (1 - 0.45 * shadow)[..., None]
    paper_tint = np.array([0.96, 0.99, 1.0], np.float32)          # slightly warm paper (BGR)
    img = table * (1 - mask[..., None]) + (warped[..., None] * paper_tint) * mask[..., None]
    # lighting: brighter top-left, darker bottom-right, plus vignette
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    light = 1.04 - 0.22 * (0.6 * xx / W + 0.4 * yy / H) - 0.12 * (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2)
    img *= light[..., None]
    img = cv2.GaussianBlur(img, (0, 0), 0.7) + rng.normal(0, 2.5, img.shape)
    return np.clip(img, 0, 255).astype(np.uint8)
out = sys.argv[1] if len(sys.argv) > 1 else '.'
for i, (name, ans) in enumerate(SHEETS.items()):
    rng = np.random.default_rng(100 + i)
    cv2.imwrite(f'{out}/{name}.jpg', photo(flat_sheet(ans, rng), rng), [cv2.IMWRITE_JPEG_QUALITY, 85])
