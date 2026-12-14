# Draws a made-up "lens" badge on a pure black background (own work, not a real brand).
import numpy as np, cv2, math
S = 4; N = 150                                   # draw at 4x, downsample for smooth edges
img = np.zeros((N * S, N * S, 3), np.uint8)
c = (N * S // 2, N * S // 2)
hexa = np.array([[c[0] + 70 * S * math.cos(math.pi / 6 + k * math.pi / 3), c[1] + 70 * S * math.sin(math.pi / 6 + k * math.pi / 3)] for k in range(6)], np.int32)
cv2.fillPoly(img, [hexa], (150, 120, 20))                       # teal hexagon (BGR)
cv2.polylines(img, [hexa], True, (230, 220, 200), 5 * S)         # light rim
cv2.circle(img, c, 40 * S, (245, 245, 245), -1)                  # white lens
cv2.circle(img, c, 30 * S, (40, 140, 245), -1)                   # orange iris
cv2.circle(img, c, 15 * S, (60, 40, 30), -1)                     # dark pupil (still brighter than the mask threshold)
cv2.circle(img, (c[0] - 8 * S, c[1] - 9 * S), 6 * S, (255, 255, 255), -1)   # highlight
img = cv2.resize(img, (N, N), interpolation=cv2.INTER_AREA)
cv2.imwrite('lens_logo.png', img)
