# OpenCV.js Examples

Computer vision that runs entirely in the browser: **41 self-contained examples** with plain HTML, CSS, JavaScript and
[OpenCV.js](https://docs.opencv.org/4.10.0/opencv.js) (WebAssembly). No build step, no server-side code, no framework.
Every example has a built-in real sample image or video, so it works without a camera; the webcam examples can also use
your camera.

**Live gallery:** https://akbartus.github.io/OpenCV-Examples-in-JavaScript/

<table>
<tr><td align="center" width="33%"><a href="https://akbartus.github.io/OpenCV-Examples-in-JavaScript/structure_from_motion/pipeline.html"><img src="thumbs/showcase/structure_from_motion__pipeline.jpg" alt="Multi-view 3D reconstruction"></a><br><sub><b>Multi-view 3D reconstruction</b></sub></td><td align="center" width="33%"><a href="https://akbartus.github.io/OpenCV-Examples-in-JavaScript/curved_image_tracking/index.html"><img src="thumbs/showcase/curved_image_tracking__index.jpg" alt="Curved image tracking"></a><br><sub><b>Curved image tracking</b></sub></td><td align="center" width="33%"><a href="https://akbartus.github.io/OpenCV-Examples-in-JavaScript/rgbd_processing/index.html"><img src="thumbs/showcase/rgbd_processing__index.jpg" alt="RGB-D processing and odometry"></a><br><sub><b>RGB-D processing and odometry</b></sub></td></tr>
<tr><td align="center" width="33%"><a href="https://akbartus.github.io/OpenCV-Examples-in-JavaScript/aruco_markers/arucoPoseThreejs.html"><img src="thumbs/showcase/aruco_markers__arucoPoseThreejs.jpg" alt="ArUco marker pose + three.js"></a><br><sub><b>ArUco marker pose + three.js</b></sub></td><td align="center" width="33%"><a href="https://akbartus.github.io/OpenCV-Examples-in-JavaScript/dpm_detection/index.html"><img src="thumbs/showcase/dpm_detection__index.jpg" alt="Object detection with DPM"></a><br><sub><b>Object detection with DPM</b></sub></td><td align="center" width="33%"><a href="https://akbartus.github.io/OpenCV-Examples-in-JavaScript/deformable_tracking/deformableTracking.html"><img src="thumbs/showcase/deformable_tracking__deformableTracking.jpg" alt="Deformable surface tracking"></a><br><sub><b>Deformable surface tracking</b></sub></td></tr>
</table>

Each page has a **"&lt;/&gt; Show code"** button that opens a *barebones* version of the demo: one short HTML file
(HTML + one `<style>` + one `<script>` + OpenCV.js, nothing else) with numbered comments, which you can copy, save and
open in a browser.

> [!IMPORTANT]
> **For learning only.** These examples are educational material: they show how computer-vision methods work, step by
> step, on sample data. They are not products and are not intended, tested or supported for commercial or production
> use. Before using any part of this repository in a commercial product, check the licences, patents and third-party
> rights yourself; see [Intended use](#intended-use).

## Contents
- [Basics](#basics) (6)
- [Image processing](#image-processing) (8)
- [Detection & recognition](#detection--recognition) (12)
- [Tracking & AR](#tracking--ar) (6)
- [3D vision](#3d-vision) (7)
- [Video](#video) (2)
- [Running locally](#running-locally) · [Intended use](#intended-use) · [GitHub Pages](#publishing-with-github-pages) · [Custom OpenCV.js build](#custom-opencvjs-build) · [Repository layout](#repository-layout) · [Credits and licences](#credits-and-licences)


## Basics

### Loading OpenCV.js

<img src="thumbs/loading_opencvjs__loadingOpenCV.jpg" width="240" align="right" alt="Loading OpenCV.js">

Script tag plus Module.onRuntimeInitialized, then imread / imshow.

*Image* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/loading_opencvjs/loadingOpenCV.html) · [page source](loading_opencvjs/loadingOpenCV.html) · [barebones code](loading_opencvjs/loadingOpenCV.barebones.html)
<br clear="right">

### Loading OpenCV.js dynamically

<img src="thumbs/loading_opencvjs__loadingOpenCV2.jpg" width="240" align="right" alt="Loading OpenCV.js dynamically">

Inject the script on demand and wait for the runtime (module or Promise).

*Image* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/loading_opencvjs/loadingOpenCV2.html) · [page source](loading_opencvjs/loadingOpenCV2.html) · [barebones code](loading_opencvjs/loadingOpenCV2.barebones.html)
<br clear="right">

### Read and display an image

<img src="thumbs/reading_writing_img_video__readAndDisplayImg.jpg" width="240" align="right" alt="Read and display an image">

cv.imread → colour conversion → cv.imshow.

*Image* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/reading_writing_img_video/readAndDisplayImg.html) · [page source](reading_writing_img_video/readAndDisplayImg.html) · [barebones code](reading_writing_img_video/readAndDisplayImg.barebones.html)
<br clear="right">

### Displaying video

<img src="thumbs/reading_writing_img_video__displayingVideo.jpg" width="240" align="right" alt="Displaying video">

cv.VideoCapture on a video element or camera, frame by frame.

*Webcam* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/reading_writing_img_video/displayingVideo.html) · [page source](reading_writing_img_video/displayingVideo.html) · [barebones code](reading_writing_img_video/displayingVideo.barebones.html)
<br clear="right">

### Using trackbars

<img src="thumbs/reading_writing_img_video__usingTrackbars.jpg" width="240" align="right" alt="Using trackbars">

A range slider drives a live cv.addWeighted blend.

*Image* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/reading_writing_img_video/usingTrackbars.html) · [page source](reading_writing_img_video/usingTrackbars.html) · [barebones code](reading_writing_img_video/usingTrackbars.barebones.html)
<br clear="right">

### Region of interest

<img src="thumbs/region_of_interest__region_of_interest.jpg" width="240" align="right" alt="Region of interest">

mat.roi(rect): work on part of an image without copying it.

*Image* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/region_of_interest/region_of_interest.html) · [page source](region_of_interest/region_of_interest.html) · [barebones code](region_of_interest/region_of_interest.barebones.html)
<br clear="right">


## Image processing

### Adding images

<img src="thumbs/arithmetic_operations_on_images__addingImages.jpg" width="240" align="right" alt="Adding images">

Saturated per-pixel addition with cv.add.

*Image* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/arithmetic_operations_on_images/addingImages.html) · [page source](arithmetic_operations_on_images/addingImages.html) · [barebones code](arithmetic_operations_on_images/addingImages.barebones.html)
<br clear="right">

### Subtracting images

<img src="thumbs/arithmetic_operations_on_images__subtractingImages.jpg" width="240" align="right" alt="Subtracting images">

cv.subtract with negative values clamped to 0.

*Image* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/arithmetic_operations_on_images/subtractingImages.html) · [page source](arithmetic_operations_on_images/subtractingImages.html) · [barebones code](arithmetic_operations_on_images/subtractingImages.barebones.html)
<br clear="right">

### Image blending

<img src="thumbs/arithmetic_operations_on_images__imageBlending.jpg" width="240" align="right" alt="Image blending">

Weighted cross-fade with cv.addWeighted.

*Image* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/arithmetic_operations_on_images/imageBlending.html) · [page source](arithmetic_operations_on_images/imageBlending.html) · [barebones code](arithmetic_operations_on_images/imageBlending.barebones.html)
<br clear="right">

### Bitwise operations

<img src="thumbs/arithmetic_operations_on_images__bitwiseOperations.jpg" width="240" align="right" alt="Bitwise operations">

Paste a non-rectangular logo with masks and bitwise_and.

*Image* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/arithmetic_operations_on_images/bitwiseOperations.html) · [page source](arithmetic_operations_on_images/bitwiseOperations.html) · [barebones code](arithmetic_operations_on_images/bitwiseOperations.barebones.html)
<br clear="right">

### Background removal (GrabCut)

<img src="thumbs/background_removal__grabCutImage.jpg" width="240" align="right" alt="Background removal (GrabCut)">

Draw a box, refine with brushes, download a transparent cut-out.

*Image* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/background_removal/grabCutImage.html) · [page source](background_removal/grabCutImage.html) · [barebones code](background_removal/grabCutImage.barebones.html)
<br clear="right">

### Rectangle detection

<img src="thumbs/rectangle_detection_doc_scanner__rectDetectionImage.jpg" width="240" align="right" alt="Rectangle detection">

Find a page with Canny + contours and flatten it.

*Image* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/rectangle_detection_doc_scanner/rectDetectionImage.html) · [page source](rectangle_detection_doc_scanner/rectDetectionImage.html) · [barebones code](rectangle_detection_doc_scanner/rectDetectionImage.barebones.html)
<br clear="right">

### Document scanner

<img src="thumbs/rectangle_detection_doc_scanner__docScanner.jpg" width="240" align="right" alt="Document scanner">

Auto-detect the page, drag corners, warp and enhance.

*Image* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/rectangle_detection_doc_scanner/docScanner.html) · [page source](rectangle_detection_doc_scanner/docScanner.html) · [barebones code](rectangle_detection_doc_scanner/docScanner.barebones.html)
<br clear="right">

### Panorama stitching

<img src="thumbs/panorama_stitching__panoramaStitching.jpg" width="240" align="right" alt="Panorama stitching">

ORB matches, homographies and blending into one wide image.

*Image* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/panorama_stitching/panoramaStitching.html) · [page source](panorama_stitching/panoramaStitching.html) · [barebones code](panorama_stitching/panoramaStitching.barebones.html)
<br clear="right">


## Detection & recognition

### Shape detection

<img src="thumbs/shape_detect_matching__shapeDetectionImage.jpg" width="240" align="right" alt="Shape detection">

Contours + approxPolyDP name shapes by their corner count.

*Image* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/shape_detect_matching/shapeDetectionImage.html) · [page source](shape_detect_matching/shapeDetectionImage.html) · [barebones code](shape_detect_matching/shapeDetectionImage.barebones.html)
<br clear="right">

### Shape detection (live)

<img src="thumbs/shape_detect_matching__shapeDetectionWebcamera.jpg" width="240" align="right" alt="Shape detection (live)">

The same pipeline on every camera frame.

*Webcam* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/shape_detect_matching/shapeDetectionWebcamera.html) · [page source](shape_detect_matching/shapeDetectionWebcamera.html) · [barebones code](shape_detect_matching/shapeDetectionWebcamera.barebones.html)
<br clear="right">

### Template matching

<img src="thumbs/template_matching__templateMatchingImage.jpg" width="240" align="right" alt="Template matching">

matchTemplate + minMaxLoc find the best match.

*Image* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/template_matching/templateMatchingImage.html) · [page source](template_matching/templateMatchingImage.html) · [barebones code](template_matching/templateMatchingImage.barebones.html)
<br clear="right">

### Multiple template matches

<img src="thumbs/template_matching__templateMatchingMulti.jpg" width="240" align="right" alt="Multiple template matches">

Threshold the score map and merge overlapping hits.

*Image* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/template_matching/templateMatchingMulti.html) · [page source](template_matching/templateMatchingMulti.html) · [barebones code](template_matching/templateMatchingMulti.barebones.html)
<br clear="right">

### QR code reading

<img src="thumbs/qr_code_reading__QRCodeReadingImage.jpg" width="240" align="right" alt="QR code reading">

cv.QRCodeDetector locates and decodes a QR code.

*Image* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/qr_code_reading/QRCodeReadingImage.html) · [page source](qr_code_reading/QRCodeReadingImage.html) · [barebones code](qr_code_reading/QRCodeReadingImage.barebones.html)
<br clear="right">

### QR code reading (live)

<img src="thumbs/qr_code_reading__QRCodeReadingWebCam.jpg" width="240" align="right" alt="QR code reading (live)">

Decode QR codes from the camera in real time.

*Webcam* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/qr_code_reading/QRCodeReadingWebCam.html) · [page source](qr_code_reading/QRCodeReadingWebCam.html) · [barebones code](qr_code_reading/QRCodeReadingWebCam.barebones.html)
<br clear="right">

### ArUco markers

<img src="thumbs/aruco_markers__arucoMarkerDetectionImage.jpg" width="240" align="right" alt="ArUco markers">

Detect and identify ArUco markers in a photo.

*Image* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/aruco_markers/arucoMarkerDetectionImage.html) · [page source](aruco_markers/arucoMarkerDetectionImage.html) · [barebones code](aruco_markers/arucoMarkerDetectionImage.barebones.html)
<br clear="right">

### ArUco markers (live)

<img src="thumbs/aruco_markers__arucoMarkerDetectionWebCam.jpg" width="240" align="right" alt="ArUco markers (live)">

Marker detection on every camera frame.

*Webcam* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/aruco_markers/arucoMarkerDetectionWebCam.html) · [page source](aruco_markers/arucoMarkerDetectionWebCam.html) · [barebones code](aruco_markers/arucoMarkerDetectionWebCam.barebones.html)
<br clear="right">

### Live document detection

<img src="thumbs/rectangle_detection_doc_scanner__rectDetectionWebCamera.jpg" width="240" align="right" alt="Live document detection">

Find and flatten a sheet of paper in the camera image.

*Webcam* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/rectangle_detection_doc_scanner/rectDetectionWebCamera.html) · [page source](rectangle_detection_doc_scanner/rectDetectionWebCamera.html) · [barebones code](rectangle_detection_doc_scanner/rectDetectionWebCamera.barebones.html)
<br clear="right">

### Bubble sheet grading

<img src="thumbs/bubble_sheet_grading_paper__index.jpg" width="240" align="right" alt="Bubble sheet grading">

Optical mark recognition: warp, threshold, find and score bubbles.

*Image* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/bubble_sheet_grading_paper/index.html) · [page source](bubble_sheet_grading_paper/index.html) · [barebones code](bubble_sheet_grading_paper/index.barebones.html)
<br clear="right">

### Number plate recognition

<img src="thumbs/number_plate_recognition__anpr.jpg" width="240" align="right" alt="Number plate recognition">

Find the plate and read its characters.

*Image · Webcam* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/number_plate_recognition/anpr.html) · [page source](number_plate_recognition/anpr.html) · [barebones code](number_plate_recognition/anpr.barebones.html)
<br clear="right">

### Object detection with DPM

<img src="thumbs/dpm_detection__index.jpg" width="240" align="right" alt="Object detection with DPM">

Deformable part models (HOG root + part filters) find people, cars and bicycles in a photo.

*Image · Webcam · Custom build* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/dpm_detection/index.html) · [page source](dpm_detection/index.html) · [barebones code](dpm_detection/index.barebones.html)
<br clear="right">


## Tracking & AR

### CamShift tracking

<img src="thumbs/camshift_tracking__camShiftTracking.jpg" width="240" align="right" alt="CamShift tracking">

Hue histogram back-projection + CamShift follow a coloured object.

*Webcam* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/camshift_tracking/camShiftTracking.html) · [page source](camshift_tracking/camShiftTracking.html) · [barebones code](camshift_tracking/camShiftTracking.barebones.html)
<br clear="right">

### Planar image tracking

<img src="thumbs/image_tracking__planarImageTracking.jpg" width="240" align="right" alt="Planar image tracking">

ORB detection, optical-flow tracking and a pose for image-target AR.

*Webcam* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/image_tracking/planarImageTracking.html) · [page source](image_tracking/planarImageTracking.html) · [barebones code](image_tracking/planarImageTracking.barebones.html)
<br clear="right">

### Curved image tracking

<img src="thumbs/curved_image_tracking__index.jpg" width="240" align="right" alt="Curved image tracking">

Track a label wrapped around a can or bottle: ORB on a cylinder model, solvePnP and optical flow, with an AR overlay and a live unwrapped view.

*Video · Webcam* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/curved_image_tracking/index.html) · [page source](curved_image_tracking/index.html) · [barebones code](curved_image_tracking/index.barebones.html)
<br clear="right">

### Marker pose + three.js

<img src="thumbs/aruco_markers__arucoPoseThreejs.jpg" width="240" align="right" alt="Marker pose + three.js">

solvePnP on an ArUco marker drives a three.js camera.

*three.js* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/aruco_markers/arucoPoseThreejs.html) · [page source](aruco_markers/arucoPoseThreejs.html) · [barebones code](aruco_markers/arucoPoseThreejs.barebones.html)
<br clear="right">

### Road lane tracking

<img src="thumbs/lane_tracking__laneTracking.jpg" width="240" align="right" alt="Road lane tracking">

Detect and follow lane markings in dash-cam video.

*Video · Webcam* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/lane_tracking/laneTracking.html) · [page source](lane_tracking/laneTracking.html) · [barebones code](lane_tracking/laneTracking.barebones.html)
<br clear="right">

### Deformable surface tracking

<img src="thumbs/deformable_tracking__deformableTracking.jpg" width="240" align="right" alt="Deformable surface tracking">

Track a bending, non-rigid surface with a mesh.

*Webcam* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/deformable_tracking/deformableTracking.html) · [page source](deformable_tracking/deformableTracking.html) · [barebones code](deformable_tracking/deformableTracking.barebones.html)
<br clear="right">


## 3D vision

### 3D model tracking (RAPID/OLS/GOS)

<img src="thumbs/rapid_3d_tracking__index.jpg" width="240" align="right" alt="3D model tracking (RAPID/OLS/GOS)">

Track a known 3D model by its edges and colour statistics.

*Custom build* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/rapid_3d_tracking/index.html) · [page source](rapid_3d_tracking/index.html) · [barebones code](rapid_3d_tracking/index.barebones.html)
<br clear="right">

### Textured 3D tracking

<img src="thumbs/textured_3d_tracking__index.jpg" width="240" align="right" alt="Textured 3D tracking">

ORB 2D-3D matches + solvePnPRansac, optical-flow tracking and a Kalman filter; compared with RAPID on the same video.

*Video · three.js* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/textured_3d_tracking/index.html) · [page source](textured_3d_tracking/index.html) · [barebones code](textured_3d_tracking/index.barebones.html)
<br clear="right">

### Camera calibration

<img src="thumbs/camera_calibration__index.jpg" width="240" align="right" alt="Camera calibration">

Chessboard / ChArUco views → calibrateCamera → lens matrix and distortion; saved for the AR demos.

*Image · Webcam · Custom build* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/camera_calibration/index.html) · [page source](camera_calibration/index.html) · [barebones code](camera_calibration/index.barebones.html)
<br clear="right">

### LINEMOD detection + RAPID tracking

<img src="thumbs/linemod_rapid__index.jpg" width="240" align="right" alt="LINEMOD detection + RAPID tracking">

Find the object with gradient templates (LINEMOD), then track its edges with RAPID/OLS and re-detect on loss.

*Video · Custom build* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/linemod_rapid/index.html) · [page source](linemod_rapid/index.html) · [barebones code](linemod_rapid/index.barebones.html)
<br clear="right">

### Structure from motion

<img src="thumbs/structure_from_motion__index.jpg" width="240" align="right" alt="Structure from motion">

Essential matrix, relative pose and triangulated 3D points.

*Custom build · three.js* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/structure_from_motion/index.html) · [page source](structure_from_motion/index.html) · [barebones code](structure_from_motion/index.barebones.html)
<br clear="right">

### Multi-view reconstruction pipeline

<img src="thumbs/structure_from_motion__pipeline.jpg" width="240" align="right" alt="Multi-view reconstruction pipeline">

Match graph, incremental SfM, bundle adjustment, ICP merging and StereoSGBM dense cloud, checked against ground truth.

*Custom build · three.js* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/structure_from_motion/pipeline.html) · [page source](structure_from_motion/pipeline.html) · [barebones code](structure_from_motion/pipeline.barebones.html)
<br clear="right">

### RGB-D processing

<img src="thumbs/rgbd_processing__index.jpg" width="240" align="right" alt="RGB-D processing">

Depth to 3D point cloud, surface normals, plane segmentation and dense visual odometry on a real Kinect sequence, checked against motion-capture ground truth.

*Custom build · three.js* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/rgbd_processing/index.html) · [page source](rgbd_processing/index.html) · [barebones code](rgbd_processing/index.barebones.html)
<br clear="right">


## Video

### Background removal in video (MOG2)

<img src="thumbs/background_removal__backgroundSubtractionMOG2.jpg" width="240" align="right" alt="Background removal in video (MOG2)">

Per-pixel background model separates moving people from the scene.

*Video* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/background_removal/backgroundSubtractionMOG2.html) · [page source](background_removal/backgroundSubtractionMOG2.html) · [barebones code](background_removal/backgroundSubtractionMOG2.barebones.html)
<br clear="right">

### Real-time invisibility cloak

<img src="thumbs/invisibility_cloak__invisibilityCloak.jpg" width="240" align="right" alt="Real-time invisibility cloak">

Record the background, then a cloth of one colour turns invisible (Lab colour mask, hole filling, feathered blending).

*Webcam · Sample* — [Open demo](https://akbartus.github.io/OpenCV-Examples-in-JavaScript/invisibility_cloak/invisibilityCloak.html) · [page source](invisibility_cloak/invisibilityCloak.html) · [barebones code](invisibility_cloak/invisibilityCloak.barebones.html)
<br clear="right">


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
https://akbartus.github.io/OpenCV-Examples-in-JavaScript/. Everything is static; the custom OpenCV.js build (about 11 MB) is served from the repository.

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
