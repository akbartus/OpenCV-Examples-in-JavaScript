// Shared UI glue for every example (works with assets/style.css).
//  - adds the top app bar with a back link to the gallery, if the page has none
//  - turns #status into a chip that goes green once OpenCV.js reports it is ready
(function () {
    const root = document.currentScript && document.currentScript.src
        ? new URL('..', document.currentScript.src).href : '../';

    function init() {
        if (!document.querySelector('.app-bar')) {
            const bar = document.createElement('header');
            bar.className = 'app-bar';
            bar.innerHTML =
                `<a class="back" href="${root}index.html" title="All examples" aria-label="All examples">&#8592;</a>` +
                `<a class="brand" href="${root}index.html" style="text-decoration:none">${logo()}<span><b>OpenCV.js</b> Examples</span></a>`;
            document.body.prepend(bar);
        }
        layoutText();
        addCodePanel();
        const status = document.getElementById('status');
        if (status) {
            const update = () => status.classList.toggle('ready', /ready|detected|done|loaded/i.test(status.textContent));
            update();
            new MutationObserver(update).observe(status, { childList: true, characterData: true, subtree: true });
        }
    }


    // Text layout for every demo page (not the gallery):
    //  - explanatory text (paragraphs, headings with text under them, lists, tables) that sits directly on the page
    //    background is grouped into white cards, like the textured 3D tracking page;
    //  - credits / licence text is collected into one tinted "Credits & licences" box at the end of the page, and
    //    credit lines inside figure captions get the same tint, so attributions stand out.
    // Elements keep their ids, so page scripts that update them (e.g. a per-sample credit line) still work.
    const LICENCE = /(licen[cs]e|\bCC[ -]?BY\b|\bCC0\b|public domain|Apache[- ]2|\bMIT\b|\bBSD\b|Creative Commons|courtesy of|©)/i;
    function isCredit(el) {
        if (el.classList.contains('credit') || el.classList.contains('credits')) return true;
        const t = el.textContent;
        return LICENCE.test(t) && /(sample|video|photo|image|model|picture|clip|data ?set|texture|footage|credit|source|by )/i.test(t)
            && t.length < 1500 && !el.querySelector('canvas, video, button, input, select');
    }
    function layoutText() {
        const h1 = document.querySelector('h1');
        if (!h1 || document.querySelector('.grid')) return;          // the gallery keeps its own layout
        const host = h1.parentElement;
        const kids = [...host.children];
        const firstLead = kids.find(e => e.matches('p.lead'));
        const credits = [];
        const PROSE = 'p, h2, h3, h4, ul, ol, table, dl, details, blockquote, div.note';
        let run = [];
        const flush = () => {
            // a run of headings only is a section title for the controls that follow: leave it as it is
            if (run.some(e => !/^H[2-4]$/.test(e.tagName))) {
                const card = document.createElement('div');
                card.className = 'card prose';
                run[0].before(card);
                run.forEach(e => card.append(e));
            }
            run = [];
        };
        for (const el of kids) {
            const skip = el === h1 || el === firstLead || el.id === 'status' || el.tagName === 'SCRIPT' ||
                el.classList.contains('app-bar') || el.classList.contains('code-box') || el.classList.contains('section-title');
            if (!skip && el.matches('p, div.note, p.note') && isCredit(el)) { credits.push(el); continue; }
            if (!skip && el.matches(PROSE) && !el.classList.contains('card')) { run.push(el); continue; }
            flush();
        }
        flush();
        if (credits.length) {
            const box = document.createElement('section');
            box.className = 'credits-box';
            box.innerHTML = '<h3>Credits &amp; licences</h3>';
            credits.forEach(e => box.append(e));
            const lastScript = [...host.children].find(e => e.tagName === 'SCRIPT');
            lastScript ? lastScript.before(box) : host.append(box);
        }
        document.querySelectorAll('figcaption, .card p, .card li, small').forEach(el => {
            if (!el.closest('.credits-box') && isCredit(el)) el.classList.add('credit-inline');
        });
    }

    // "Show code": every demo page <name>.html may have a minimal, self-contained, runnable version of its core
    // technique next to it, <name>.barebones.html. If it exists, a button under the page title shows its full
    // source inline, with Copy and Open buttons.
    async function addCodePanel() {
        const file = location.pathname.split('/').pop() || 'index.html';
        if (!/\.html$/.test(file) || /\.barebones\.html$/.test(file)) return;
        if (document.querySelector('.grid .tile')) return;        // the gallery has no barebones version
        const url = file.replace(/\.html$/, '.barebones.html');
        let src;
        try {
            const r = await fetch(url, { cache: 'no-store' });
            if (!r.ok) return;
            src = await r.text();
        } catch (e) { return; }
        const anchor = document.querySelector('p.lead') || document.querySelector('h1');
        if (!anchor) return;
        const box = document.createElement('div');
        box.className = 'code-box';
        box.innerHTML =
            '<div class="code-actions">' +
            '<button type="button" class="tonal code-toggle" aria-expanded="false">&lt;/&gt; Show code</button>' +
            '<span class="code-hint">Minimal version of this demo: one HTML file, copy it and open it in a browser.</span></div>' +
            '<div class="code-panel" hidden>' +
            '<div class="code-head"><span class="code-tabs" role="tablist"></span><span class="code-file">' + url + '</span>' +
            '<button type="button" class="text code-copy">Copy</button>' +
            '<a class="code-open" href="' + url + '" target="_blank" rel="noopener">Open</a></div>' +
            '<pre class="code"><code></code></pre></div>';
        // split the file into its HTML markup, CSS (<style>) and JS (inline <script>) parts
        const css = [...src.matchAll(/<style[^>]*>([\s\S]*?)<\/style>/gi)].map(m => dedent(m[1])).join('\n');
        const js = [...src.matchAll(/<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/gi)].map(m => dedent(m[1])).join('\n');
        const html = src.replace(/(<style[^>]*>)[\s\S]*?(<\/style>)/gi, '$1 /* see CSS */ $2')
                        .replace(/(<script(?![^>]*\bsrc=)[^>]*>)[\s\S]*?(<\/script>)/gi, '$1 /* see JS */ $2');
        const parts = [['HTML', html], ['CSS', css], ['JS', js], ['Full file', src]].filter(p => p[1].trim());
        let current = src;
        const code = box.querySelector('code'), tabs = box.querySelector('.code-tabs');
        const show = i => {
            current = parts[i][1];
            code.innerHTML = highlight(current);
            [...tabs.children].forEach((t, j) => t.setAttribute('aria-selected', String(i === j)));
        };
        parts.forEach((p, i) => {
            const t = document.createElement('button');
            t.type = 'button'; t.className = 'text code-tab'; t.setAttribute('role', 'tab'); t.textContent = p[0];
            t.onclick = () => show(i);
            tabs.append(t);
        });
        show(parts.length - 1);
        anchor.after(box);
        const btn = box.querySelector('.code-toggle'), panel = box.querySelector('.code-panel');
        btn.onclick = () => {
            panel.hidden = !panel.hidden;
            btn.setAttribute('aria-expanded', String(!panel.hidden));
            btn.innerHTML = panel.hidden ? '&lt;/&gt; Show code' : '&lt;/&gt; Hide code';
        };
        const copy = box.querySelector('.code-copy');
        copy.onclick = async () => {
            try { await navigator.clipboard.writeText(current); copy.textContent = 'Copied'; }
            catch (e) {                                   // clipboard API blocked: select the text instead
                const range = document.createRange(); range.selectNodeContents(box.querySelector('code'));
                const sel = getSelection(); sel.removeAllRanges(); sel.addRange(range); copy.textContent = 'Press Ctrl/Cmd+C';
            }
            setTimeout(() => copy.textContent = 'Copy', 1500);
        };
    }

    function dedent(t) {
        t = t.replace(/^\n+|\s+$/g, '');
        const ind = Math.min(...t.split('\n').filter(l => l.trim()).map(l => l.match(/^ */)[0].length));
        return t.split('\n').map(l => l.slice(ind)).join('\n') + '\n';
    }

    // tiny highlighter: escapes HTML, then colours comments and strings (enough for short examples)
    function highlight(s) {
        const esc = t => t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
        const re = /(<!--[\s\S]*?-->|\/\*[\s\S]*?\*\/|\/\/[^\n]*)|('(?:\\.|[^'\\\n])*'|"(?:\\.|[^"\\\n])*"|`(?:\\.|[^`\\])*`)/g;
        let out = '', last = 0, m;
        while ((m = re.exec(s))) {
            // "//" inside a URL like https://... is not a comment
            if (m[1] && m[1].startsWith('//') && /[:\w]$/.test(s.slice(Math.max(0, m.index - 1), m.index))) continue;
            out += esc(s.slice(last, m.index)) + `<span class="${m[1] ? 'c' : 's'}">${esc(m[0])}</span>`;
            last = m.index + m[0].length;
        }
        return out + esc(s.slice(last));
    }

    function logo() {
        // a neutral camera-lens icon (deliberately NOT the OpenCV logo, which is a trademark of OpenCV.org)
        return '<svg class="logo" viewBox="0 0 32 32" aria-hidden="true">' +
            '<rect x="3" y="8" width="26" height="18" rx="4" fill="#1a73e8"/>' +
            '<rect x="10" y="5" width="8" height="5" rx="1.5" fill="#1a73e8"/>' +
            '<circle cx="16" cy="17" r="6" fill="#fff"/><circle cx="16" cy="17" r="3.2" fill="#1a73e8"/></svg>';
    }

    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
})();
