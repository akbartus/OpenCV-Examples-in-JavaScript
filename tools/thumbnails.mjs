// Regenerates the gallery thumbnails thumbs/<folder>__<page>.jpg for every tile in index.html.
// Usage:  node tools/thumbnails.mjs [baseUrl] [filter]
//   baseUrl defaults to http://localhost:8130 (serve the repo root with a static server that supports HTTP Range
//   requests, needed for video seeking). filter: only pages whose path contains this text.
// For each demo it opens the page in headless Chrome, waits for OpenCV.js, presses the page's sample/start button,
// waits, and captures the main visual (the largest canvas / image / video stage) at 480 px wide.
// No dependencies: drives Google Chrome through the DevTools protocol (Node >= 22 for WebSocket).
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync, readFileSync, mkdtempSync, statSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const BASE = process.argv[2] || 'http://localhost:8130';
const FILTER = process.argv[3] || '';
const OUT = join(ROOT, 'thumbs');
const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const WIDTH = 480;

// per-page overrides: start = JS to run instead of the generic button press, wait = seconds, pick = CSS selector
// of the element to capture (default: the largest visible canvas/img/video, or its .stage wrapper)
export const OVERRIDES = {
    // reconstruct, then densify (SGBM) and capture the dense 3D view
    'structure_from_motion/index.html': { wait: 3, pick: '#view3d canvas', start: `(async () => {
        const $ = id => document.getElementById(id), sleep = ms => new Promise(r => setTimeout(r, ms));
        $('run').click();
        for (let i = 0; i < 300 && $('densify').disabled; i++) await sleep(500);
        $('densify').click(); await sleep(1000);
        for (let i = 0; i < 300 && /Densifying/.test($('status').textContent); i++) await sleep(500);
        return 'reconstruct + densify';
    })()` },
    // full pipeline: run it (densify follows automatically) and capture the 3D view
    'structure_from_motion/pipeline.html': { wait: 3, pick: '#view3d canvas', start: `(async () => {
        const $ = id => document.getElementById(id), sleep = ms => new Promise(r => setTimeout(r, ms));
        for (let i = 0; i < 240 && $('run').disabled; i++) await sleep(500);
        $('run').click(); await sleep(1500);
        for (let i = 0; i < 400 && $('densify').disabled; i++) await sleep(500);
        for (let i = 0; i < 200 && /Densif|Running|Matching|Adding|Bundle/i.test($('status').textContent); i++) await sleep(500);
        return 'run pipeline';
    })()` },
    // RGB-D: run odometry so the 3D view shows the fused map and both trajectories
    'rgbd_processing/index.html': { wait: 3, pick: '#view3d canvas', start: `(async () => {
        const $ = id => document.getElementById(id), sleep = ms => new Promise(r => setTimeout(r, ms));
        for (let i = 0; i < 240 && $('runOdo').disabled; i++) await sleep(500);
        $('runOdo').click(); await sleep(1000);
        for (let i = 0; i < 240 && !/done/i.test(document.body.innerText); i++) await sleep(500);
        return 'run odometry';
    })()` },
    // curved label: play the synthetic video a few seconds so the overlay is on the label
    'curved_image_tracking/index.html': { wait: 0.6, pick: '#view', start: `(async () => {
        const $ = id => document.getElementById(id), sleep = ms => new Promise(r => setTimeout(r, ms));
        for (let i = 0; i < 240 && $('btnVideo').disabled; i++) await sleep(500);
        $('btnVideo').click();
        return 'play synthetic video';
    })()` },
    'background_removal/backgroundSubtractionMOG2.html': { wait: 6, pick: '#compOut' },
    // before | after split view shows what the effect does
    'invisibility_cloak/invisibilityCloak.html': { wait: 2.8, pick: '#view', start: `(async () => {
        document.getElementById('btnSample').click();
        await new Promise(r => setTimeout(r, 1500));
        const v = document.getElementById('viewMode'); v.value = 'split'; v.dispatchEvent(new Event('change'));
        return 'sample + split view';
    })()` },
    'structure_from_motion/pipeline.html': { wait: 60 },
    'panorama_stitching/panoramaStitching.html': { wait: 20 },
    'number_plate_recognition/anpr.html': { wait: 10 },
    'background_removal/grabCutImage.html': { wait: 8 },
    'rapid_3d_tracking/index.html': { wait: 8 },
    'deformable_tracking/deformableTracking.html': { wait: 8 },
    'image_tracking/planarImageTracking.html': { wait: 6 },
};

export const thumbName = href => href.replace(/\.html$/, '').replace(/\//g, '__') + '.jpg';
export function tiles() {
    const html = readFileSync(join(ROOT, 'index.html'), 'utf8');
    return [...html.matchAll(/<a class="tile" href="([^"]+)"/g)].map(m => m[1]);
}

// generic start: press the first toolbar button that plays a sample / runs the demo (never the camera)
const GENERIC_START = `(() => {
    const re = /sample|play|video|demo|run|detect|stitch|load|start|reconstruct|scan|grade|match|decode|process/i;
    const bad = /camera|webcam|stop|pause|reset|download|clear|calib|capture/i;
    const b = [...document.querySelectorAll('button')].find(b => !b.disabled && b.offsetParent && re.test(b.textContent) && !bad.test(b.textContent));
    if (b) b.click();
    return b ? b.textContent.trim() : null;
})()`;

// the main visual: biggest visible canvas / img / video in the page body (not the app bar), using the .stage
// wrapper when the element is one of the stacked overlay canvases
const PICK = sel => `(() => {
    let best = null, area = 0;
    const els = ${sel ? `[document.querySelector(${JSON.stringify(sel)})]` : `[...document.querySelectorAll('canvas, img, video')]`};
    for (let el of els) {
        if (!el || el.closest('.app-bar, .code-box')) continue;
        if (el.closest('.stage')) el = el.closest('.stage');
        const r = el.getBoundingClientRect();
        if (r.width < 120 || r.height < 80 || getComputedStyle(el).visibility === 'hidden') continue;
        if (r.width * r.height > area) { area = r.width * r.height; best = r; }
    }
    return best && { x: best.left + scrollX, y: best.top + scrollY, w: best.width, h: best.height };
})()`;

const sleep = ms => new Promise(r => setTimeout(r, ms));

async function main() {
    mkdirSync(OUT, { recursive: true });
    const profile = mkdtempSync(join(tmpdir(), 'cvjs-thumbs-'));
    const port = 9300 + Math.floor(Math.random() * 500);
    const chrome = spawn(CHROME, [
        '--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`,
        '--window-size=1280,1000', '--hide-scrollbars', '--no-first-run', '--no-default-browser-check',
        '--force-color-profile=srgb', '--autoplay-policy=no-user-gesture-required', 'about:blank'], { stdio: 'ignore' });
    try {
        let ws;
        for (let i = 0; i < 50 && !ws; i++) {
            try {
                const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
                const page = list.find(t => t.type === 'page');
                if (page) ws = page.webSocketDebuggerUrl;
            } catch { await sleep(200); }
        }
        const sock = new WebSocket(ws);
        await new Promise((res, rej) => { sock.onopen = res; sock.onerror = rej; });
        let id = 0; const pending = new Map();
        sock.onmessage = ev => { const m = JSON.parse(ev.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } };
        const send = (method, params = {}) => new Promise(res => { const i = ++id; pending.set(i, res); sock.send(JSON.stringify({ id: i, method, params })); });
        const evaluate = async expr => (await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true })).result?.result?.value;

        await send('Page.enable');
        await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 1000, deviceScaleFactor: 1, mobile: false });
        await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'light' }] });

        for (const href of tiles()) {
            if (FILTER && !href.includes(FILTER)) continue;
            const o = OVERRIDES[href] || {};
            await send('Page.navigate', { url: `${BASE}/${href}` });
            for (let i = 0; i < 300; i++) {       // wait until the page says OpenCV is ready (max 60 s)
                const ready = await evaluate(`(() => { const s = document.getElementById('status'); return !s || /ready|detected|done|loaded|found/i.test(s.textContent); })()`);
                if (ready && i > 5) break;
                await sleep(200);
            }
            const pressed = await evaluate(o.start || GENERIC_START);
            await sleep((o.wait || 5) * 1000);
            const r = await evaluate(PICK(o.pick));
            if (!r) { console.log('NO VISUAL', href); continue; }
            const shot = await send('Page.captureScreenshot', {
                format: 'jpeg', quality: 82, captureBeyondViewport: true,
                clip: { x: r.x, y: r.y, width: r.w, height: r.h, scale: Math.min(1, WIDTH / r.w) } });
            writeFileSync(join(OUT, thumbName(href)), Buffer.from(shot.result.data, 'base64'));
            console.log('saved', thumbName(href), `(${Math.round(r.w)}x${Math.round(r.h)}, pressed: ${pressed})`);
        }
        sock.close();
    } finally {
        chrome.kill();
    }
    stampIndex();
}

// cache-busting: index.html refers to each thumbnail as thumbs/<name>.jpg?v=<file time>, so browsers show new captures
export function stampIndex() {
    const p = join(ROOT, 'index.html');
    const html = readFileSync(p, 'utf8').replace(/src="(thumbs\/[^"?]+\.jpg)(\?v=\d+)?"/g, (m, f) => {
        try { return `src="${f}?v=${Math.round(statSync(join(ROOT, f)).mtimeMs / 1000)}"`; } catch { return m; }
    });
    writeFileSync(p, html);
}
if (process.argv[1] === fileURLToPath(import.meta.url) && process.argv[2] === '--stamp') stampIndex();
else if (process.argv[1] === fileURLToPath(import.meta.url)) main().catch(e => { console.error(e); process.exit(1); });
