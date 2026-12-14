// Shared camera intrinsics saved by ../camera_calibration/index.html.
//
//   <script src="../assets/calibration.js"></script>
//   const c = OpenCVCalibration.load(640, 480);   // -> { fx, fy, cx, cy, dist: [k1, k2, p1, p2, k3], ... } or null
//
// The calibration page stores localStorage['opencvjs-examples-calibration'] =
//   { width, height, fx, fy, cx, cy, dist: [...], rms, date }   (pixels of the calibrated camera image).
// load(width, height) converts it to an image of width x height made from the same camera picture by uniform
// scaling and, when the aspect ratio differs, a centred crop ("cover" fit, as the AR pages draw the camera):
//   s = max(width / W0, height / H0),  f' = f * s,  c' = (c + 0.5) * s - 0.5 - (overflow / 2)
// (OpenCV puts pixel centres on integers, hence the +-0.5). Distortion coefficients are unit-less and stay the same.
// It returns null when nothing is saved, or when the camera that is running now delivers a different aspect ratio
// than the calibrated one (pass its size as videoWidth/videoHeight to check that); the pages then fall back
// to their field-of-view slider.
(function () {
    const KEY = 'opencvjs-examples-calibration';
    const LINK = '../camera_calibration/index.html';

    function saved() {
        try {
            const s = JSON.parse(localStorage.getItem(KEY));
            if (s && s.width > 0 && s.height > 0 && s.fx > 0 && s.fy > 0 && Array.isArray(s.dist)) return s;
        } catch (e) { /* missing or corrupt */ }
        return null;
    }

    function load(width, height, videoWidth, videoHeight) {
        const s = saved();
        if (!s || !(width > 0) || !(height > 0)) return null;
        // the live camera must have the calibrated aspect ratio (a different camera mode crops the sensor differently)
        if (videoWidth > 0 && videoHeight > 0 && Math.abs(videoWidth / videoHeight - s.width / s.height) > 0.01) return null;
        const k = Math.max(width / s.width, height / s.height);
        const offX = (s.width * k - width) / 2, offY = (s.height * k - height) / 2;
        return {
            fx: s.fx * k, fy: s.fy * k,
            cx: (s.cx + 0.5) * k - 0.5 - offX, cy: (s.cy + 0.5) * k - 0.5 - offY,
            dist: s.dist.slice(),
            rms: s.rms, date: s.date, calibratedWidth: s.width, calibratedHeight: s.height, scale: k,
        };
    }

    // Small HTML note for the pages: which intrinsics are in use, with a link to the calibration page.
    function note(calib) {
        return calib
            ? `Using your saved calibration (fx ${calib.fx.toFixed(0)} px, from ${calib.calibratedWidth}x${calib.calibratedHeight}, ` +
              `RMS ${(+calib.rms).toFixed(2)} px). <a href="${LINK}">Recalibrate</a>`
            : `No calibration saved — FOV slider guess. <a href="${LINK}">Calibrate your camera</a>`;
    }

    window.OpenCVCalibration = { KEY, LINK, load, saved, note };
})();
