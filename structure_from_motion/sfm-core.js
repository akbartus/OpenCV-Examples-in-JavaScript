/* sfm-core.js - small, readable building blocks for incremental Structure from Motion with OpenCV.js
 * (used by pipeline.html; index.html keeps its own inline copy so it can be read top to bottom).
 *
 * Data model
 *   data = { views, pairs, tracks, kpTrack }      everything that does NOT depend on camera poses
 *     views[i]  = { name, canvas, w, h, pixels, kp: Float64Array(2N), desc: cv.Mat, size }
 *     pairs     = { "i-j": { i, j, matches, inl, F, hInl } }      (i < j; inl = fundamental-matrix inliers)
 *     tracks[t] = { obs: [[view, kp], ...], color: [r,g,b] }       one physical point seen in >= 2 images
 *     kpTrack[view][kp] = track id or -1
 *   rec  = one reconstruction over a subset of views (several can share the same data):
 *     { data, subset: Set, k (focal factor), cams: [ {R: 9, t: 3} | null ], X: [ [x,y,z] | null ],
 *       bad: [ Set of views ], order: [view...], init: [a, b] }
 *     focal of view v = rec.k * views[v].size, principal point = views[v].cx/cy
 *
 * Every OpenCV.js object is deleted after use. The global `cv` must already be resolved.
 */

export const RATIO = 0.8, F_THRESH = 1.5, REPROJ_MAX = 4.0, MIN_ANGLE = 1.5;

// ---------------------------------------------------------------------------- small 3D math
export const matT = R => [R[0], R[3], R[6], R[1], R[4], R[7], R[2], R[5], R[8]];
export const mulMV = (R, x) => [R[0] * x[0] + R[1] * x[1] + R[2] * x[2], R[3] * x[0] + R[4] * x[1] + R[5] * x[2], R[6] * x[0] + R[7] * x[1] + R[8] * x[2]];
export function mulMM(A, B) {
    const C = new Array(9);
    for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) C[3 * r + c] = A[3 * r] * B[c] + A[3 * r + 1] * B[3 + c] + A[3 * r + 2] * B[6 + c];
    return C;
}
export const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
export const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
export const norm = a => Math.hypot(a[0], a[1], a[2]);
/** rotation matrix from an angle-axis vector (Rodrigues formula) */
export function expSO3(w) {
    const th = norm(w);
    if (th < 1e-12) return [1, -w[2], w[1], w[2], 1, -w[0], -w[1], w[0], 1];
    const k = w.map(x => x / th), c = Math.cos(th), s = Math.sin(th), v = 1 - c;
    return [c + k[0] * k[0] * v, k[0] * k[1] * v - k[2] * s, k[0] * k[2] * v + k[1] * s,
        k[1] * k[0] * v + k[2] * s, c + k[1] * k[1] * v, k[1] * k[2] * v - k[0] * s,
        k[2] * k[0] * v - k[1] * s, k[2] * k[1] * v + k[0] * s, c + k[2] * k[2] * v];
}
export const camCenter = cam => mulMV(matT(cam.R), cam.t).map(c => -c);   // C = -R^T t

// ---------------------------------------------------------------------------- features
export function makeView(name, canvas, cx, cy) {
    const w = canvas.width, h = canvas.height;
    return { name, canvas, w, h, size: Math.max(w, h), cx: cx ?? w / 2, cy: cy ?? h / 2,
        pixels: canvas.getContext('2d').getImageData(0, 0, w, h).data };
}
export function detectFeatures(v, kind = 'akaze', maxKp = 3000) {
    const rgba = cv.imread(v.canvas), gray = new cv.Mat();
    cv.cvtColor(rgba, gray, cv.COLOR_RGBA2GRAY);
    const det = kind === 'orb' ? new cv.ORB(maxKp) : new cv.AKAZE();
    let kpv = new cv.KeyPointVector();
    const desc = new cv.Mat(), none = new cv.Mat();
    let thr = 0.0002;   // AKAZE: lower the threshold on weakly textured images until there are enough points
    while (true) {
        if (kind !== 'orb') det.setThreshold(thr);
        det.detect(gray, kpv, none);
        if (kind === 'orb' || kpv.size() >= 2500 || thr < 0.00002) break;
        thr /= 2.5;
    }
    if (kpv.size() > maxKp) {   // keep the strongest maxKp keypoints: matching cost grows with N^2
        const all = []; for (let i = 0; i < kpv.size(); i++) all.push(kpv.get(i));
        all.sort((a, b) => b.response - a.response);
        const keep = new cv.KeyPointVector(); all.slice(0, maxKp).forEach(k => keep.push_back(k));
        kpv.delete(); kpv = keep;
    }
    det.compute(gray, kpv, desc);
    const n = kpv.size(), kp = new Float64Array(2 * n);
    for (let i = 0; i < n; i++) { const p = kpv.get(i).pt; kp[2 * i] = p.x; kp[2 * i + 1] = p.y; }
    if (v.desc) v.desc.delete();
    v.kp = kp; v.desc = desc;
    rgba.delete(); gray.delete(); kpv.delete(); none.delete(); det.delete();
}
/** which image pairs to match: all pairs, or only neighbours in capture order (+ wrap-around for a loop) */
export function pairList(n, window = 0, loop = false) {
    const out = [];
    for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) {
        const d = loop ? Math.min(j - i, n - (j - i)) : j - i;
        if (!window || d <= window) out.push([i, j]);
    }
    return out;
}

// ---------------------------------------------------------------------------- matching
function knnRatio(matcher, d1, d2) {
    const mv = new cv.DMatchVectorVector(), out = new Map();
    matcher.knnMatch(d1, d2, mv, 2);
    for (let i = 0; i < mv.size(); i++) {
        const m = mv.get(i);
        if (m.size() === 2) { const a = m.get(0), b = m.get(1); if (a.distance < RATIO * b.distance) out.set(a.queryIdx, a.trainIdx); }
        m.delete();
    }
    mv.delete();
    return out;
}
export function ptsMat(v, idx) {
    const a = new Float64Array(2 * idx.length);
    idx.forEach((k, n) => { a[2 * n] = v.kp[2 * k]; a[2 * n + 1] = v.kp[2 * k + 1]; });
    return cv.matFromArray(idx.length, 1, cv.CV_64FC2, a);
}
/** ratio test + cross-check + RANSAC fundamental matrix (+ homography test for pure rotation) */
export function matchPair(data, i, j) {
    const A = data.views[i], B = data.views[j];
    const matcher = new cv.BFMatcher(cv.NORM_HAMMING, false);
    const ab = knnRatio(matcher, A.desc, B.desc), ba = knnRatio(matcher, B.desc, A.desc);
    matcher.delete();
    const matches = [];
    for (const [qa, tb] of ab) if (ba.get(tb) === qa) matches.push([qa, tb]);
    const pr = { i, j, matches, inl: [], F: null, hInl: 0 };
    if (matches.length >= 15) {
        const p1 = ptsMat(A, matches.map(m => m[0])), p2 = ptsMat(B, matches.map(m => m[1])), mask = new cv.Mat();
        const F = cv.findFundamentalMat(p1, p2, cv.FM_RANSAC, F_THRESH, 0.999, 2000, mask);
        if (F.rows === 3 && F.cols === 3) { pr.F = Array.from(F.data64F); pr.inl = matches.filter((m, n) => mask.data[n]); }
        p1.delete(); p2.delete(); mask.delete(); F.delete();
        if (pr.inl.length >= 8) {
            const q1 = ptsMat(A, pr.inl.map(m => m[0])), q2 = ptsMat(B, pr.inl.map(m => m[1]));
            const hm = new cv.Mat(), H = cv.findHomography(q1, q2, cv.RANSAC, 3.0, hm);
            pr.hInl = H.rows ? cv.countNonZero(hm) : 0;
            [q1, q2, hm, H].forEach(x => x.delete());
        }
    }
    data.pairs[i + '-' + j] = pr;
    return pr;
}
export const getPair = (data, i, j) => i < j ? data.pairs[i + '-' + j] : data.pairs[j + '-' + i];

/** chain pairwise inlier matches into tracks with union-find */
export function buildTracks(data) {
    const { views, pairs } = data;
    const off = [0]; views.forEach(v => off.push(off[off.length - 1] + v.kp.length / 2));
    const parent = new Int32Array(off[views.length]).map((_, n) => n);
    const find = x => { while (parent[x] !== x) { parent[x] = parent[parent[x]]; x = parent[x]; } return x; };
    for (const key in pairs) {
        const p = pairs[key];
        for (const [a, b] of p.inl) { const ra = find(off[p.i] + a), rb = find(off[p.j] + b); if (ra !== rb) parent[ra] = rb; }
    }
    const groups = new Map();
    views.forEach((v, vi) => {
        for (let k = 0; k < v.kp.length / 2; k++) {
            const r = find(off[vi] + k);
            if (!groups.has(r)) groups.set(r, []);
            groups.get(r).push([vi, k]);
        }
    });
    data.tracks = []; data.kpTrack = views.map(v => new Int32Array(v.kp.length / 2).fill(-1));
    for (const obs of groups.values()) {
        if (obs.length < 2 || new Set(obs.map(o => o[0])).size !== obs.length) continue;   // drop ambiguous tracks
        const id = data.tracks.length, [v0, k0] = obs[0], V = views[v0];
        const px = 4 * (Math.round(V.kp[2 * k0 + 1]) * V.w + Math.round(V.kp[2 * k0]));
        data.tracks.push({ obs, color: [V.pixels[px], V.pixels[px + 1], V.pixels[px + 2]] });
        for (const [vi, k] of obs) data.kpTrack[vi][k] = id;
    }
}

// ---------------------------------------------------------------------------- reconstruction state
export function newRec(data, subset, k) {
    return { data, subset: new Set(subset), k, cams: data.views.map(() => null), X: data.tracks.map(() => null),
        bad: data.tracks.map(() => new Set()), order: [], init: null };
}
export function cloneRec(r) {
    return { ...r, subset: new Set(r.subset), cams: r.cams.map(c => c && { R: c.R.slice(), t: c.t.slice() }),
        X: r.X.map(x => x && x.slice()), bad: r.bad.map(s => new Set(s)), order: r.order.slice(), init: r.init && r.init.slice() };
}
export const focal = (rec, v) => rec.k * rec.data.views[v].size;
export function project(rec, v, X) {
    const c = rec.cams[v], V = rec.data.views[v], f = focal(rec, v);
    const p = mulMV(c.R, X); p[0] += c.t[0]; p[1] += c.t[1]; p[2] += c.t[2];
    return [f * p[0] / p[2] + V.cx, f * p[1] / p[2] + V.cy, p[2]];
}
export function reprojErr(rec, v, k, X) {
    const p = project(rec, v, X), V = rec.data.views[v];
    return p[2] <= 0 ? Infinity : Math.hypot(p[0] - V.kp[2 * k], p[1] - V.kp[2 * k + 1]);
}
export function angleDeg(X, ca, cb) {
    const r1 = sub(X, camCenter(ca)), r2 = sub(X, camCenter(cb));
    return Math.acos(Math.min(1, Math.max(-1, dot(r1, r2) / (norm(r1) * norm(r2))))) * 180 / Math.PI;
}
function Kmat(rec, v) { const V = rec.data.views[v], f = focal(rec, v); return cv.matFromArray(3, 3, cv.CV_64F, [f, 0, V.cx, 0, f, V.cy, 0, 0, 1]); }
function Pmat(rec, v) {
    const { R, t } = rec.cams[v], V = rec.data.views[v], f = focal(rec, v);
    const Rt = [R[0], R[1], R[2], t[0], R[3], R[4], R[5], t[1], R[6], R[7], R[8], t[2]], Kv = [f, 0, V.cx, 0, f, V.cy, 0, 0, 1], P = [];
    for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) P.push(Kv[3 * r] * Rt[c] + Kv[3 * r + 1] * Rt[4 + c] + Kv[3 * r + 2] * Rt[8 + c]);
    return cv.matFromArray(3, 4, cv.CV_64F, P);
}
const obsIn = (tr, v) => { const o = tr.obs.find(o => o[0] === v); return o ? o[1] : -1; };

/** cv.triangulatePoints for the given tracks seen by views a and b; keeps only well-conditioned points */
export function triangulate(rec, a, b, ids) {
    if (!ids.length) return [];
    const { views, tracks } = rec.data, n = ids.length, A = new Float64Array(2 * n), B = new Float64Array(2 * n);
    const ka = ids.map(id => obsIn(tracks[id], a)), kb = ids.map(id => obsIn(tracks[id], b));
    for (let m = 0; m < n; m++) {
        A[m] = views[a].kp[2 * ka[m]]; A[n + m] = views[a].kp[2 * ka[m] + 1];
        B[m] = views[b].kp[2 * kb[m]]; B[n + m] = views[b].kp[2 * kb[m] + 1];
    }
    const P1 = Pmat(rec, a), P2 = Pmat(rec, b), m1 = cv.matFromArray(2, n, cv.CV_64F, A), m2 = cv.matFromArray(2, n, cv.CV_64F, B), out = new cv.Mat();
    cv.triangulatePoints(P1, P2, m1, m2, out);
    const d = out.type() === cv.CV_64F ? out.data64F : out.data32F, res = [];
    for (let m = 0; m < n; m++) {
        const w = d[3 * n + m];
        if (Math.abs(w) < 1e-12) continue;
        const X = [d[m] / w, d[n + m] / w, d[2 * n + m] / w];
        if (reprojErr(rec, a, ka[m], X) < REPROJ_MAX && reprojErr(rec, b, kb[m], X) < REPROJ_MAX && angleDeg(X, rec.cams[a], rec.cams[b]) >= MIN_ANGLE)
            res.push([ids[m], X]);
    }
    [P1, P2, m1, m2, out].forEach(x => x.delete());
    return res;
}

// ---------------------------------------------------------------------------- two-view initialisation
function recoverPose(rec, i, j) {
    const p = getPair(rec.data, i, j);
    if (!p || p.inl.length < 30) return null;
    const V = rec.data.views, p1 = ptsMat(V[i], p.inl.map(m => m[0])), p2 = ptsMat(V[j], p.inl.map(m => m[1]));
    const K1 = Kmat(rec, i), K2 = Kmat(rec, j), dist = new cv.Mat(), E = new cv.Mat(), R = new cv.Mat(), t = new cv.Mat(), mask = new cv.Mat();
    const n = cv.recoverPose(p1, p2, K1, dist, K2, dist, E, R, t, cv.RANSAC, 0.999, 1.0, mask);
    const res = { R: Array.from(R.data64F), t: Array.from(t.data64F), n };
    [p1, p2, K1, K2, dist, E, R, t, mask].forEach(x => x.delete());
    return res;
}
/** try every pair of the subset, keep the one with the most well-triangulated points */
export function initialise(rec, log) {
    const { tracks } = rec.data, sv = [...rec.subset].sort((a, b) => a - b);
    let best = null;
    for (let x = 0; x < sv.length; x++) for (let y = x + 1; y < sv.length; y++) {
        const i = sv[x], j = sv[y], pose = recoverPose(rec, i, j);
        if (!pose) continue;
        rec.cams.fill(null);
        rec.cams[i] = { R: [1, 0, 0, 0, 1, 0, 0, 0, 1], t: [0, 0, 0] }; rec.cams[j] = { R: pose.R, t: pose.t };
        const ids = []; tracks.forEach((tr, id) => { if (obsIn(tr, i) >= 0 && obsIn(tr, j) >= 0) ids.push(id); });
        const pts = triangulate(rec, i, j, ids), p = getPair(rec.data, i, j);
        log && log.push(`  pair ${i + 1}-${j + 1}: ${p.inl.length} F-inliers, homography ${(100 * p.hInl / p.inl.length).toFixed(0)}%, ${pts.length} well-triangulated points`);
        if (!best || pts.length > best.pts.length) best = { i, j, pose, pts, hRatio: p.hInl / p.inl.length };
    }
    rec.cams.fill(null);
    if (!best || best.pts.length < 15)
        throw new Error(best && best.hRatio > 0.85 ? 'no baseline: the camera only rotated (a homography explains the matches)' : 'no image pair with enough baseline / matches');
    rec.cams[best.i] = { R: [1, 0, 0, 0, 1, 0, 0, 0, 1], t: [0, 0, 0] }; rec.cams[best.j] = { R: best.pose.R, t: best.pose.t };
    rec.X.fill(null); rec.bad.forEach(s => s.clear());
    for (const [id, X] of best.pts) rec.X[id] = X;
    rec.init = [best.i, best.j]; rec.order = [best.i, best.j];
    return best;
}

// ---------------------------------------------------------------------------- PnP registration
export function correspondences(rec, v) {
    const ids = [], kps = [];
    rec.data.kpTrack[v].forEach((id, k) => { if (id >= 0 && rec.X[id] && !rec.bad[id].has(v)) { ids.push(id); kps.push(k); } });
    return { ids, kps };
}
const TERM = () => new cv.TermCriteria(cv.TermCriteria_EPS | cv.TermCriteria_COUNT, 30, 1e-8);
/** solvePnPRansac (EPnP) + solvePnPRefineLM on the inliers; returns { nCorr, nInl } */
export function registerView(rec, v) {
    const V = rec.data.views[v], { ids, kps } = correspondences(rec, v);
    if (ids.length < 12) return { nCorr: ids.length, nInl: 0 };
    const obj = cv.matFromArray(ids.length, 1, cv.CV_64FC3, ids.flatMap(id => rec.X[id])), img = ptsMat(V, kps);
    const K = Kmat(rec, v), dist = new cv.Mat(), rvec = new cv.Mat(), tvec = new cv.Mat(), inl = new cv.Mat(), Rm = new cv.Mat();
    const ok = cv.solvePnPRansac(obj, img, K, dist, rvec, tvec, false, 1000, REPROJ_MAX, 0.999, inl, cv.SOLVEPNP_EPNP);
    let nInl = ok ? inl.rows : 0;
    if (nInl >= 12) {
        const keep = Array.from(inl.data32S);
        const o2 = cv.matFromArray(nInl, 1, cv.CV_64FC3, keep.flatMap(n => rec.X[ids[n]])), i2 = ptsMat(V, keep.map(n => kps[n]));
        cv.solvePnPRefineLM(o2, i2, K, dist, rvec, tvec, TERM());
        o2.delete(); i2.delete();
        cv.Rodrigues(rvec, Rm);
        rec.cams[v] = { R: Array.from(Rm.data64F), t: Array.from(tvec.data64F) };
        rec.order.push(v);
        // 2D-3D pairs rejected by RANSAC are marked as bad observations of this view
        const inSet = new Set(keep);
        ids.forEach((id, n) => { if (!inSet.has(n)) rec.bad[id].add(v); });
    } else nInl = 0;
    [obj, img, K, dist, rvec, tvec, inl, Rm].forEach(x => x.delete());
    return { nCorr: ids.length, nInl };
}
/** triangulate tracks seen by v and another registered view that have no 3D point yet */
export function triangulateNew(rec, v) {
    const byPartner = new Map(), Cv = camCenter(rec.cams[v]);
    rec.data.kpTrack[v].forEach(id => {
        if (id < 0 || rec.X[id]) return;
        let best = -1, bestD = 0;
        for (const [u] of rec.data.tracks[id].obs) if (u !== v && rec.cams[u]) {
            const d = norm(sub(camCenter(rec.cams[u]), Cv));
            if (d > bestD) { bestD = d; best = u; }
        }
        if (best >= 0) { if (!byPartner.has(best)) byPartner.set(best, []); byPartner.get(best).push(id); }
    });
    let n = 0;
    for (const [u, ids] of byPartner) for (const [id, X] of triangulate(rec, v, u, ids)) { rec.X[id] = X; n++; }
    return n;
}
/** unregistered view of the subset that sees the most reconstructed points */
export function nextView(rec) {
    let best = -1, bestN = 0;
    for (const v of rec.subset) if (!rec.cams[v]) { const n = correspondences(rec, v).ids.length; if (n > bestN) { bestN = n; best = v; } }
    return bestN >= 12 ? best : -1;
}
export function dropOutliers(rec, thr = REPROJ_MAX) {
    let dropped = 0;
    rec.data.tracks.forEach((tr, id) => {
        if (!rec.X[id]) return;
        let good = 0;
        for (const [v, k] of tr.obs) {
            if (!rec.cams[v] || rec.bad[id].has(v)) continue;
            if (reprojErr(rec, v, k, rec.X[id]) > thr) { rec.bad[id].add(v); dropped++; } else good++;
        }
        if (good < 2) rec.X[id] = null;
    });
    return dropped;
}
/** reprojection statistics: rms over all inlier observations + mean per view */
export function errorStats(rec) {
    const per = rec.data.views.map(() => ({ s: 0, n: 0 }));
    let s2 = 0, n = 0;
    rec.data.tracks.forEach((tr, id) => {
        if (!rec.X[id]) return;
        for (const [v, k] of tr.obs) if (rec.cams[v] && !rec.bad[id].has(v)) {
            const e = reprojErr(rec, v, k, rec.X[id]);
            s2 += e * e; n++; per[v].s += e; per[v].n++;
        }
    });
    return { rms: n ? Math.sqrt(s2 / n) : NaN, nObs: n, nPts: rec.X.filter(Boolean).length,
        nCams: rec.cams.filter(Boolean).length, perView: per.map(p => p.n ? p.s / p.n : NaN) };
}

// ---------------------------------------------------------------------------- similarity transforms
/** symmetric 4x4 eigen decomposition (Jacobi) -> eigenvector of the largest eigenvalue */
function maxEigVec4(N) {
    const A = N.map(r => r.slice()), V = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]];
    for (let sweep = 0; sweep < 50; sweep++) {
        let off = 0;
        for (let p = 0; p < 4; p++) for (let q = p + 1; q < 4; q++) off += A[p][q] * A[p][q];
        if (off < 1e-20) break;
        for (let p = 0; p < 4; p++) for (let q = p + 1; q < 4; q++) {
            if (Math.abs(A[p][q]) < 1e-30) continue;
            const th = (A[q][q] - A[p][p]) / (2 * A[p][q]), t = Math.sign(th || 1) / (Math.abs(th) + Math.sqrt(th * th + 1));
            const c = 1 / Math.sqrt(t * t + 1), s = t * c;
            for (let k = 0; k < 4; k++) { const a = A[k][p], b = A[k][q]; A[k][p] = c * a - s * b; A[k][q] = s * a + c * b; }
            for (let k = 0; k < 4; k++) { const a = A[p][k], b = A[q][k]; A[p][k] = c * a - s * b; A[q][k] = s * a + c * b; }
            for (let k = 0; k < 4; k++) { const a = V[k][p], b = V[k][q]; V[k][p] = c * a - s * b; V[k][q] = s * a + c * b; }
        }
    }
    let m = 0; for (let i = 1; i < 4; i++) if (A[i][i] > A[m][m]) m = i;
    return [V[0][m], V[1][m], V[2][m], V[3][m]];
}
/** Umeyama / Horn: similarity (s, R, t) minimising sum |s R a_i + t - b_i|^2 (closed form, quaternion method) */
export function umeyama(A, B, withScale = true) {
    const n = A.length, ca = [0, 0, 0], cb = [0, 0, 0];
    for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) { ca[k] += A[i][k] / n; cb[k] += B[i][k] / n; }
    const S = [0, 0, 0, 0, 0, 0, 0, 0, 0]; let va = 0;
    for (let i = 0; i < n; i++) {
        const a = sub(A[i], ca), b = sub(B[i], cb);
        for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) S[3 * r + c] += a[r] * b[c];
        va += dot(a, a);
    }
    const [Sxx, Sxy, Sxz, Syx, Syy, Syz, Szx, Szy, Szz] = S;
    const q = maxEigVec4([
        [Sxx + Syy + Szz, Syz - Szy, Szx - Sxz, Sxy - Syx],
        [Syz - Szy, Sxx - Syy - Szz, Sxy + Syx, Szx + Sxz],
        [Szx - Sxz, Sxy + Syx, -Sxx + Syy - Szz, Syz + Szy],
        [Sxy - Syx, Szx + Sxz, Syz + Szy, -Sxx - Syy + Szz]]);
    const [w, x, y, z] = q;
    const R = [w * w + x * x - y * y - z * z, 2 * (x * y - w * z), 2 * (x * z + w * y),
        2 * (x * y + w * z), w * w - x * x + y * y - z * z, 2 * (y * z - w * x),
        2 * (x * z - w * y), 2 * (y * z + w * x), w * w - x * x - y * y + z * z];
    let s = 1;
    if (withScale) { let num = 0; for (let i = 0; i < n; i++) num += dot(sub(B[i], cb), mulMV(R, sub(A[i], ca))); s = num / va; }
    const Rca = mulMV(R, ca), t = [cb[0] - s * Rca[0], cb[1] - s * Rca[1], cb[2] - s * Rca[2]];
    return { s, R, t };
}
export const applySim = (T, X) => { const p = mulMV(T.R, X); return [T.s * p[0] + T.t[0], T.s * p[1] + T.t[1], T.s * p[2] + T.t[2]]; };
