#!/usr/bin/env python3
"""Regenerates README.md from the gallery (index.html): one section per gallery section, one entry per tile
with its thumbnail (thumbs/*.jpg, made by tools/thumbnails.mjs), description, tags and links.
Usage:  python3 tools/build_readme.py
"""
import html, os, re, subprocess

# Highlights shown as a grid at the top of the README: (page, caption). Images are uniform 16:10 crops of the gallery
# thumbnails, written to thumbs/showcase/ with ffmpeg (cover-scale, then centre crop).
SHOWCASE = [   # (page, caption, zoom: 1 = whole thumbnail, > 1 = tighter centre crop)
    ('structure_from_motion/pipeline.html', 'Multi-view 3D reconstruction', 1.45),
    ('curved_image_tracking/index.html', 'Curved image tracking', 1),
    ('rgbd_processing/index.html', 'RGB-D processing and odometry', 1),
    ('aruco_markers/arucoPoseThreejs.html', 'ArUco marker pose + three.js', 1),
    ('dpm_detection/index.html', 'Object detection with DPM', 1),
    ('deformable_tracking/deformableTracking.html', 'Deformable surface tracking', 1),
]

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PAGES = 'https://akbartus.github.io/OpenCV-Examples-in-JavaScript/'

src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
text = lambda s: html.unescape(re.sub(r'<[^>]+>', '', s)).strip()

sections = []
for m in re.finditer(r'<h2 class="section-title">(.*?)</h2>\s*<div class="grid">(.*?)</div>\s*(?=<h2|<footer|</body|<p)', src, re.S):
    tiles = []
    for t in re.finditer(r'<a class="tile" href="([^"]+)">(.*?)</a>', m.group(2), re.S):
        href, body = t.group(1), t.group(2)
        title = text(re.search(r'<b>(.*?)</b>', body, re.S).group(1))
        desc = text(re.search(r'<span>(.*?)</span>', body, re.S).group(1))
        tags = [text(x) for x in re.findall(r'<span class="tag">(.*?)</span>', body)]
        thumb = 'thumbs/' + href[:-5].replace('/', '__') + '.jpg'
        bare = href[:-5] + '.barebones.html'
        tiles.append((href, title, desc, tags, thumb if os.path.exists(os.path.join(ROOT, thumb)) else None,
                      bare if os.path.exists(os.path.join(ROOT, bare)) else None))
    sections.append((text(m.group(1)), tiles))

n = sum(len(t) for _, t in sections)

def showcase_md():
    os.makedirs(os.path.join(ROOT, 'thumbs', 'showcase'), exist_ok=True)
    cells = []
    for href, cap, zoom in SHOWCASE:
        name = href[:-5].replace('/', '__') + '.jpg'
        src_img, dst = os.path.join(ROOT, 'thumbs', name), os.path.join(ROOT, 'thumbs', 'showcase', name)
        if not os.path.exists(src_img): continue
        if True:   # cheap: always rebuild, so zoom changes apply
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src_img, '-vf',
                            f'scale={round(480 * zoom)}:{round(300 * zoom)}:force_original_aspect_ratio=increase,crop=480:300', '-q:v', '3', dst], check=True)
        cells.append(f'<td align="center" width="33%"><a href="{PAGES}{href}"><img src="thumbs/showcase/{name}" '
                     f'alt="{cap}"></a><br><sub><b>{cap}</b></sub></td>')
    rows = ['<tr>' + ''.join(cells[i:i + 3]) + '</tr>' for i in range(0, len(cells), 3)]
    return '<table>\n' + '\n'.join(rows) + '\n</table>'
out = [f"""# OpenCV.js Examples

Computer vision that runs entirely in the browser: **{n} self-contained examples** with plain HTML, CSS, JavaScript and
[OpenCV.js](https://docs.opencv.org/4.10.0/opencv.js) (WebAssembly). No build step, no server-side code, no framework.
Every example has a built-in real sample image or video, so it works without a camera; the webcam examples can also use
your camera.

**Live gallery:** {PAGES}

{showcase_md()}

Each page has a **"&lt;/&gt; Show code"** button that opens a *barebones* version of the demo: one short HTML file
(HTML + one `<style>` + one `<script>` + OpenCV.js, nothing else) with numbered comments, which you can copy, save and
open in a browser.

> [!IMPORTANT]
> **For learning only.** These examples are educational material: they show how computer-vision methods work, step by
> step, on sample data. They are not products and are not intended, tested or supported for commercial or production
> use. Before using any part of this repository in a commercial product, check the licences, patents and third-party
> rights yourself; see [Intended use](#intended-use).

## Contents
""" + '\n'.join(f"- [{s}](#{re.sub(r'[^a-z0-9 -]', '', s.lower()).replace(' ', '-')}) ({len(t)})" for s, t in sections) + """
- [Running locally](#running-locally) · [Intended use](#intended-use) · [GitHub Pages](#publishing-with-github-pages) · [Custom OpenCV.js build](#custom-opencvjs-build) · [Repository layout](#repository-layout) · [Credits and licences](#credits-and-licences)
"""]

for name, tiles in sections:
    out.append(f"\n## {name}\n")
    for href, title, desc, tags, thumb, bare in tiles:
        img = f'<img src="{thumb}" width="240" align="right" alt="{html.escape(title)}">\n\n' if thumb else ''
        links = f"[Open demo]({PAGES}{href}) · [page source]({href})" + (f" · [barebones code]({bare})" if bare else '')
        out.append(f"### {title}\n\n{img}{desc}.\n\n*{' · '.join(tags)}* — {links}\n<br clear=\"right\">\n")

out.append(f"""
## Running locally

The pages load OpenCV.js and sample media with `fetch` / `<video>`, so open them through a local web server, not
as `file://` URLs. The server should support HTTP range requests (needed for seeking in the sample videos):

```bash
npx http-server -p 8080 -c-1
```

then open http://localhost:8080/. (`python3 -m http.server` also works for most pages, but it does not support range
requests, so the frame-by-frame video demos may not seek.) Camera access needs `localhost` or HTTPS.

## Publishing with GitHub Pages

Settings → Pages → *Deploy from a branch* → branch `main`, folder `/ (root)` → Save. After a minute the gallery is at
{PAGES}. Everything is static; the custom OpenCV.js build (about 11 MB) is served from the repository.

## Custom OpenCV.js build

Most examples use the official `https://docs.opencv.org/4.10.0/opencv.js`. The 3D-vision examples (RAPID / OLS / GOS
tracking, LINEMOD, structure from motion with dense stereo, camera calibration) need functions the official build leaves
out. A prebuilt file is included: [`rapid_3d_tracking/opencv_rapid.js`](rapid_3d_tracking/opencv_rapid.js) (OpenCV 4.10.0 +
opencv_contrib 4.10.0: `rapid`, `rgbd` LINEMOD via a small wrapper, calibration, two-view geometry, StereoSGBM). The recipe,
patches and API notes are in [`custom_opencv_build/`](custom_opencv_build/README.md). In this build `cv` is a Promise:

```js
cv = await cv;
```

## Repository layout

- one folder per topic, each with `<demo>.html` and `<demo>.barebones.html` plus its sample media
- `assets/` — shared style (`style.css`), page chrome and the Show-code panel (`ui.js`), saved camera intrinsics (`calibration.js`), shared models and videos
- `thumbs/` — gallery thumbnails, regenerated with `node tools/thumbnails.mjs`
- `tools/` — thumbnail and README generators, scripts that drew the generated sample images
- `custom_opencv_build/` — how `opencv_rapid.js` is built
- `third_party_licenses/` — licence texts of MIT-licensed projects whose media or ideas are used

## Intended use

This repository is a learning resource: for studying, teaching and experimenting with computer vision in the browser.

- **Not for commercial or production use.** The demos are written to be read and understood, not to be relied on. They
  come with no warranty and no guarantee of accuracy, robustness, security or performance, and they have not been tested
  on every browser or device.
- **Not for decisions about people.** The person-detection, number-plate and similar demos only illustrate algorithms. Do not use them to identify, track or monitor people.
- **Patents.** Some computer-vision methods are or were patented in some countries. Methods known to be under active
  patents (for example KinectFusion, ICP depth-camera tracking, surface matching and OpenCV's "non-free" algorithms)
  are deliberately left out of this repository and of its custom OpenCV.js build.
  This is not a patent clearance and not legal advice: commercial users must do their own check.
- **Media licences.** Sample images and videos keep their own licences (CC0, CC BY, CC BY-SA and others, listed in
  [CREDITS.md](CREDITS.md)). Some require attribution or share-alike, and photos of people can carry personality rights.
  Reuse them only under their own terms.
- **Trademarks.** Names of products or organisations are used only to describe them.

## Credits and licences

Code in this repository: MIT (see [LICENSE](LICENSE)). Sample images, videos and 3D models come from the OpenCV project,
Wikimedia Commons, the SmartDoc 2015 dataset, the Khronos glTF sample models and other openly licensed sources; every
file is listed with its author, licence and changes in **[CREDITS.md](CREDITS.md)**, and each page shows the credits for
its own media. The bundled OpenCV build is Apache-2.0 (its LINEMOD, RGB-D and DPM parts are BSD).

This project is not affiliated with or endorsed by OpenCV.org. OpenCV is a trademark of the Open Source Vision Foundation.

<sub>README generated from the gallery by `python3 tools/build_readme.py`.</sub>
""")
open(os.path.join(ROOT, 'README.md'), 'w', encoding='utf-8').write('\n'.join(out))
print('README.md:', n, 'examples in', len(sections), 'sections')
