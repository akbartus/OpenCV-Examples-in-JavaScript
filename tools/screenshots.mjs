// Regenerates docs/screenshots/*.png for the README.
// Usage:  node tools/screenshots.mjs [baseUrl] [onlyName]
//   baseUrl defaults to http://localhost:8130 (serve the repo root with any static server first).
// No dependencies: drives a headless Google Chrome through the DevTools protocol (Node >= 22 for WebSocket).
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync, mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const BASE = process.argv[2] || 'http://localhost:8130';
const ONLY = process.argv[3];
const OUT = join(ROOT, 'docs', 'screenshots');
const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';

// name, page, JS to run once OpenCV is ready (usually: press the sample button), seconds to wait afterwards
const click = id => `document.getElementById('${id}')?.click()`;
export const SHOTS = [
    ['gallery', 'index.html', '', 1],
    ['aruco-pose-threejs', 'aruco_markers/arucoPoseThreejs.html', click('btnDemo'), 4],
    ['aruco-detection', 'aruco_markers/arucoMarkerDetectionImage.html', '', 1],
    ['planar-image-tracking', 'image_tracking/planarImageTracking.html', click('btnDemo'), 5],
    ['rapid-3d-tracking', 'rapid_3d_tracking/index.html', click('btnDemo') + ';' + click('btnSample'), 6],
    ['deformable-tracking', 'deformable_tracking/deformableTracking.html', click('btnDemo') + ';' + click('btnSample'), 6],
    ['structure-from-motion', 'structure_from_motion/index.html', click('btnRun') + ';' + click('btnSample'), 25],
    ['lane-tracking', 'lane_tracking/laneTracking.html', click('btnSample'), 5],
    ['number-plate-recognition', 'number_plate_recognition/anpr.html', click('btnDetect') + ';' + click('btnSample'), 6],
    ['panorama-stitching', 'panorama_stitching/panoramaStitching.html', click('btnStitch') + ';' + click('btnSample'), 20],
    ['document-scanner', 'rectangle_detection_doc_scanner/docScanner.html', '', 2],
    ['invisibility-cloak', 'invisibility_cloak/invisibilityCloak.html', click('btnSample'), 4],
    ['background-removal-video', 'background_removal/backgroundSubtractionMOG2.html', click('btnSample'), 6],
    ['background-removal-grabcut', 'background_removal/grabCutImage.html', click('btnRun'), 6],
    ['camshift-tracking', 'camshift_tracking/camShiftTracking.html', click('btnSample'), 5],
    ['shape-detection', 'shape_detect_matching/shapeDetectionImage.html', '', 2],
    ['template-matching', 'template_matching/templateMatchingMulti.html', '', 2],
    ['qr-code', 'qr_code_reading/QRCodeReadingImage.html', '', 2],
    ['bubble-sheet-grading', 'bubble_sheet_grading_paper/index.html', '', 3],
];

const sleep = ms => new Promise(r => setTimeout(r, ms));

async function main() {
    mkdirSync(OUT, { recursive: true });
    const profile = mkdtempSync(join(tmpdir(), 'cvjs-shots-'));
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

        for (const [name, page, action, wait] of SHOTS) {
            if (ONLY && name !== ONLY) continue;
            await send('Page.navigate', { url: `${BASE}/${page}` });
            // wait until the page says OpenCV is ready (or 40 s)
            for (let i = 0; i < 200; i++) {
                const ready = await evaluate(`(() => { const s = document.getElementById('status'); return !s || /ready|detected|done|loaded/i.test(s.textContent); })()`);
                if (ready && i > 2) break;
                await sleep(200);
            }
            if (action) await evaluate(action);
            await sleep(wait * 1000);
            // capture the first screen (app bar, title and the demo itself)
            const shot = await send('Page.captureScreenshot', { format: 'png', clip: { x: 0, y: 0, width: 1280, height: 1000, scale: 0.75 } });
            writeFileSync(join(OUT, `${name}.png`), Buffer.from(shot.result.data, 'base64'));
            console.log('saved', name);
        }
        sock.close();
    } finally {
        chrome.kill();
    }
}
main().catch(e => { console.error(e); process.exit(1); });
