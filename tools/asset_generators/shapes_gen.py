# Draws shape_detect_matching/shapes_sheet.jpg: flat shapes on slightly textured paper (own work).
import numpy as np, cv2, math
rng = np.random.default_rng(7)
W, H = 820, 520
img = np.full((H, W, 3), 246, np.float32)
img += rng.normal(0, 2.5, (H, W, 1))                     # paper grain
yy, xx = np.mgrid[0:H, 0:W]
img -= (10 * (xx / W) + 6 * (yy / H))[..., None]          # soft light falloff
def poly(cx, cy, r, n, rot=0):
    return np.array([[cx + r * math.cos(rot + 2 * math.pi * k / n), cy + r * math.sin(rot + 2 * math.pi * k / n)] for k in range(n)], np.int32)
def rect(cx, cy, w, h, ang):
    return cv2.boxPoints(((cx, cy), (w, h), ang)).astype(np.int32)
# BGR colours
shapes = [
    ('fill', poly(110, 130, 75, 3, -math.pi / 2), (60, 90, 200)),       # triangle, red-brown
    ('fill', rect(305, 130, 115, 115, 0), (110, 70, 30)),               # square, navy
    ('fill', rect(510, 130, 170, 90, -12), (40, 140, 60)),              # rotated rectangle, green
    ('fill', poly(712, 130, 68, 5, -math.pi / 2), (150, 60, 120)),      # pentagon, purple
    ('fill', poly(110, 385, 68, 6), (30, 110, 190)),                    # hexagon, orange
    ('circle', (305, 385, 64), (130, 120, 20)),                         # circle, teal
    ('line', rect(510, 385, 120, 120, 20), (50, 50, 50)),               # outlined rotated square
    ('fill', poly(712, 385, 70, 8, math.pi / 8), (40, 40, 170)),        # octagon, red
]
for kind, g, col in shapes:
    if kind == 'fill': cv2.fillPoly(img, [g], col, cv2.LINE_AA)
    elif kind == 'line': cv2.polylines(img, [g], True, col, 7, cv2.LINE_AA)
    else: cv2.circle(img, g[:2], g[2], col, -1, cv2.LINE_AA)
img = cv2.GaussianBlur(img, (3, 3), 0) + rng.normal(0, 1.5, (H, W, 3))
cv2.imwrite('shapes_sheet.jpg', np.clip(img, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88])
