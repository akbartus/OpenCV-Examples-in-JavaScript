#!/usr/bin/env bash
# Builds a custom opencv.js = the standard OpenCV.js 4.10.0 module set + contrib "rapid"
# (silhouette-based 3D object tracking: RAPID, OLS and GOS trackers) + contrib "rgbd" (LINEMOD through the
# LinemodJS wrapper, normals, planes, depth cleaning, visual odometry) + contrib "dpm" (DPMJS wrapper)
# + extra calib3d functions (camera calibration, two-view geometry, stereo).
#
# Requirements: Emscripten (emcc on PATH), CMake, Python 3, git.
# Usage:  ./build.sh [workdir]       (default workdir: ./work)
# Output: ../rapid_3d_tracking/opencv_rapid.js   (single file, WASM embedded)
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
WORK="${1:-$HERE/work}"
VERSION=4.10.0
mkdir -p "$WORK"
cd "$WORK"

[ -d opencv ]         || git clone --depth 1 --branch "$VERSION" https://github.com/opencv/opencv.git opencv
[ -d opencv_contrib ] || git clone --depth 1 --branch "$VERSION" https://github.com/opencv/opencv_contrib.git opencv_contrib

# Only the rapid module is taken from contrib. Upstream it is wrapped for Python only,
# so enable the JavaScript wrapper too.
mkdir -p extra_modules
rm -rf extra_modules/rapid
cp -R opencv_contrib/modules/rapid extra_modules/rapid
sed -i.bak 's/WRAP python)/WRAP python js)/' extra_modules/rapid/CMakeLists.txt
grep -q 'WRAP python js' extra_modules/rapid/CMakeLists.txt

# contrib "rgbd". LINEMOD (cv::linemod) cannot be bound by embind (std::vector<linemod::Match> outputs,
# std::vector<Mat> sources, std::vector<Ptr<Modality>>), so a small wrapper class cv::LinemodJS (linemod_js/ in
# this folder) is added to the module. The depth API (RgbdNormals, DepthCleaner, RgbdPlane, depthTo3d,
# rescaleDepth, registerDepth, warpFrame, the photometric RgbdOdometry) is bound directly (see the config).
# Not exported for patent reasons: the ICP odometries (US8401242B2) and KinectFusion and its variants (the latter
# are only compiled with OPENCV_ENABLE_NONFREE, which stays OFF).
rm -rf extra_modules/rgbd
cp -R opencv_contrib/modules/rgbd extra_modules/rgbd
sed -i.bak 's/WRAP python)/WRAP python js)/' extra_modules/rgbd/CMakeLists.txt
grep -q 'WRAP python js' extra_modules/rgbd/CMakeLists.txt
cp "$HERE/linemod_js/linemod_js.hpp" extra_modules/rgbd/include/opencv2/rgbd/linemod_js.hpp
cp "$HERE/linemod_js/linemod_js.cpp" extra_modules/rgbd/src/linemod_js.cpp

# contrib "dpm" (Deformable Part-based Models). DPMDetector::create() reads model files and detect() returns
# std::vector<ObjectDetection>, so only the wrapper class cv::DPMJS (dpm_js/) is exported.
rm -rf extra_modules/dpm
cp -R opencv_contrib/modules/dpm extra_modules/dpm
sed -i.bak 's/WRAP python)/WRAP python js)/' extra_modules/dpm/CMakeLists.txt
grep -q 'WRAP python js' extra_modules/dpm/CMakeLists.txt
mkdir -p extra_modules/dpm/include/opencv2/dpm
cp "$HERE/dpm_js/dpm_js.hpp" extra_modules/dpm/include/opencv2/dpm/dpm_js.hpp
cp "$HERE/dpm_js/dpm_js.cpp" extra_modules/dpm/src/dpm_js.cpp


# OpenCV 4.10 compiles the JS bindings with -std=c++11, but embind in current Emscripten needs C++17.
grep -q 'add_definitions("-std=c++17")' opencv/modules/js/CMakeLists.txt || \
  sed -i.bak 's/add_definitions("-std=c++11")/add_definitions("-std=c++17")/' opencv/modules/js/CMakeLists.txt

# -s DEMANGLE_SUPPORT was removed from Emscripten (it is now a hard error at link time).
sed -i.bak 's/ -s DEMANGLE_SUPPORT=1//' opencv/modules/js/CMakeLists.txt

# The binding generator writes Ptr<OLSTracker> / Ptr<Rapid> without the cv::rapid:: namespace.
# Make those names visible (typedefs, not "using namespace": cv::rapid::Tracker would clash with cv::Tracker).
grep -q 'HAVE_OPENCV_RAPID' opencv/modules/js/src/core_bindings.cpp || python3 - opencv/modules/js/src/core_bindings.cpp <<'PY'
import sys
p = sys.argv[1]; s = open(p).read()
anchor = "#ifdef HAVE_OPENCV_DNN\nusing namespace cv::dnn;\n#endif\n"
assert anchor in s, "core_bindings.cpp layout changed"
s = s.replace(anchor, anchor + "\n#ifdef HAVE_OPENCV_RAPID\ntypedef cv::rapid::OLSTracker OLSTracker;\ntypedef cv::rapid::Rapid Rapid;\n#endif\n")
open(p, "w").write(s)
PY

# Same for the cv::rgbd classes (Ptr<RgbdNormals>, Ptr<RgbdOdometry>, ...).
grep -q 'HAVE_OPENCV_RGBD' opencv/modules/js/src/core_bindings.cpp || python3 - opencv/modules/js/src/core_bindings.cpp <<'PY'
import sys
p = sys.argv[1]; s = open(p).read()
anchor = "#ifdef HAVE_OPENCV_RAPID\n"
assert anchor in s, "run the rapid patch first"
names = ["RgbdNormals", "DepthCleaner", "RgbdPlane", "Odometry", "RgbdOdometry"]
block = "#ifdef HAVE_OPENCV_RGBD\n" + "".join("typedef cv::rgbd::%s %s;\n" % (n, n) for n in names) + "#endif\n\n"
s = s.replace(anchor, block + anchor, 1)
open(p, "w").write(s)
PY

EMSCRIPTEN_DIR="$(em-config EMSCRIPTEN_ROOT)"

python3 opencv/platforms/js/build_js.py build_js \
  --build_wasm \
  --emscripten_dir "$EMSCRIPTEN_DIR" \
  --config "$HERE/opencv_js_rapid.config.py" \
  --cmake_option="-DOPENCV_EXTRA_MODULES_PATH=$WORK/extra_modules" \
  --cmake_option="-DBUILD_LIST=core,imgproc,objdetect,video,dnn,features2d,flann,calib3d,photo,rapid,rgbd,dpm,js" \
  --cmake_option="-DOPENCV_ENABLE_NONFREE=OFF" \
  --cmake_option="-DBUILD_TESTS=OFF" \
  --cmake_option="-DBUILD_PERF_TESTS=OFF" \
  --cmake_option="-DBUILD_EXAMPLES=OFF" \
  --cmake_option="-DCMAKE_CXX_STANDARD=17" \
  --build_flags="-sSINGLE_FILE_BINARY_ENCODE=0 "   # trailing space: build_js.py concatenates without one
# OPENCV_ENABLE_NONFREE=OFF: keeps patented code out (rgbd's KinectFusion family is only compiled with NONFREE).
# CXX_STANDARD=17: embind in current Emscripten requires C++17.
# SINGLE_FILE_BINARY_ENCODE=0: embed the WASM as base64. The newer default (raw bytes in a JS string)
# breaks when the file is not decoded as UTF-8, e.g. a page without <meta charset="utf-8">.

# OUT can point somewhere else to test a new build before replacing the committed file.
OUT="${OUT:-$HERE/../rapid_3d_tracking/opencv_rapid.js}"
mkdir -p "$(dirname "$OUT")"
cp build_js/bin/opencv.js "$OUT.tmp" && mv "$OUT.tmp" "$OUT"
ls -lh "$OUT"
