# Custom OpenCV.js build: standard modules + contrib `rapid` + `rgbd` (LINEMOD, depth processing, RGB-D odometry) + `dpm` + calibration + two-view and stereo geometry

The official `opencv.js` (https://docs.opencv.org/4.10.0/opencv.js) covers most examples in this repository.
Several examples need functions that the official build leaves out, so this folder contains a reproducible
recipe for a custom build. The result is committed at
[`../rapid_3d_tracking/opencv_rapid.js`](../rapid_3d_tracking/opencv_rapid.js), so you can use it without building anything.

| Added | Functions | Used by |
|---|---|---|
| contrib module `rapid` (silhouette-based 3D object tracking) | `rapid_Rapid`, `rapid_OLSTracker`, `rapid_GOSTracker` (+ `compute`, `clearState`), `rapid_drawWireframe`, `rapid_drawSearchLines`, `rapid_drawCorrespondencies`, `rapid_extractControlPoints`, `rapid_extractLineBundle`, `rapid_findCorrespondencies`, `rapid_convertCorrespondencies` | `rapid_3d_tracking/` |
| `calib3d` two-view geometry | `findEssentialMat`, `findFundamentalMat`, `recoverPose`, `decomposeEssentialMat`, `triangulatePoints`, `computeCorrespondEpilines` | `structure_from_motion/` |
| `calib3d` camera calibration | `calibrateCamera` (+ `calibrateCameraExtended`, already in the official list), `findChessboardCorners`, `findChessboardCornersSB`, `drawChessboardCorners`, `getOptimalNewCameraMatrix`, and `cornerSubPix` (imgproc) | `camera_calibration/` |
| `calib3d` dense stereo | `stereoRectify`, `stereoRectifyUncalibrated`, `reprojectImageTo3D`, `validateDisparity`, `filterSpeckles`, classes `StereoSGBM`, `StereoBM` (+ base `StereoMatcher`: `compute` and the getters/setters) with the constants `StereoSGBM_MODE_SGBM/HH/SGBM_3WAY/HH4`, `StereoBM_PREFILTER_*`, `StereoMatcher_DISP_SCALE/DISP_SHIFT` | `structure_from_motion/` (dense clouds) |
| contrib module `rgbd`: LINEMOD (color-gradient template matching, `cv::linemod`) through the wrapper class `LinemodJS` | `new cv.LinemodJS(weakThreshold, numFeatures, strongThreshold, T0, T1)`, `addTemplate`, `match`, `getTemplateInfo`, `getTemplateFeatures`, `quantize`, `numTemplates`, `numTemplatesOf`, `numClasses`, `classIdAt`, `paddingMultiple`, `clear` | `linemod_rapid/` |
| contrib module `rgbd`: depth processing (bound directly, `rgbd_` prefix) | `rgbd_RgbdNormals`, `rgbd_DepthCleaner`, `rgbd_RgbdPlane`, `rgbd_RgbdOdometry` (photometric RGB-D visual odometry, `compute` -> success + 4x4 Rt), `rgbd_depthTo3d`, `rgbd_depthTo3dSparse`, `rgbd_rescaleDepth`, `rgbd_registerDepth`, `rgbd_warpFrame` | RGB-D pages |
| contrib module `dpm` (Deformable Part-based Models, cascade detector) through the wrapper class `DPMJS` | `new cv.DPMJS()`, `addModel(className, xmlText)`, `build`, `detect`, `minImageSize`, `numModels`, `classNameAt`, `clear` | DPM pages |

Everything else in the official build (core, imgproc, objdetect incl. ArUco, video, dnn, features2d, calib3d subset, photo)
is still included.

**Deliberately left out, for patent reasons** (the gallery only contains patent-unencumbered algorithms):
- rgbd's KinectFusion family (`kinfu::KinFu`, `colored_kinfu`, `large_kinfu`, `dynafu`): patented (see opencv_contrib
  `modules/rgbd/README.md`). The build sets `-DOPENCV_ENABLE_NONFREE=OFF` explicitly, so this code is not even compiled.
- rgbd's `ICPOdometry`, `RgbdICPOdometry` and `FastICPOdometry`: ICP registration of consecutive depth frames is claimed
  by Microsoft's US8401242B2 "Real-time camera tracking using depth maps" (active until 2031). They are compiled into
  the static library but not exported (the linker drops them). Only the photometric `RgbdOdometry`
  (Steinbrücker, Sturm & Cremers, "Real-time visual odometry from dense RGB-D images", ICCV Workshops 2011) is exported.
  `rgbd_Odometry.create(name)` (which could construct the ICP variants by name) is not exported either.

Base: OpenCV **4.10.0** + opencv_contrib **4.10.0**, unmodified upstream sources; only the build
configuration is changed (see below).

## Using it

The file is built with a current Emscripten, where the global `cv` is a **Promise**:

```html
<script src="opencv_rapid.js"></script>
<script>
  (async () => {
    cv = await cv;                       // wait for the WASM runtime
    const tracker = new cv.rapid_OLSTracker(pts3d, tris);   // C++ create() factories are JS constructors
    const score = tracker.compute(frame, 64, 20, K, rvec, tvec);
  })();
</script>
```

API notes for this build:
- `cv::rapid::*` is exposed with a `rapid_` prefix: `cv.rapid_OLSTracker`, `cv.rapid_drawWireframe`, ...
- `recoverPose`: JavaScript bindings cannot overload on argument types, only on argument count, so only the
  two-camera overload is available:
  `cv.recoverPose(pts1, pts2, K1, dist1, K2, dist2, E_out, R_out, t_out, cv.RANSAC, 0.999, 1.0, mask_out)`.
  It estimates the essential matrix itself and returns the number of inliers.
- `StereoSGBM` / `StereoBM`: the C++ `create()` factories are constructors, e.g.
  `new cv.StereoSGBM(minDisp, numDisp, blockSize, P1, P2, disp12MaxDiff, preFilterCap, uniquenessRatio, speckleWindowSize, speckleRange, cv.StereoSGBM_MODE_SGBM)`
  (all 11 arguments) and `new cv.StereoBM(numDisparities, blockSize)`; then `matcher.compute(left, right, disp16S)`.
  Checked on OpenCV's `aloeL.jpg` / `aloeR.jpg`: the SGBM disparity is bit-identical to Python `cv2` 4.10.
- `LinemodJS` (source: [`linemod_js/`](linemod_js/)): the constructor needs all 5 arguments
  (`new cv.LinemodJS(10, 63, 55, 5, 8)` = the defaults of `cv::linemod::getDefaultLINE()`: color gradients only, no depth).
  - `addTemplate(image, mask, classId)` -> template id, or -1 if the view has too few gradient features. `image` 8-bit
    1/3/4 channels, `mask` 8-bit, same size (non-zero = object).
  - `match(image, threshold, maxMatches = 10)` -> `CV_32F` Mat, one row per match, best first:
    `[x, y, similarity %, templateId, classIndex]`. `(x, y)` is where the top-left of the template's bounding box lands.
  - `getTemplateInfo(classId, id)` -> `[bbX, bbY, bbW, bbH, numFeatures, pyramidLevels]`: the bounding box in the
    training image. A point `p` of the training image therefore maps to `p - (bbX, bbY) + (x, y)` in the matched image.
  - `getTemplateFeatures(classId, id)` -> `CV_32S` Nx3 `[x, y, orientationLabel]`; `quantize(image)` -> colour-coded
    gradient orientations (what LINE sees).
  - Images are padded internally to a multiple of `paddingMultiple()` (80 for T = 5, 8), because linemod asserts that
    the image size is divisible by its sampling steps.
- Calibration pitfalls of the 4.10 JavaScript bindings (all checked; results identical to Python `cv2` 4.10 on
  OpenCV's `left01..14.jpg`: RMS 0.4087 px, fx 536.07, fy 536.02):
  - `cv.CALIB_FIX_K3` is **64**, which is `fisheye::CALIB_FIX_K3`: the generator flattens the `cv::fisheye` enum into the
    same names. For `calibrateCamera` use the numbers of `calib3d.hpp`: `CALIB_FIX_K1 = 32, K2 = 64, K3 = 128`,
    `CALIB_FIX_PRINCIPAL_POINT = 4`, `CALIB_ZERO_TANGENT_DIST = 8` (check any other `CALIB_*` constant before use).
  - `getOptimalNewCameraMatrix`: use the 5-argument form `(K, dist, size, alpha, newSize)`; the overloads with the
    `validPixROI` output take a `Rect*` that JavaScript cannot pass (the call aborts).
  - `CharucoBoard.matchImagePoints` is bound with a `MatVector` first argument, which selects the ArUco-marker path
    (and aborts for ChArUco corners), and `getChessboardCorners()` returns an unbound `vector<Point3f>`. For ChArUco
    corners compute the 3D points yourself: corner id `i` is at `((i % (X-1)) + 1, floor(i / (X-1)) + 1) * squareLength`.
  - `MatVector.push_back(m)` shares `m`'s pixel buffer: push a clone if you reuse `m` (e.g. the corners output of
    `findChessboardCorners` in a loop).
- `LinemodJS.match()` returns an empty Mat while **any** template is larger than the image minus
  `paddingMultiple()` (80 px for T = 5, 8) in either direction (LINEMOD's search span would be negative): don't add
  templates of views that close.
- C++ exceptions are disabled: a failed `CV_Assert` aborts the call with a `RuntimeError` (the module stays usable).
  Check inputs before calling (LinemodJS and DPMJS do that themselves and returns an empty Mat / -1 instead).

### rgbd: depth processing and RGB-D odometry (`rgbd_` prefix, bound directly)

Conventions: depth images are `CV_32FC1` in metres (NaN or 0 = no measurement) or `CV_16UC1` in millimetres (Kinect
style, 0 = invalid); `K` is a 3x3 `CV_64F` (or `CV_32F`) camera matrix; points are `CV_32FC3` (x right, y down, z forward).
These classes are bound as they are, so **wrong types abort** (CV_Assert): check types and sizes in JavaScript first.
The C++ `create()` factories are JavaScript constructors; trailing arguments with defaults may be omitted.

| JavaScript | Notes |
|---|---|
| `cv.rgbd_rescaleDepth(in, cv.CV_32F, out, depthFactor = 1000)` | 16U (mm) -> 32F metres, 0 -> NaN. TUM-style PNGs: `depthFactor = 5000`. |
| `cv.rgbd_depthTo3d(depth, K, points3d, mask?)` | depth -> organised `CV_32FC3` cloud (same rows/cols). |
| `cv.rgbd_depthTo3dSparse(depth, K, uv, points3d)` | `uv`: Nx1 `CV_32FC2` pixel list -> Nx1 `CV_32FC3`. |
| `new cv.rgbd_RgbdNormals(rows, cols, cv.CV_32F, K, windowSize = 5, method)`; `.apply(points3d, normals)` | `method`: `cv.RgbdNormals_RGBD_NORMALS_METHOD_FALS` (default), `_SRI`, `_LINEMOD`. FALS/SRI take the `CV_32FC3` points, **LINEMOD takes the depth image**. Output `CV_32FC3` unit normals (pointing to the camera). `windowSize` 1, 3, 5 or 7; `rows`/`cols` must match the input. |
| `new cv.rgbd_RgbdPlane(cv.RgbdPlane_RGBD_PLANE_METHOD_DEFAULT, blockSize, minSize, threshold, sensorErrorA = 0, B = 0, C = 0)`; `.apply(points3d, normals, mask, coeffs)` / `.apply1(points3d, mask, coeffs)` | `mask` `CV_8UC1`: plane index per pixel, 255 = none. `coeffs` Nx4 `CV_32F` `(a, b, c, d)`, `ax+by+cz+d = 0`, unit normal. `apply1` = the overload without normals (the generator renames it). Region growing over blocks: one physical plane can come out as two entries (e.g. split by a corner); merge by coefficients if needed. Typical: `(…, 40, 1600, 0.01)` for 320x240 in metres. |
| `new cv.rgbd_DepthCleaner(depthType, windowSize = 5, cv.DepthCleaner_DEPTH_CLEANER_NIL)`; `.apply(depth, cleaned)` | `depthType` `cv.CV_16U` / `CV_32F` / `CV_64F` = type of the input depth. Only the NIL method exists (a Kinect-noise-model bilateral-like filter); expect a small effect. |
| `cv.rgbd_warpFrame(image, depth, mask, Rt, K, distCoeffs, warpedImage, warpedDepth?, warpedMask?)` | Re-renders a frame from another pose (`Rt` 4x4 `CV_64F`, `mask` may be an empty Mat, `distCoeffs` an empty Mat). Good to visualise odometry. |
| `cv.rgbd_registerDepth(Kdepth, Krgb, distRgb, Rt, depth, new cv.Size(w, h), registered, dilate = false)` | Depth camera -> external (colour) camera. Output `CV_32F` metres; `dilate = true` closes small holes. |
| `new cv.rgbd_RgbdOdometry(K, minDepth = 0, maxDepth = 4, maxDepthDiff = 0.07, iterCounts = [], minGradientMagnitudes = [], maxPointsPart = 0.07, transformType = cv.Odometry_RIGID_BODY_MOTION)` | `iterCounts` / `minGradientMagnitudes`: plain JS arrays, one entry per pyramid level (e.g. `[7, 7, 7, 10]`, `[12, 5, 3, 1]`). **Raise `maxDepth` for rooms** (the default is 4 m; with the default the TUM office sequence and the synthetic room below fail). Also `getMaxTranslation`/`setMaxTranslation` (m, default 0.15) and `getMaxRotation`/`setMaxRotation` (degrees, default 15): a larger frame-to-frame motion is reported as failure. |
| `odom.compute(srcGray, srcDepth, srcMask, dstGray, dstDepth, dstMask, Rt, initRt?)` -> `bool` | Images `CV_8UC1`, depths `CV_32FC1` metres, masks `CV_8UC1` or empty Mats. `Rt`: 4x4 `CV_64F` with `X_dst = Rt * X_src` (camera coordinates). To chain: `T_world_from_cam_k+1 = T_world_from_cam_k * inv(Rt)`. |

```js
const K = cv.matFromArray(3, 3, cv.CV_64F, [fx, 0, cx, 0, fy, cy, 0, 0, 1]);
const depthM = new cv.Mat(); cv.rgbd_rescaleDepth(depth16U, cv.CV_32F, depthM, 5000);     // TUM PNG -> metres
const pts = new cv.Mat(), normals = new cv.Mat();
cv.rgbd_depthTo3d(depthM, K, pts);
const rn = new cv.rgbd_RgbdNormals(depthM.rows, depthM.cols, cv.CV_32F, K, 5, cv.RgbdNormals_RGBD_NORMALS_METHOD_FALS);
rn.apply(pts, normals);
const planes = new cv.rgbd_RgbdPlane(cv.RgbdPlane_RGBD_PLANE_METHOD_DEFAULT, 40, 1600, 0.01);
const labels = new cv.Mat(), coeffs = new cv.Mat(); planes.apply(pts, normals, labels, coeffs);
const odom = new cv.rgbd_RgbdOdometry(K, 0, 8);                      // maxDepth 8 m
const Rt = new cv.Mat(), none = new cv.Mat();
const ok = odom.compute(prevGray, prevDepthM, none, gray, depthM, none, Rt);   // Rt.data64F: row-major 4x4
```

Checked (probe page, Emscripten build, 320x240):
- synthetic tilted plane: `depthTo3d` residual 1e-7 m; normals mean angle error 0.052° (FALS, 9 ms), 0.022° (LINEMOD, 0.6 ms),
  0.049° (SRI, 60 ms); `rescaleDepth` 16U mm -> 32F matches to the 0.5 mm quantisation.
- synthetic textured room (3 planes) rendered from two poses 2.1° / 62 mm apart: `RgbdOdometry(K, 0, 10)` recovers the motion
  to 0.05° / 3 mm in 6-8 ms (with the default `maxDepth` 4 m it returns `false`); `warpFrame` and `registerDepth` reproduce the
  second view's depth to 3 mm mean; `RgbdPlane` finds the floor, side wall and back wall (normals within 0.06°, offsets
  within 3 mm; the back wall comes out as 2 entries) in 2 ms.
- TUM fr3/long_office_household (the 320x240 subset in `../rgbd_processing/`): 20 consecutive pairs all succeed in 4-16 ms each;
  relative pose error 9 mm / 0.56° per pair (true motion 14 mm / 0.67°); frames 0 -> 20 chained with step 5:
  end error 7.7 mm / 1.6° over 271 mm / 5.1° of motion (step 1: 42 mm / 1.8°).

### dpm: Deformable Part-based Models (`DPMJS`, source: [`dpm_js/`](dpm_js/))

`cv::dpm::DPMDetector::create()` takes model *file names* and `detect()` fills a `std::vector<ObjectDetection>`; neither
can be bound, so `DPMJS` takes the model XML as **text**, writes it into Emscripten's in-memory file system itself
(`/dpm_js/<n>_<class>.xml`, no FS API needed on the page) and returns a plain Mat.

| JavaScript | Notes |
|---|---|
| `new cv.DPMJS()` | |
| `addModel(className, xmlText)` -> `bool` | A cascade model from opencv_extra `testdata/cv/dpm/VOC2007_Cascade/` (`inriaperson.xml` 271 KB, `car.xml`, `cat.xml`, … ~0.8 MB each). Returns `false` for text that is not such a model (all the nodes `CascadeModel::deserialize` reads must be present). A file that passes that check but is truncated/corrupt still **aborts** in OpenCV's XML parser: fetch the whole file. |
| `build()` -> `bool` | Loads all added models (otherwise done by the next `detect`). ~20-200 ms per model. |
| `detect(image)` -> `CV_32F` Nx6 | Rows `[x, y, width, height, score, classIndex]`, best score first, after OpenCV's per-class non-maximum suppression. `image`: 8-bit, 1/3/4 channels (RGBA from a canvas is fine; not modified). Boxes can extend past the image border (negative x/y). Only detections above the model's own threshold are returned; scores are not comparable across classes. Empty Mat when there is no model or the image is smaller than `minImageSize()`. |
| `minImageSize()` | Shorter image side the models need (76 px for the VOC2007 cascades). Smaller images would abort in DPM's feature pyramid, so `detect` returns an empty Mat instead. |
| `numModels()`, `classNameAt(i)`, `clear()` | `classIndex` in `detect` = index into the models in `addModel` order. |

```js
const dpm = new cv.DPMJS();
dpm.addModel('person', await (await fetch('models/inriaperson.xml')).text());
const img = cv.imread(canvas);                      // RGBA
const det = dpm.detect(img);                         // CV_32F Nx6
for (let i = 0; i < det.rows; i++) {
  const [x, y, w, h, score, cls] = det.data32F.subarray(i * 6, i * 6 + 6);
  cv.rectangle(img, new cv.Point(x, y), new cv.Point(x + w, y + h), [0, 255, 0, 255], 2);
}
det.delete();
```

Checked: `inriaperson.xml` on OpenCV's `basketball1.png` (640x480): 1 person, box (25, 77, 130x390), score 0.96, 0.5-0.6 s;
`car.xml` on opencv_extra `cars.png` (450x450): 23 cars, best 1.63, ~1.0 s; `cat.xml` on `cat.png` (375x500): 4 boxes, best
score -0.90 (the cat), ~1.3 s; two models (person + car) on `cars.png`: 23 cars, 0 persons. On `messi5.jpg` (548x342) the
person model finds nothing: the INRIA root filter needs people about 100+ px tall. DPM is CPU-heavy (single thread in
WASM): plan on ~1 s per model per 0.2 MP, i.e. a still-image demo, or a downscaled frame every few seconds, not live video.

**Memory:** the WASM heap is capped at 1 GB, and a `DPMJS` keeps its feature pyramid and filter responses (hundreds of MB)
until it is deleted. Two models in one `DPMJS`, or one detector per model kept alive, abort the runtime at 640 px; a single
model aborts on its own above about 0.55 MP. Keep detectors short-lived (create, `addModel`, `build`, `detect`, `delete` per
model; setup is 60-90 ms) and keep input below about 0.5 MP. The DPM demo does this, and restarts its worker if the runtime
aborts anyway.

## Rebuilding

Requirements: Emscripten (`emcc` on the PATH), CMake, Python 3, git. Then:

```bash
./build.sh            # clones opencv + opencv_contrib 4.10.0 into ./work, builds, copies the result
```

Files:
- [`build.sh`](build.sh): the whole recipe.
- [`opencv_js_rapid.config.py`](opencv_js_rapid.config.py): the JS export whitelist. It is the upstream
  `platforms/js/opencv_js.config.py` of 4.10.0 plus the `rapid`, `rgbd` and `dpm` dictionaries, `cornerSubPix`, and the
  `calib3d` functions and stereo classes listed above.
- [`linemod_js/`](linemod_js/): the LinemodJS wrapper (C++, Apache-2.0).
- [`dpm_js/`](dpm_js/): the DPMJS wrapper (C++, Apache-2.0).

To try a build without replacing the committed file: `OUT=/tmp/opencv_test.js ./build.sh /path/to/workdir`
(the copy to `OUT` is atomic: written to `OUT.tmp`, then renamed).

What `build.sh` changes compared to a stock `build_js.py` run, and why:
1. Copies `opencv_contrib/modules/rapid` into an extra-modules folder and changes `WRAP python` to `WRAP python js`,
   because upstream only generates Python bindings for this module.
2. OpenCV 4.10 compiles the JS bindings with `-std=c++11`. Current Emscripten's embind requires C++17, so the build
   switches it to C++17 (`modules/js/CMakeLists.txt`, plus `-DCMAKE_CXX_STANDARD=17`).
3. Removes `-s DEMANGLE_SUPPORT=1`, a link setting that current Emscripten rejects.
4. Adds two `typedef`s in `modules/js/src/core_bindings.cpp` (`OLSTracker`, `Rapid`), because the binding generator
   writes those return types without their `cv::rapid::` namespace. Typedefs are used instead of
   `using namespace cv::rapid`, because `cv::rapid::Tracker` would clash with `cv::Tracker`.
5. Copies `opencv_contrib/modules/rgbd` into the extra-modules folder (`WRAP python js`) and adds the wrapper
   [`linemod_js/linemod_js.hpp`](linemod_js/linemod_js.hpp) as `include/opencv2/rgbd/linemod_js.hpp` and
   [`linemod_js/linemod_js.cpp`](linemod_js/linemod_js.cpp) as `src/linemod_js.cpp`. The binding generator then binds
   `cv::LinemodJS` like any other class (only that class of rgbd is in the whitelist). Why a wrapper:
   `linemod::Detector::match()` returns `std::vector<linemod::Match>`, `addTemplate()` takes `std::vector<Mat>` sources
   and a `Rect*` output, and the detector is built from `std::vector<Ptr<Modality>>`; embind has no registered types for
   those, so the generated code would not compile or would not be callable. The depth-processing classes and functions of
   `cv::rgbd` are bound directly (whitelist), which needs five more `typedef`s in `core_bindings.cpp` (`RgbdNormals`,
   `DepthCleaner`, `RgbdPlane`, `Odometry`, `RgbdOdometry`) for the same reason as step 4. The ICP odometries are compiled
   but not exported (patent, see above); KinectFusion & co. are not compiled (`OPENCV_ENABLE_NONFREE=OFF`).
   A few rgbd enum constants (`Odometry_*`, `RgbdNormals_*`, `VolumeType_*`, ...) are emitted by the generator anyway; they are harmless.
7. Copies `opencv_contrib/modules/dpm` into the extra-modules folder (`WRAP python js`) and adds the wrapper
   [`dpm_js/dpm_js.hpp`](dpm_js/dpm_js.hpp) as `include/opencv2/dpm/dpm_js.hpp` and [`dpm_js/dpm_js.cpp`](dpm_js/dpm_js.cpp)
   as `src/dpm_js.cpp`; only `cv::DPMJS` is exported.
8. Passes `-DOPENCV_ENABLE_NONFREE=OFF` explicitly (patented code stays out even if a cached CMake value said otherwise).
9. Passes `-sSINGLE_FILE_BINARY_ENCODE=0`, so the WASM is embedded as base64. The newer default embeds raw
   bytes in a JS string, which breaks when the script is not decoded as UTF-8 (for example a page without
   `<meta charset="utf-8">`).

Build tested with Emscripten 6.0.12 on macOS. Output: one 11.5 MB file (11,529,403 bytes, WASM embedded as base64). Previous builds: 11,299,077 bytes (rapid + LINEMOD + calibration + stereo, without the rgbd depth API and dpm), 10.9 MB (without rgbd/calibration/stereo). The rgbd depth API + dpm add 230 KB.

Regression check of the current build (rgbd depth API + dpm added), every page that loads `opencv_rapid.js`, old (11,299,077 bytes) vs new file, same browser: identical numbers on `camera_calibration/index.html` (chessboard sample RMS 0.4087 px, fx 536.07, fy 536.02, per-view errors; rendered ChArUco sample RMS 0.2095 px, fx 620.77) and `index.barebones.html`; `structure_from_motion/index.html` (2007 points / 9 cameras, densify 63922 points), `index.barebones.html` (683 points), `pipeline.html` (2453 points / 6 cameras, rms 0.262 px, 113590 dense points, same ground-truth errors) and `pipeline.barebones.html` (2630 points / 10 cameras); `rapid_3d_tracking/index.html` rendered GOS benchmark (60 frames: 8.5 mm mean, identical) and the OLS video benchmark (frames 0 / 45 / 90: 6.7 / 6.6 / 9.1 px with both; after the first loss near frame 121-127 the runs differ from run to run with either file because of video seeking), `index.barebones.html` (lost at frame 111 every loop with both); `linemod_rapid/index.html` (first 150 frames: detection at frame 0 with 11.3 px corner error with both, loss between frames 113 and 122 varying from run to run with either file) and `index.barebones.html` (same tracking/search pattern).

Earlier regression check (rgbd LINEMOD + calibration build, same pages, old vs new file): `rapid_3d_tracking/` OLS on the cookie-box video gives the same hand-checked corner errors (6.7 / 6.6 / 9.1 px) and loses track between frames 115 and 127 with both files (the exact frame varies from run to run with video seeking); the rendered-scene benchmark (GOS, 60 frames) is identical (2.6 mm mean); `structure_from_motion/index.html` gives 2110 points / 9 cameras and `pipeline.html` 2453 points / 6 cameras, rms 0.26 px, with both files.

## Licences

OpenCV and opencv_contrib are Apache-2.0. RAPID / OLS / GOS are implementations of published methods:
Harris & Stennett 1990 and Drummond & Cipolla 2002 (RAPID), Seo et al. 2014 (OLS), Wang et al. 2015 (GOS).
LINEMOD / LINE: Hinterstoisser et al., "Gradient Response Maps for Real-Time Detection of Texture-Less Objects", TPAMI 2012
(opencv_contrib rgbd implementation, Apache-2.0 + the BSD licence of Willow Garage, copied to `../rapid_3d_tracking/LICENSE-rgbd-linemod-WillowGarage.md`; it also covers the rgbd depth code). SGBM: Hirschmüller 2008.
rgbd normals: FALS and SRI after Badino, Huber, Park & Kanade, "Fast and accurate computation of surface normals from range images", ICRA 2011, and the LINEMOD normals of Hinterstoisser et al.; planes: block region growing loosely after Poppinga et al. (IROS 2008) and Xiao et al. (2011); RGB-D odometry: Steinbrücker, Sturm & Cremers 2011. `rgbd/src/odometry.cpp` and `utils.cpp` are also under the BSD licence of Anatoly Baksheev (`LICENSE_KinectFusion.md` of opencv_contrib, a copyright licence; the KinectFusion algorithm is not in this build), copied to `../rapid_3d_tracking/LICENSE-rgbd-KinectFusion-Baksheev.md`.
DPM: Felzenszwalb, Girshick, McAllester & Ramanan, "Object Detection with Discriminatively Trained Part Based Models", TPAMI 2010; cascade: Felzenszwalb, Girshick & McAllester, CVPR 2010. The opencv_contrib `dpm` sources carry OpenCV's 3-clause BSD licence (Copyright (C) 2015, Itseez Inc.), copied to `../rapid_3d_tracking/LICENSE-dpm-Itseez.md`. The trained VOC2007 / INRIA models (opencv_extra) are not part of the build.
