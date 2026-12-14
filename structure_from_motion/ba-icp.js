/* ba-icp.js - bundle adjustment (sparse Levenberg-Marquardt with the Schur complement) and ICP
 * (similarity-transform point-to-point ICP with a k-d tree), in plain JavaScript.
 * Works on the `rec` objects of sfm-core.js.
 */
import { mulMV, expSO3, mulMM, sub, dot, norm, umeyama, applySim, matT } from './sfm-core.js';

const tick = () => new Promise(r => setTimeout(r, 0));

/* =========================================================================================
 * Bundle adjustment
 *
 *   minimise  sum_obs  rho( | project(cam_c, X_p) - x_obs | )        rho = Huber loss
 *
 * Unknowns: per camera 6 numbers (small rotation dw applied as R <- exp(dw) R, translation t),
 *           per point 3 numbers, optionally ONE shared focal factor k (f = k * max(w, h)).
 * Gauge:    SfM is only defined up to a similarity (7 DOF). We fix the first camera (6 DOF) and the
 *           largest translation component of the second initial camera (scale, 1 DOF).
 * Solver:   Levenberg-Marquardt. The normal equations  [U W; W^T V] [dc; dp] = -[gc; gp]  have a
 *           block-diagonal V (3x3 per point), so we eliminate the points (Schur complement):
 *               (U - W V^-1 W^T) dc = -(gc - W V^-1 gp)          small dense system, Cholesky
 *               dp = V^-1 (-gp - W^T dc)                          point by point
 * Jacobians are analytic:  u = f x/z + cx,  v = f y/z + cy  with  (x,y,z) = R X + t.
 * ========================================================================================= */
export async function bundleAdjust(rec, opt = {}) {
    const iters = opt.iters ?? 10, delta = opt.huber ?? 2.0, optF = !!opt.optimizeFocal;
    const { views, tracks } = rec.data;
    const camViews = rec.cams.map((c, v) => c ? v : -1).filter(v => v >= 0);
    const free = opt.free ? new Set(opt.free) : new Set(camViews);
    free.delete(rec.init[0]);                                     // gauge: first camera fixed
    const K = camViews.length, col = new Map(camViews.map((v, i) => [v, 6 * i])), nC = 6 * K + (optF ? 1 : 0);
    const fixed = new Uint8Array(nC);
    camViews.forEach((v, i) => { if (!free.has(v)) for (let q = 0; q < 6; q++) fixed[6 * i + q] = 1; });
    // scale gauge: if fewer than two cameras are held fixed, fix the largest t component of the 2nd init camera
    const nFixedCams = camViews.filter(v => !free.has(v)).length;
    if (nFixedCams < 2 && free.has(rec.init[1])) {
        const t = rec.cams[rec.init[1]].t, a = [0, 1, 2].reduce((m, q) => Math.abs(t[q]) > Math.abs(t[m]) ? q : m, 0);
        fixed[col.get(rec.init[1]) + 3 + a] = 1;
    }

    // points to optimise: reconstructed, seen by at least one free camera, with >= 2 good observations
    const pts = [], obsC = [], obsP = [], obsU = [], obsV = [], obsS = [];
    tracks.forEach((tr, id) => {
        if (!rec.X[id]) return;
        const o = tr.obs.filter(([v]) => rec.cams[v] && !rec.bad[id].has(v));
        if (o.length < 2 || !(optF || o.some(([v]) => free.has(v)))) return;
        const p = pts.length; pts.push(id);
        for (const [v, k] of o) { obsC.push(v); obsP.push(p); obsU.push(views[v].kp[2 * k]); obsV.push(views[v].kp[2 * k + 1]); obsS.push(views[v].size); }
    });
    const P = pts.length, M = obsC.length;
    if (!P) return { costs: [], rmsBefore: NaN, rmsAfter: NaN };

    // working copies of the parameters
    let Rs = new Map(camViews.map(v => [v, rec.cams[v].R.slice()])), ts = new Map(camViews.map(v => [v, rec.cams[v].t.slice()]));
    let Xs = pts.map(id => rec.X[id].slice()), k = rec.k;

    function residuals(Rs, ts, Xs, k, out) {   // returns { cost (Huber), sq (sum of squared errors) }
        let cost = 0, sq = 0;
        for (let m = 0; m < M; m++) {
            const v = obsC[m], R = Rs.get(v), t = ts.get(v), X = Xs[obsP[m]], f = k * obsS[m], V = views[v];
            const x = R[0] * X[0] + R[1] * X[1] + R[2] * X[2] + t[0], y = R[3] * X[0] + R[4] * X[1] + R[5] * X[2] + t[1], z = R[6] * X[0] + R[7] * X[1] + R[8] * X[2] + t[2];
            let ru, rv;
            if (z <= 1e-9) { ru = rv = 1e3; } else { ru = f * x / z + V.cx - obsU[m]; rv = f * y / z + V.cy - obsV[m]; }
            if (out) { out[2 * m] = ru; out[2 * m + 1] = rv; }
            const e = Math.hypot(ru, rv);
            cost += e <= delta ? e * e : 2 * delta * e - delta * delta;
            sq += e * e;
        }
        return { cost, sq };
    }

    const res = new Float64Array(2 * M);
    let cur = residuals(Rs, ts, Xs, k, res);
    const rmsBefore = Math.sqrt(cur.sq / M), costs = [cur.cost / M];
    let lambda = 1e-3;

    // storage for the normal equations
    const U = new Float64Array(nC * nC), gc = new Float64Array(nC);
    const Vp = new Float64Array(9 * P), gp = new Float64Array(3 * P), W = new Float64Array(P * nC * 3);
    const ptCols = Array.from({ length: P }, () => new Set());   // camera columns touched by each point

    for (let it = 0; it < iters; it++) {
        U.fill(0); gc.fill(0); Vp.fill(0); gp.fill(0); W.fill(0);
        for (let m = 0; m < M; m++) {
            const v = obsC[m], p = obsP[m], R = Rs.get(v), t = ts.get(v), X = Xs[p], f = k * obsS[m];
            const a = mulMV(R, X), x = a[0] + t[0], y = a[1] + t[1], z = a[2] + t[2];
            if (z <= 1e-9) continue;
            const ru = res[2 * m], rv = res[2 * m + 1], e = Math.hypot(ru, rv);
            const w = e <= delta ? 1 : delta / e;                    // Huber as iteratively re-weighted least squares
            const iz = 1 / z;
            const Pu = [f * iz, 0, -f * x * iz * iz], Pv = [0, f * iz, -f * y * iz * iz];   // d(u,v)/d(x,y,z)
            // d(xyz)/d(dw) = -[a]x  ->  rows of P * (-[a]x)
            const Jw = r => [r[2] * a[1] - r[1] * a[2], r[0] * a[2] - r[2] * a[0], r[1] * a[0] - r[0] * a[1]];
            const Ju = [...Jw(Pu), ...Pu], Jv = [...Jw(Pv), ...Pv];  // 6 camera params
            const JXu = [0, 1, 2].map(q => Pu[0] * R[q] + Pu[1] * R[3 + q] + Pu[2] * R[6 + q]);
            const JXv = [0, 1, 2].map(q => Pv[0] * R[q] + Pv[1] * R[3 + q] + Pv[2] * R[6 + q]);
            // camera block (zero for fixed parameters)
            const c0 = col.get(v), cols = [], ju = [], jv = [];
            for (let q = 0; q < 6; q++) if (!fixed[c0 + q]) { cols.push(c0 + q); ju.push(Ju[q]); jv.push(Jv[q]); }
            if (optF) { cols.push(nC - 1); ju.push(obsS[m] * x * iz); jv.push(obsS[m] * y * iz); }
            for (let A = 0; A < cols.length; A++) {
                gc[cols[A]] += w * (ju[A] * ru + jv[A] * rv);
                for (let B = 0; B < cols.length; B++) U[cols[A] * nC + cols[B]] += w * (ju[A] * ju[B] + jv[A] * jv[B]);
                for (let q = 0; q < 3; q++) W[(p * nC + cols[A]) * 3 + q] += w * (ju[A] * JXu[q] + jv[A] * JXv[q]);
                ptCols[p].add(cols[A]);
            }
            for (let A = 0; A < 3; A++) {
                gp[3 * p + A] += w * (JXu[A] * ru + JXv[A] * rv);
                for (let B = 0; B < 3; B++) Vp[9 * p + 3 * A + B] += w * (JXu[A] * JXu[B] + JXv[A] * JXv[B]);
            }
        }

        let accepted = false;
        for (let attempt = 0; attempt < 6 && !accepted; attempt++) {
            // Schur complement S = U* - sum W V*^-1 W^T, rhs = gc - sum W V*^-1 gp   (* = damped)
            const S = new Float64Array(nC * nC), rhs = Float64Array.from(gc);
            for (let i = 0; i < nC; i++) for (let j = 0; j < nC; j++) S[i * nC + j] = U[i * nC + j];
            for (let i = 0; i < nC; i++) S[i * nC + i] = fixed[i] ? 1 : U[i * nC + i] + lambda * Math.max(U[i * nC + i], 1e-9);
            const Vinv = new Float64Array(9 * P);
            for (let p = 0; p < P; p++) {
                const Vd = Array.from(Vp.subarray(9 * p, 9 * p + 9));
                for (let q = 0; q < 3; q++) Vd[4 * q] += lambda * Math.max(Vd[4 * q], 1e-9);
                const inv = inv3(Vd); if (!inv) continue;
                Vinv.set(inv, 9 * p);
                const cl = [...ptCols[p]];
                // WV = W_p V^-1 (rows: touched columns)
                const WV = cl.map(c => { const wr = W.subarray((p * nC + c) * 3, (p * nC + c) * 3 + 3);
                    return [0, 1, 2].map(q => wr[0] * inv[q] + wr[1] * inv[3 + q] + wr[2] * inv[6 + q]); });
                const g = gp.subarray(3 * p, 3 * p + 3);
                cl.forEach((ci, A) => {
                    rhs[ci] -= WV[A][0] * g[0] + WV[A][1] * g[1] + WV[A][2] * g[2];
                    cl.forEach(cj => { const wr = W.subarray((p * nC + cj) * 3, (p * nC + cj) * 3 + 3);
                        S[ci * nC + cj] -= WV[A][0] * wr[0] + WV[A][1] * wr[1] + WV[A][2] * wr[2]; });
                });
            }
            for (let i = 0; i < nC; i++) if (fixed[i]) rhs[i] = 0;
            const dc = cholSolve(S, rhs.map(x => -x), nC);
            if (!dc) { lambda *= 10; continue; }
            // back-substitute the points and build the candidate
            const R2 = new Map(), t2 = new Map();
            camViews.forEach(v => { const c0 = col.get(v);
                R2.set(v, mulMM(expSO3([dc[c0], dc[c0 + 1], dc[c0 + 2]]), Rs.get(v)));
                const t = ts.get(v); t2.set(v, [t[0] + dc[c0 + 3], t[1] + dc[c0 + 4], t[2] + dc[c0 + 5]]); });
            const X2 = Xs.map((X, p) => {
                const b = [0, 1, 2].map(q => { let s = -gp[3 * p + q]; for (const c of ptCols[p]) s -= W[(p * nC + c) * 3 + q] * dc[c]; return s; });
                const inv = Vinv.subarray(9 * p, 9 * p + 9);
                return [X[0] + inv[0] * b[0] + inv[1] * b[1] + inv[2] * b[2], X[1] + inv[3] * b[0] + inv[4] * b[1] + inv[5] * b[2], X[2] + inv[6] * b[0] + inv[7] * b[1] + inv[8] * b[2]];
            });
            const k2 = optF ? k + dc[nC - 1] : k;
            const res2 = new Float64Array(2 * M), nxt = residuals(R2, t2, X2, k2, res2);
            if (nxt.cost < cur.cost) {
                Rs = R2; ts = t2; Xs = X2; k = k2; res.set(res2);
                const rel = (cur.cost - nxt.cost) / cur.cost;
                cur = nxt; lambda = Math.max(lambda / 3, 1e-9); accepted = true;
                if (rel < 1e-7) it = iters;                         // converged
            } else lambda *= 5;
        }
        costs.push(cur.cost / M);
        if (opt.onIter) opt.onIter(costs);
        if (!accepted) break;
        await tick();                                               // keep the page responsive
    }
    // write back
    camViews.forEach(v => { rec.cams[v] = { R: Rs.get(v), t: ts.get(v) }; });
    pts.forEach((id, p) => { rec.X[id] = Xs[p]; });
    rec.k = k;
    return { costs, rmsBefore, rmsAfter: Math.sqrt(cur.sq / M), nObs: M, nPts: P, nCams: K, nFree: free.size, k };
}

function inv3(m) {
    const [a, b, c, d, e, f, g, h, i] = m;
    const A = e * i - f * h, B = -(d * i - f * g), C = d * h - e * g, det = a * A + b * B + c * C;
    if (Math.abs(det) < 1e-18) return null;
    const s = 1 / det;
    return [A * s, -(b * i - c * h) * s, (b * f - c * e) * s, B * s, (a * i - c * g) * s, -(a * f - c * d) * s, C * s, -(a * h - b * g) * s, (a * e - b * d) * s];
}
/** dense Cholesky solve of the (symmetric positive definite) reduced camera system */
function cholSolve(S, b, n) {
    const L = new Float64Array(n * n);
    for (let i = 0; i < n; i++) for (let j = 0; j <= i; j++) {
        let s = 0.5 * (S[i * n + j] + S[j * n + i]);
        for (let q = 0; q < j; q++) s -= L[i * n + q] * L[j * n + q];
        if (i === j) { if (s <= 0) return null; L[i * n + i] = Math.sqrt(s); } else L[i * n + j] = s / L[j * n + j];
    }
    const y = new Float64Array(n), x = new Float64Array(n);
    for (let i = 0; i < n; i++) { let s = b[i]; for (let q = 0; q < i; q++) s -= L[i * n + q] * y[q]; y[i] = s / L[i * n + i]; }
    for (let i = n - 1; i >= 0; i--) { let s = y[i]; for (let q = i + 1; q < n; q++) s -= L[q * n + i] * x[q]; x[i] = s / L[i * n + i]; }
    return x;
}

/* =========================================================================================
 * k-d tree for 3D nearest neighbours
 * ========================================================================================= */
export function buildKdTree(points) {
    const idx = points.map((_, i) => i);
    function build(lo, hi, depth) {
        if (lo >= hi) return null;
        const axis = depth % 3, mid = (lo + hi) >> 1;
        const part = idx.slice(lo, hi).sort((a, b) => points[a][axis] - points[b][axis]);
        for (let i = lo; i < hi; i++) idx[i] = part[i - lo];
        return { i: idx[mid], axis, left: build(lo, mid, depth + 1), right: build(mid + 1, hi, depth + 1) };
    }
    const root = build(0, points.length, 0);
    return {
        nearest(q) {
            let best = -1, bestD = Infinity;
            (function search(n) {
                if (!n) return;
                const p = points[n.i], d = (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2;
                if (d < bestD) { bestD = d; best = n.i; }
                const diff = q[n.axis] - p[n.axis], first = diff < 0 ? n.left : n.right, second = diff < 0 ? n.right : n.left;
                search(first);
                if (diff * diff < bestD) search(second);
            })(root);
            return [best, Math.sqrt(bestD)];
        },
    };
}

/* =========================================================================================
 * Similarity RANSAC on known correspondences (3 points per sample), then refit on inliers
 * ========================================================================================= */
export function ransacSim3(A, B, thr, iters = 300) {
    let best = null, bestIn = [];
    let seed = 12345; const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;   // deterministic
    for (let it = 0; it < iters && A.length >= 3; it++) {
        const s = new Set(); while (s.size < 3) s.add(Math.floor(rnd() * A.length));
        const ids = [...s], T = umeyama(ids.map(i => A[i]), ids.map(i => B[i]));
        if (!(T.s > 0) || !isFinite(T.s)) continue;
        const inl = []; for (let i = 0; i < A.length; i++) if (norm(sub(applySim(T, A[i]), B[i])) < thr) inl.push(i);
        if (inl.length > bestIn.length) { bestIn = inl; best = T; }
    }
    if (bestIn.length >= 3) best = umeyama(bestIn.map(i => A[i]), bestIn.map(i => B[i]));
    return { T: best, inliers: bestIn };
}

/* =========================================================================================
 * ICP: align point cloud `src` onto `dst` with a similarity transform
 *   loop: transform src -> nearest neighbour in dst (k-d tree) -> keep the best `trim` fraction
 *         and pairs closer than 3x the median distance -> Umeyama on the kept pairs
 * ========================================================================================= */
export async function icpSim3(src, dst, T0, opt = {}) {
    const iters = opt.iters ?? 30, trim = opt.trim ?? 0.8, tree = buildKdTree(dst);
    let T = { s: T0.s, R: T0.R.slice(), t: T0.t.slice() };
    const rmsHist = [];
    for (let it = 0; it < iters; it++) {
        const pairs = src.map(p => { const q = applySim(T, p), [j, d] = tree.nearest(q); return [p, dst[j], d]; });
        const ds = pairs.map(p => p[2]).sort((a, b) => a - b), med = ds[ds.length >> 1];
        const cut = Math.min(ds[Math.floor(ds.length * trim)], 3 * med);
        const kept = pairs.filter(p => p[2] <= cut);
        rmsHist.push(Math.sqrt(kept.reduce((s, p) => s + p[2] * p[2], 0) / kept.length));
        const Tn = umeyama(kept.map(p => p[0]), kept.map(p => p[1]));
        const change = Math.abs(Tn.s / T.s - 1) + norm(sub(Tn.t, T.t)) / (1e-9 + norm(T.t) + T.s);
        T = Tn;
        if (opt.onIter) opt.onIter(rmsHist);
        if (change < 1e-7) break;
        if (it % 3 === 2) await tick();
    }
    // final RMS with the last transform
    const fin = src.map(p => tree.nearest(applySim(T, p))[1]).sort((a, b) => a - b);
    const cutF = Math.min(fin[Math.floor(fin.length * trim)], 3 * fin[fin.length >> 1]);
    const keptF = fin.filter(d => d <= cutF);
    rmsHist.push(Math.sqrt(keptF.reduce((s, d) => s + d * d, 0) / keptF.length));
    return { T, rmsHist };
}

/** move camera (R, t) of frame B into frame A, given X_A = s Q X_B + T */
export function transformCam(cam, T) {
    const R = mulMM(cam.R, matT(T.R)), RT = mulMV(R, T.t);
    return { R, t: [T.s * cam.t[0] - RT[0], T.s * cam.t[1] - RT[1], T.s * cam.t[2] - RT[2]] };
}
export { dot };
