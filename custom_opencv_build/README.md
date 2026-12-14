# Custom OpenCV.js build

A few examples need functions that the official
[`opencv.js`](https://docs.opencv.org/4.10.0/opencv.js) leaves out. This folder builds an OpenCV.js 4.10.0 that adds them.
The result is already committed as [`../rapid_3d_tracking/opencv_rapid.js`](../rapid_3d_tracking/opencv_rapid.js)
(one 11.5 MB file, WASM embedded), so you only need to build it if you want to change it.

Added to the standard module set:
- contrib `rapid`: 3D object tracking (`rapid_Rapid`, `rapid_OLSTracker`, `rapid_GOSTracker`, …)
- contrib `rgbd`: LINEMOD (`LinemodJS` wrapper) and depth processing (`rgbd_RgbdNormals`, `rgbd_RgbdPlane`,
  `rgbd_RgbdOdometry`, `rgbd_depthTo3d`, …)
- contrib `dpm`: Deformable Part Models (`DPMJS` wrapper)
- `calib3d`: camera calibration, two-view geometry and dense stereo (`calibrateCamera`, `findEssentialMat`,
  `recoverPose`, `triangulatePoints`, `StereoSGBM`, …)

In this build `cv` is a Promise:

```js
cv = await cv;
```

## Build

Requirements: [Emscripten](https://emscripten.org/docs/getting_started/downloads.html) (`emcc` on the PATH), CMake,
Python 3 and git.

```bash
cd custom_opencv_build
./build.sh
```

The script clones opencv and opencv_contrib 4.10.0 into `./work`, builds, and replaces
`../rapid_3d_tracking/opencv_rapid.js`. The first build takes a while; later builds reuse `./work`.

To build without replacing the committed file:

```bash
OUT=/tmp/opencv_test.js ./build.sh /path/to/workdir
```

## Rebuild after a change

- To export more functions or classes, add them to [`opencv_js_rapid.config.py`](opencv_js_rapid.config.py) (the export
  list), then run `./build.sh` again.
- The C++ wrappers are in [`linemod_js/`](linemod_js/) and [`dpm_js/`](dpm_js/); `build.sh` copies them into the
  contrib modules on every run.
- To start from a clean tree, delete `./work` and run `./build.sh`.

## Licences

OpenCV and opencv_contrib are Apache-2.0. The rgbd and dpm sources also carry BSD licences, copied next to the build in
[`../rapid_3d_tracking/`](../rapid_3d_tracking/) (`LICENSE-*.md`).
