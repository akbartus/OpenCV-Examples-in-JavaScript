// Tiny static file server for trying the examples locally, with HTTP Range support (needed to seek in the
// sample videos) and no caching (edits show up on reload).
// Usage:  node tools/serve.mjs [port] [root]      defaults: 8080, the repository root
import { createServer } from 'node:http';
import { stat, open } from 'node:fs/promises';
import { createReadStream } from 'node:fs';
import { join, extname, normalize, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const port = +(process.argv[2] || 8080);
const root = process.argv[3] || join(dirname(fileURLToPath(import.meta.url)), '..');
const TYPES = {
    '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8',
    '.css': 'text/css; charset=utf-8', '.json': 'application/json', '.md': 'text/markdown; charset=utf-8',
    '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.gif': 'image/gif', '.svg': 'image/svg+xml',
    '.webp': 'image/webp', '.mp4': 'video/mp4', '.webm': 'video/webm', '.wasm': 'application/wasm',
    '.glb': 'model/gltf-binary', '.ply': 'application/octet-stream', '.xml': 'application/xml', '.pdf': 'application/pdf',
};

createServer(async (req, res) => {
    try {
        let path = decodeURIComponent(new URL(req.url, 'http://x').pathname);
        if (path.endsWith('/')) path += 'index.html';
        const file = normalize(join(root, path));
        if (!file.startsWith(normalize(root))) { res.writeHead(403).end(); return; }
        const st = await stat(file);
        if (st.isDirectory()) { res.writeHead(302, { Location: path + '/' }).end(); return; }
        const headers = { 'Content-Type': TYPES[extname(file).toLowerCase()] || 'application/octet-stream',
            'Accept-Ranges': 'bytes', 'Cache-Control': 'no-store' };
        const m = /bytes=(\d*)-(\d*)/.exec(req.headers.range || '');
        if (m) {
            const start = m[1] ? +m[1] : st.size - +m[2], end = m[1] && m[2] ? +m[2] : st.size - 1;
            if (start >= st.size || start > end) { res.writeHead(416, { 'Content-Range': `bytes */${st.size}` }).end(); return; }
            res.writeHead(206, { ...headers, 'Content-Range': `bytes ${start}-${end}/${st.size}`, 'Content-Length': end - start + 1 });
            if (req.method === 'HEAD') return res.end();
            createReadStream(file, { start, end }).pipe(res);
        } else {
            res.writeHead(200, { ...headers, 'Content-Length': st.size });
            if (req.method === 'HEAD') return res.end();
            createReadStream(file).pipe(res);
        }
    } catch (e) {
        res.writeHead(e.code === 'ENOENT' ? 404 : 500, { 'Content-Type': 'text/plain' }).end(e.code === 'ENOENT' ? 'Not found' : String(e));
    }
}).listen(port, () => console.log(`Serving ${root} at http://localhost:${port}/`));
