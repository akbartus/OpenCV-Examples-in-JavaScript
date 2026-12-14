/* dense.js - densify a sparse SfM reconstruction (used by pipeline.html and index.html).
 *
 * For each neighbouring pair of posed photos (i, j) both photos are converted to grey and scaled down to `maxW` pixels
 * wide, then dense correspondences are found with one of two methods:
 *
 *  method 'sgbm' (default when the OpenCV.js build has it): classic rectified stereo
 *   a. stereoRectify with the SfM poses (relative R, t of the pair) and K -> rectifying rotations R1, R2, new
 *      projections P1, P2 and the disparity-to-depth matrix Q; initUndistortRectifyMap + remap warp both photos so that
 *      matching pixels lie on the same row;
 *   b. the disparity search range comes from the sparse SfM matches of the pair (rectified, 2nd-98th percentile + margin);
 *   c. StereoSGBM (semi-global matching, 3-way mode) computes a disparity per pixel; its disp12MaxDiff = 1 is the
 *      left-right consistency check, uniquenessRatio + speckle filtering remove ambiguous matches;
 *   d. reprojectImageTo3D(disparity, Q) gives 3D points in the rectified frame; they are rotated back (R1^T) and moved
 *      into the SfM world frame, coloured from photo i.
 *  method 'flow' (fallback): Farneback optical flow i -> j and j -> i, started from a flow interpolated from the sparse
 *   matches (homography + smoothed residuals); forward-backward check (fbMax px); the surviving pixels are triangulated
 *   with the SfM rays and must reproject within reprojMax px (the flow is not tied to the epipolar line).
 *
 * With flowFallback (default) a pair that cannot be rectified (camera moved towards the scene) uses the flow matcher.
 * Both: a point must lie in front of both cameras and its rays must meet at >= minAngle degrees. All pairs are then
 * merged into a voxel grid (mean position and colour per voxel) and, with minPairs = 2, a voxel is kept only if at least
 * two different photo pairs put points into its neighbourhood (a cell of consistCell voxels): a multi-view consistency
 * check that removes most matching mistakes, because they rarely agree between independent pairs.
 *
 * cams[v] = { canvas, pixels (RGBA, full size), w, h, f, cx, cy, R: [9], t: [3] } or null for unposed photos
 * seeds(i, j) -> [[x1, y1, x2, y2], ...] sparse correspondences in full-size pixels
 */
export async function densify(cams, pairs, seeds, opts = {}) {
    const o = { method: cv.StereoSGBM && cv.stereoRectify ? 'sgbm' : 'flow', maxW: 640, step: 2, sgbmBlock: 5, fbMax: 1.2, reprojMax: 2.0, minAngle: 1.5, fbWin: 11, fbLevels: 4, fbPolyN: 5, fbSigma: 1.1, minPairs: 2, consistCell: 4, flowFallback: true, voxel: 0, onPair: null, ...opts };
    const t0 = performance.now();
    const gray = new Map();
    const small = v => {   // cached down-scaled grey image of view v
        if (gray.has(v)) return gray.get(v);
        const c = cams[v], sc = Math.min(1, o.maxW / c.w), rgba = cv.imread(c.canvas), g = new cv.Mat(), s = new cv.Mat();
        cv.cvtColor(rgba, g, cv.COLOR_RGBA2GRAY);
        cv.resize(g, s, new cv.Size(Math.round(c.w * sc), Math.round(c.h * sc)), 0, 0, cv.INTER_AREA);
        rgba.delete(); g.delete();
        const r = { mat: s, sc: s.cols / c.w };
        gray.set(v, r); return r;
    };
    const centre = c => [0, 1, 2].map(i => -(c.R[i] * c.t[0] + c.R[3 + i] * c.t[1] + c.R[6 + i] * c.t[2]));
    const ray = (c, x, y) => { const a = (x - c.cx) / c.f, b = (y - c.cy) / c.f;   // R^T [a, b, 1]
        return [c.R[0] * a + c.R[3] * b + c.R[6], c.R[1] * a + c.R[4] * b + c.R[7], c.R[2] * a + c.R[5] * b + c.R[8]]; };
    const project = (c, X) => { const p = [0, 1, 2].map(i => c.R[3 * i] * X[0] + c.R[3 * i + 1] * X[1] + c.R[3 * i + 2] * X[2] + c.t[i]);
        return [c.f * p[0] / p[2] + c.cx, c.f * p[1] / p[2] + c.cy, p[2]]; };

    const pts = [], col = [], pairOf = [], pairStats = [];
    // ---- fallback: Farneback flow + triangulation
    function flowPair(pi, i, j, A, B, gA, gB, sd) {
        const W = gA.mat.cols, H = gA.mat.rows, sc = gA.sc;
        const sA = sd.map(q => [q[0] * sc, q[1] * sc]), sB = sd.map(q => [q[2] * gB.sc, q[3] * gB.sc]);
        const F = seedFlow(sA, sB, W, H), Bk = seedFlow(sB, sA, gB.mat.cols, gB.mat.rows);
        const USE_INIT = cv.OPTFLOW_USE_INITIAL_FLOW ?? 4;
        cv.calcOpticalFlowFarneback(gA.mat, gB.mat, F, 0.5, o.fbLevels, o.fbWin, 3, o.fbPolyN, o.fbSigma, USE_INIT);
        cv.calcOpticalFlowFarneback(gB.mat, gA.mat, Bk, 0.5, o.fbLevels, o.fbWin, 3, o.fbPolyN, o.fbSigma, USE_INIT);
        const fd = F.data32F, bd = Bk.data32F, Wb = gB.mat.cols, Hb = gB.mat.rows;
        const CA = centre(A), CB = centre(B), w0 = [CA[0] - CB[0], CA[1] - CB[1], CA[2] - CB[2]];
        const cosMin = Math.cos(o.minAngle * Math.PI / 180);
        let samples = 0, fbOk = 0, kept = 0; const errs = [];
        for (let y = 1; y < H - 1; y += o.step) for (let x = 1; x < W - 1; x += o.step) {
            samples++;
            const k = 2 * (y * W + x), qx = x + fd[k], qy = y + fd[k + 1];
            if (qx < 0 || qy < 0 || qx > Wb - 1 || qy > Hb - 1) continue;
            const kb = 2 * (Math.round(qy) * Wb + Math.round(qx));
            if (Math.hypot(qx + bd[kb] - x, qy + bd[kb + 1] - y) > o.fbMax) continue;   // forward-backward check
            fbOk++;
            const x1 = (x + 0.5) / sc - 0.5, y1 = (y + 0.5) / sc - 0.5, x2 = (qx + 0.5) / gB.sc - 0.5, y2 = (qy + 0.5) / gB.sc - 0.5;
            const d1 = ray(A, x1, y1), d2 = ray(B, x2, y2);
            const a = d1[0] * d1[0] + d1[1] * d1[1] + d1[2] * d1[2], b = d1[0] * d2[0] + d1[1] * d2[1] + d1[2] * d2[2];
            const c = d2[0] * d2[0] + d2[1] * d2[1] + d2[2] * d2[2];
            if (b / Math.sqrt(a * c) > cosMin) continue;               // rays almost parallel: depth too uncertain
            const d = d1[0] * w0[0] + d1[1] * w0[1] + d1[2] * w0[2], e = d2[0] * w0[0] + d2[1] * w0[1] + d2[2] * w0[2];
            const den = a * c - b * b, s = (b * e - c * d) / den, u = (a * e - b * d) / den;
            if (!(s > 0 && u > 0)) continue;                             // behind a camera
            const X = [0, 1, 2].map(q => 0.5 * (CA[q] + s * d1[q] + CB[q] + u * d2[q]));
            const pa = project(A, X), pb = project(B, X);
            const err = Math.max(Math.hypot(pa[0] - x1, pa[1] - y1), Math.hypot(pb[0] - x2, pb[1] - y2));
            if (err > o.reprojMax) continue;
            errs.push(err); kept++;
            const px = 4 * (Math.round(y1) * A.w + Math.round(x1));
            pts.push(X[0], X[1], X[2]); col.push(A.pixels[px], A.pixels[px + 1], A.pixels[px + 2]); pairOf.push(pi);
        }
        F.delete(); Bk.delete();
        errs.sort((p, q) => p - q);
        return { i, j, samples, fbOk, kept, medErr: errs[errs.length >> 1] ?? NaN };
    }

    // ---- rectified stereo: stereoRectify -> remap -> StereoSGBM -> reprojectImageTo3D
    function sgbmPair(pi, i, j, A, B, gA, gB, sd) {
        const W = gA.mat.cols, H = gA.mat.rows, sc = gA.sc;
        if (gB.mat.cols !== W || gB.mat.rows !== H) return { i, j, skipped: 'different image sizes' };
        const Ks = [A.f * sc, 0, A.cx * sc, 0, A.f * sc, A.cy * sc, 0, 0, 1], KsB = [B.f * gB.sc, 0, B.cx * gB.sc, 0, B.f * gB.sc, B.cy * gB.sc, 0, 0, 1];
        // relative pose of B with respect to A: X_B = Rr X_A + tr
        const Rr = [0, 1, 2].flatMap(r => [0, 1, 2].map(c => B.R[3 * r] * A.R[3 * c] + B.R[3 * r + 1] * A.R[3 * c + 1] + B.R[3 * r + 2] * A.R[3 * c + 2]));
        const tr = [0, 1, 2].map(r => B.t[r] - (Rr[3 * r] * A.t[0] + Rr[3 * r + 1] * A.t[1] + Rr[3 * r + 2] * A.t[2]));
        const K1 = cv.matFromArray(3, 3, cv.CV_64F, Ks), K2 = cv.matFromArray(3, 3, cv.CV_64F, KsB), D = cv.Mat.zeros(1, 5, cv.CV_64F);
        const Rm = cv.matFromArray(3, 3, cv.CV_64F, Rr), Tm = cv.matFromArray(3, 1, cv.CV_64F, tr);
        const R1 = new cv.Mat(), R2 = new cv.Mat(), P1 = new cv.Mat(), P2 = new cv.Mat(), Q = new cv.Mat(), size = new cv.Size(W, H);
        // a. rectification (alpha -1 = default scaling, keep the image size)
        cv.stereoRectify(K1, D, K2, D, size, Rm, Tm, R1, R2, P1, P2, Q, cv.CALIB_ZERO_DISPARITY, -1, size);
        const r1 = Array.from(R1.data64F), r2 = Array.from(R2.data64F), p1 = Array.from(P1.data64F), p2 = Array.from(P2.data64F);
        const free = () => [K1, K2, D, Rm, Tm, R1, R2, P1, P2, Q].forEach(m => m.delete());
        // camera moved mostly up/down: rectification is vertical (matching pixels share a column) -> transpose for SGBM
        const vertical = Math.abs(p2[7]) > Math.abs(p2[3]);
        // b. disparity range from the sparse matches (rectify them by hand: x_r = P[:, :3] R K^-1 x)
        const rect = (K, R, P, x, y) => {
            const a = [(x - K[2]) / K[0], (y - K[5]) / K[4], 1], b = [0, 1, 2].map(r => R[3 * r] * a[0] + R[3 * r + 1] * a[1] + R[3 * r + 2] * a[2]);
            return [(P[0] * b[0] + P[1] * b[1] + P[2] * b[2]) / b[2], (P[5] * b[1] + P[6] * b[2]) / b[2]];
        };
        const disp = [], dy = [], ax = vertical ? 1 : 0;
        for (const q of sd) {
            const ua = rect(Ks, r1, p1, q[0] * sc, q[1] * sc), ub = rect(KsB, r2, p2, q[2] * gB.sc, q[3] * gB.sc);
            disp.push(ua[ax] - ub[ax]); dy.push(Math.abs(ua[1 - ax] - ub[1 - ax]));
        }
        disp.sort((p, q) => p - q); dy.sort((p, q) => p - q);
        const lo = disp[Math.floor(0.02 * disp.length)], hi = disp[Math.floor(0.98 * disp.length)], len = vertical ? H : W;
        // guards (a failed CV_Assert aborts the WebAssembly module): the camera moved towards the scene (epipole inside the
        // image: rectification blows up), or the poses do not line the sparse matches up on one row
        if (!(hi - lo < 0.55 * len) || !(Math.abs(lo) < 0.8 * len) || !(Math.abs(hi) < 0.8 * len)) {
            free(); return { i, j, skipped: `disparity range too large or epipole near the image (camera moved towards the scene): ${lo.toFixed(0)} … ${hi.toFixed(0)} px` }; }
        if (!(dy[dy.length >> 1] < 1.5)) { free(); return { i, j, skipped: `rows do not line up (${dy[dy.length >> 1].toFixed(1)} px)` }; }
        const minD = Math.floor(lo - 16), numD = Math.min(Math.floor(0.6 * len / 16) * 16, Math.max(16, Math.ceil((hi + 16 - minD) / 16) * 16));
        if (minD + numD >= len || minD <= -len) { free(); return { i, j, skipped: 'disparity search window does not fit the image' }; }
        // c. rectify the images and run semi-global matching
        const mx1 = new cv.Mat(), my1 = new cv.Mat(), mx2 = new cv.Mat(), my2 = new cv.Mat(), la = new cv.Mat(), lb = new cv.Mat();
        cv.initUndistortRectifyMap(K1, D, R1, P1, size, cv.CV_32FC1, mx1, my1);
        cv.initUndistortRectifyMap(K2, D, R2, P2, size, cv.CV_32FC1, mx2, my2);
        cv.remap(gA.mat, la, mx1, my1, cv.INTER_LINEAR);
        cv.remap(gB.mat, lb, mx2, my2, cv.INTER_LINEAR);
        const bs = o.sgbmBlock, sgbm = new cv.StereoSGBM(minD, numD, bs, 8 * bs * bs, 32 * bs * bs, 1, 63, 10, 100, 2, cv.StereoSGBM_MODE_SGBM_3WAY);
        const d16 = new cv.Mat(), dF = new cv.Mat(), xyz = new cv.Mat();
        if (vertical) { const ta = new cv.Mat(), tb = new cv.Mat(); cv.transpose(la, ta); cv.transpose(lb, tb); ta.copyTo(la); tb.copyTo(lb); ta.delete(); tb.delete(); }
        sgbm.compute(la, lb, d16);                       // CV_16S, disparity x 16; disp12MaxDiff = 1 is the left-right check
        if (vertical) { const td = new cv.Mat(); cv.transpose(d16, td); td.copyTo(d16); td.delete(); }
        d16.convertTo(dF, cv.CV_32F, 1 / 16);
        // d. 3D in the rectified frame of A
        cv.reprojectImageTo3D(dF, xyz, Q, false);
        const dd = dF.data32F, X3 = xyz.data32F, CA = centre(A), CB = centre(B), cosMin = Math.cos(o.minAngle * Math.PI / 180);
        let samples = 0, valid = 0, kept = 0;
        for (let y = 0; y < H; y += o.step) for (let x = 0; x < W; x += o.step) {
            samples++;
            const k = y * W + x;
            if (!(dd[k] >= minD)) continue;              // invalid (minD - 1) or filtered
            valid++;
            const xr = [X3[3 * k], X3[3 * k + 1], X3[3 * k + 2]];
            if (!(xr[2] > 0) || !isFinite(xr[2])) continue;
            const xa = [0, 1, 2].map(c => r1[c] * xr[0] + r1[3 + c] * xr[1] + r1[6 + c] * xr[2]);              // R1^T: camera A frame
            const X = [0, 1, 2].map(c => A.R[c] * (xa[0] - A.t[0]) + A.R[3 + c] * (xa[1] - A.t[1]) + A.R[6 + c] * (xa[2] - A.t[2]));   // world
            const pb = project(B, X);
            if (!(xa[2] > 0 && pb[2] > 0)) continue;     // in front of both cameras
            const va = [X[0] - CA[0], X[1] - CA[1], X[2] - CA[2]], vb = [X[0] - CB[0], X[1] - CB[1], X[2] - CB[2]];
            if ((va[0] * vb[0] + va[1] * vb[1] + va[2] * vb[2]) / Math.hypot(...va) / Math.hypot(...vb) > cosMin) continue;
            const pa = project(A, X), ix = Math.round(pa[0]), iy = Math.round(pa[1]);
            if (ix < 0 || iy < 0 || ix >= A.w || iy >= A.h) continue;
            kept++;
            const px = 4 * (iy * A.w + ix);
            pts.push(X[0], X[1], X[2]); col.push(A.pixels[px], A.pixels[px + 1], A.pixels[px + 2]); pairOf.push(pi);
        }
        [mx1, my1, mx2, my2, la, lb, sgbm, d16, dF, xyz].forEach(m => m.delete()); free();
        return { i, j, samples, fbOk: valid, kept, medErr: dy[dy.length >> 1], range: [minD, numD], vertical };
    }

    for (let pi = 0; pi < pairs.length; pi++) {
        const [i, j] = pairs[pi], A = cams[i], B = cams[j], gA = small(i), gB = small(j);
        const sd = seeds(i, j);
        if (sd.length < 8) { pairStats.push({ i, j, skipped: 'too few sparse matches' }); continue; }
        let st = o.method === 'sgbm' ? sgbmPair(pi, i, j, A, B, gA, gB, sd) : flowPair(pi, i, j, A, B, gA, gB, sd);
        if (st.skipped && o.method === 'sgbm' && o.flowFallback) {   // pair cannot be rectified: use the flow matcher for it
            const why = st.skipped; st = flowPair(pi, i, j, A, B, gA, gB, sd); st.fallback = why; }
        pairStats.push(st);
        if (o.onPair) await o.onPair(pi, pairs.length);
    }
    gray.forEach(g => g.mat.delete());

    // 5. voxel grid: voxel edge = footprint of one grid step at the median depth (unless given)
    const N = pairOf.length;
    let voxel = o.voxel;
    if (!voxel && N) {
        const depths = []; for (let n = 0; n < N; n += 7) { const c = cams[pairs[pairOf[n]][0]], C = centre(c);
            depths.push(Math.hypot(pts[3 * n] - C[0], pts[3 * n + 1] - C[1], pts[3 * n + 2] - C[2])); }
        depths.sort((p, q) => p - q);
        const c0 = cams[pairs[0][0]];
        voxel = depths[depths.length >> 1] * o.step / Math.min(1, o.maxW / c0.w) / c0.f;
    }
    // fine grid = output resolution; coarse grid (consistCell x voxel) = where the multi-pair agreement is checked
    const grid = new Map(), coarse = new Map(), cc = o.consistCell * voxel;
    for (let n = 0; n < N; n++) {
        const x = pts[3 * n], y = pts[3 * n + 1], z = pts[3 * n + 2];
        const key = `${Math.floor(x / voxel)},${Math.floor(y / voxel)},${Math.floor(z / voxel)}`;
        const ck = `${Math.floor(x / cc)},${Math.floor(y / cc)},${Math.floor(z / cc)}`;
        let g = grid.get(key);
        if (!g) grid.set(key, g = { s: [0, 0, 0, 0, 0, 0], n: 0, ck });
        for (let q = 0; q < 3; q++) { g.s[q] += pts[3 * n + q]; g.s[3 + q] += col[3 * n + q]; }
        g.n++;
        let cs = coarse.get(ck); if (!cs) coarse.set(ck, cs = new Set()); cs.add(pairOf[n]);
    }
    const P = [], C = [];
    let consistent = 0;
    for (const g of grid.values()) {
        if (coarse.get(g.ck).size < o.minPairs) continue;
        consistent++;
        P.push(g.s[0] / g.n, g.s[1] / g.n, g.s[2] / g.n); C.push(g.s[3] / g.n / 255, g.s[4] / g.n / 255, g.s[5] / g.n / 255);
    }
    return { positions: Float32Array.from(P), colors: Float32Array.from(C),
        stats: { pairs: pairStats, raw: N, voxels: grid.size, kept: consistent, voxel, ms: performance.now() - t0,
            method: o.method === 'sgbm' ? 'rectified StereoSGBM' : 'Farneback flow + triangulation' } };
}

// Dense initial flow (CV_32FC2, w x h) from sparse correspondences p -> q: homography + smoothly interpolated residuals.
export function seedFlow(p, q, w, h, cell = 8, sigma = 1.5) {
    const m1 = cv.matFromArray(p.length, 1, cv.CV_32FC2, p.flat()), m2 = cv.matFromArray(q.length, 1, cv.CV_32FC2, q.flat());
    const Hm = cv.findHomography(m1, m2, cv.RANSAC, 3), h9 = Array.from(Hm.data64F);
    m1.delete(); m2.delete(); Hm.delete();
    const hom = (x, y) => { const z = h9[6] * x + h9[7] * y + h9[8]; return [(h9[0] * x + h9[1] * y + h9[2]) / z - x, (h9[3] * x + h9[4] * y + h9[5]) / z - y]; };
    // splat residuals into a coarse grid, blur value and weight with the same Gaussian, divide
    const gw = Math.ceil(w / cell) + 1, gh = Math.ceil(h / cell) + 1, sum = new Float32Array(2 * gw * gh), wt = new Float32Array(gw * gh);
    p.forEach(([x, y], n) => {
        const hd = hom(x, y), gx = Math.round(x / cell), gy = Math.round(y / cell), k = gy * gw + gx;
        if (gx < 0 || gy < 0 || gx >= gw || gy >= gh) return;
        sum[2 * k] += q[n][0] - x - hd[0]; sum[2 * k + 1] += q[n][1] - y - hd[1]; wt[k] += 1;
    });
    const r = Math.ceil(3 * sigma), ker = []; for (let d = -r; d <= r; d++) ker.push(Math.exp(-d * d / (2 * sigma * sigma)));
    const blur = (a, ch) => {   // separable Gaussian, ch channels
        const tmp = new Float32Array(a.length), out = new Float32Array(a.length);
        for (let y = 0; y < gh; y++) for (let x = 0; x < gw; x++) for (let c = 0; c < ch; c++) {
            let v = 0; for (let d = -r; d <= r; d++) { const xx = x + d; if (xx >= 0 && xx < gw) v += ker[d + r] * a[ch * (y * gw + xx) + c]; }
            tmp[ch * (y * gw + x) + c] = v; }
        for (let y = 0; y < gh; y++) for (let x = 0; x < gw; x++) for (let c = 0; c < ch; c++) {
            let v = 0; for (let d = -r; d <= r; d++) { const yy = y + d; if (yy >= 0 && yy < gh) v += ker[d + r] * tmp[ch * (yy * gw + x) + c]; }
            out[ch * (y * gw + x) + c] = v; }
        return out;
    };
    const bs = blur(sum, 2), bw = blur(wt, 1), res = new Float32Array(2 * gw * gh);
    for (let k = 0; k < gw * gh; k++) { const n = bw[k] + 0.05; res[2 * k] = bs[2 * k] / n; res[2 * k + 1] = bs[2 * k + 1] / n; }   // -> 0 far from seeds
    const f = new cv.Mat(h, w, cv.CV_32FC2), d = f.data32F;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {   // bilinear upsampling of the residual + homography
        const fx = Math.min(x / cell, gw - 1.001), fy = Math.min(y / cell, gh - 1.001), x0 = fx | 0, y0 = fy | 0, ax = fx - x0, ay = fy - y0;
        const k00 = 2 * (y0 * gw + x0), k10 = k00 + 2, k01 = k00 + 2 * gw, k11 = k01 + 2, hd = hom(x, y), o = 2 * (y * w + x);
        for (let c = 0; c < 2; c++)
            d[o + c] = hd[c] + (1 - ay) * ((1 - ax) * res[k00 + c] + ax * res[k10 + c]) + ay * ((1 - ax) * res[k01 + c] + ax * res[k11 + c]);
    }
    return f;
}
