// Spot the Forgery · site builder.
// Builds docs/*.html from labs/*.md and pages/*.md with one shared shell, and injects the
// agenda + lab cards into docs/index.html from pages/index.html. No framework.
//   cd tools && npm run build
import { marked } from 'marked';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const DOCS = path.join(ROOT, 'docs');
const V = '20261226c'; // bump on every CSS/JS change
export const SITE = 'Spot the Forgery';

// ── Course model: the single source of truth for days, labs and minutes ─────────
export const DAYS = [
  { n: 1, name: 'Viewing Day', line: 'Looks right is not right.', badge: 'Viewing Day', hue: 'd1' },
  { n: 2, name: 'Sale Night', line: 'Your name is on the certificate.', badge: 'Sale Night', hue: 'd2' },
];
export const LABS = [
  { id: 'lab01', md: 'lab01-the-signature-looks-right.md', day: 1, title: 'The Signature Looks Right', sub: 'Why reading a diff is not enough', min: 45, file: 'test_premium.py', leave: 'your first piece of evidence: a test that fails on the forgery and passes on the repair' },
  { id: 'lab02', md: 'lab02-provenance.md', day: 1, title: 'Provenance', sub: 'Check the claim against the diff', min: 60, file: 'triage.py', leave: 'a script that flags the three moves a description leaves out' },
  { id: 'lab03', md: 'lab03-under-the-lamp.md', day: 1, title: 'Under the Lamp', sub: 'Boundaries and properties', min: 75, file: 'test_*.py', leave: 'four tests aimed where examples never look' },
  { id: 'lab04', md: 'lab04-what-the-picture-leaves-out.md', day: 1, title: 'What the Picture Leaves Out', sub: 'The check that was never written', min: 70, file: 'test_*.py', leave: 'tests written as the person the ticket says to refuse' },
  { id: 'lab05', md: 'lab05-the-paint-is-too-fresh.md', day: 2, title: 'The Paint Is Too Fresh', sub: 'Invented packages, lookalike names, silent options', min: 55, file: 'deps.py', leave: 'a dependency judge that tells a lookalike from the real thing' },
  { id: 'lab06', md: 'lab06-too-big-to-hang.md', day: 2, title: 'Too Big to Hang', sub: 'Find the behaviour change in seven commits', min: 60, file: 'golden.py', leave: 'a harness that names the commits where behaviour changed' },
  { id: 'lab07', md: 'lab07-the-second-opinion.md', day: 2, title: 'The Second Opinion', sub: 'When an AI reviewer is enough', min: 60, file: 'policy.py', leave: 'a review policy that fits the hours you have and holds on a quarter it never saw' },
  { id: 'lab08', md: 'lab08-sale-night.md', day: 2, title: 'Sale Night', sub: 'Capstone: eight pull requests, unguided', min: 90, file: 'everything', leave: 'a hammer report with your callsign on it' },
];
// Agenda: class minutes per day must total 360 (09:00 to 16:00 minus 30 lunch and 2 × 15 breaks).
export const AGENDA = {
  1: [['09:00', 'Doors open: welcome, laptop check, pre-class quiz', 30], ['09:30', 'Talk: the queue grew, the day did not', 20], ['09:50', 'lab01'], ['10:35', 'Break', -15], ['10:50', 'Talk: a description is a claim', 15], ['11:05', 'lab02'], ['12:05', 'Lunch', -30], ['12:35', 'Talk: where examples never look', 15], ['12:50', 'lab03'], ['14:05', 'Break', -15], ['14:20', 'Talk: reviewing what is not there', 15], ['14:35', 'lab04'], ['15:45', 'Debrief: one pull request you would reopen at work', 15]],
  2: [['09:00', 'Warm-up: five questions from Day 1', 15], ['09:15', 'Talk: the package that does not exist', 15], ['09:30', 'lab05'], ['10:25', 'Break', -15], ['10:40', 'Talk: size is a risk on its own', 15], ['10:55', 'lab06'], ['11:55', 'Lunch', -30], ['12:25', 'Talk: a second opinion is not a signature', 15], ['12:40', 'lab07'], ['13:40', 'Break', -15], ['13:55', 'Talk: how Sale Night is scored', 10], ['14:05', 'lab08'], ['15:35', 'Hammer review: what hung, what was caught', 15], ['15:50', 'Post-class quiz', 10]],
};
const EXTRA = [
  { id: 'setup', md: 'setup.md', title: 'Before class', kicker: 'Staff entrance' },
  { id: 'resources', md: 'resources.md', title: 'Resources', kicker: 'The reading room' },
  { id: 'handout', md: 'handout.md', title: 'Cheat sheet', kicker: 'Print me', kind: 'handout' },
  { id: 'certificate', md: 'certificate.md', title: 'Your certificate', kicker: 'Hammer down' },
  { id: 'assessment', md: 'assessment.md', title: 'Pre and post check', kicker: 'Ten questions' },
];

const labById = Object.fromEntries(LABS.map(l => [l.id, l]));
const num = id => parseInt(id.slice(3), 10);
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

// ── Shared chrome ─────────────────────────────────────────────────────────────
const LOGO = `<svg viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="8" fill="#12241E"/><rect x="5" y="5" width="22" height="22" rx="2" fill="none" stroke="#D8B25C" stroke-width="2.4"/><rect x="8.6" y="8.6" width="14.8" height="14.8" fill="#1C372E" stroke="#F5DC94" stroke-width=".8"/><circle cx="21.5" cy="21.5" r="5.2" fill="#D4566A" stroke="#8C2333" stroke-width="1"/><path d="M19.2 21.6l1.6 1.6 3-3.2" fill="none" stroke="#fff" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
const FAVICON = `data:image/svg+xml,${encodeURIComponent(LOGO.replace(' aria-hidden="true"', ' xmlns="http://www.w3.org/2000/svg"'))}`;

function topnav(current) {
  const day = d => `<a href="index.html#day${d.n}" class="daylink ${d.hue}"${current && labById[current]?.day === d.n ? ' aria-current="page"' : ''}><span class="dot"></span>Day ${d.n}<span class="lbl-long"> · ${d.name}</span></a>`;
  return `<a href="index.html"${current === 'index' ? ' aria-current="page"' : ''}>Start</a>
      ${DAYS.map(day).join('\n      ')}
      <a href="resources.html"${current === 'resources' ? ' aria-current="page"' : ''}>Resources</a>
      <a href="slides/index.html">Slides</a>
      <a href="handout.html"${current === 'handout' ? ' aria-current="page"' : ''}>Cheat sheet</a>`;
}

function routeStrip(current) {
  return `<nav class="route" aria-label="All labs"><div class="route-in">${DAYS.map(d => `
    <div class="route-day ${d.hue}"><span class="route-k">Day ${d.n} · ${d.name}</span><div class="route-dots">${LABS.filter(l => l.day === d.n).map(l =>
      `<a href="${l.id}.html" data-lab="${l.id}" title="Lab ${num(l.id)} · ${esc(l.title)}"${l.id === current ? ' aria-current="page"' : ''}><b>${num(l.id)}</b><span>${esc(l.title)}</span></a>`).join('')}</div></div>`).join('')}
  </div></nav>`;
}

const URL_BASE = 'https://varoonsahgal.github.io/spot-the-forgery/';
const ogText = l => (l || '').replace(/<[^>]+>/g, '') || 'Two days, eight labs, one tireless coding agent. Learn to review AI-written code with evidence.';

export function shell({ id, title, docTitle, hueClass, body, kicker, lede, meta, prev, next, mast = true, kind = '', labMinutes = 0, prefix = '', noindex = false }) {
  return `<!doctype html>
<html lang="en" class="${hueClass || ''}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
${noindex ? '<meta name="robots" content="noindex, nofollow">\n' : ''}<title>${esc(docTitle || title)} · ${SITE}</title>
<meta name="description" content="${SITE}: a two-day, hands-on course in reviewing AI-written code: check the claim, test the edges, find what is missing, and decide what a person must still read.">
${noindex ? '' : `<meta property="og:type" content="website"><meta property="og:title" content="${esc(docTitle || title)}${id === 'index' ? '' : ' · ' + SITE}"><meta property="og:description" content="${esc(ogText(lede))}"><meta property="og:image" content="${URL_BASE}images/card.png"><meta property="og:url" content="${URL_BASE}${id === 'index' ? '' : id + '.html'}"><meta name="twitter:card" content="summary_large_image">\n`}<script>try{var t=localStorage.getItem('larkspur:theme');t=t?JSON.parse(t):null;if(t==='dark'||(!t&&matchMedia('(prefers-color-scheme: dark)').matches))document.documentElement.setAttribute('data-theme','dark')}catch(e){}</script>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,500..800;1,9..144,500..700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap">
<link rel="stylesheet" href="${prefix}assets/site.css?v=${V}">
<link rel="icon" href="${FAVICON}">
</head>
<body data-page="${id}"${kind ? ` data-kind="${kind}"` : ''}${labMinutes ? ` data-lab-minutes="${labMinutes}"` : ''}>
<a class="skip" href="#main">Skip to content</a>
<div id="readbar" aria-hidden="true"></div>
<header class="topbar"><div class="topbar-in">
  <a class="brand" href="${prefix}index.html">${LOGO}<span class="brand-t">Spot the Forgery<small>Reviewing AI-written code</small></span></a>
  <nav class="nav" aria-label="Site">
      ${topnav(id)}
  </nav>
  <div class="tools">
    ${id === 'lab08' ? `<label class="callsign" title="Your callsign: initials plus two digits, for example RD07. It deals your pull requests for Sale Night.">
      <span>Callsign</span><input id="callsign" maxlength="6" placeholder="XX00" autocomplete="off" spellcheck="false" aria-label="Your callsign">
    </label>` : ''}
    <span class="score-ring" title="Labs completed" aria-label="Labs completed"><svg viewBox="0 0 36 36"><circle cx="18" cy="18" r="15.5" class="ring-bg"/><circle cx="18" cy="18" r="15.5" class="ring-fg" stroke-dasharray="0 100"/></svg><b>0</b></span>
    <button class="iconbtn" id="theme" type="button" aria-label="Switch light or dark theme"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M12 3a9 9 0 1 0 9 9 7 7 0 0 1-9-9z"/></svg></button>
    <button class="iconbtn menu-btn" type="button" aria-label="Menu" aria-expanded="false"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
  </div>
</div></header>
${mast ? `<section class="mast"><canvas class="mast-fx" aria-hidden="true"></canvas><div class="mast-in">
  <div>
    <p class="eyebrow">${kicker}</p>
    <h1>${title}</h1>
    ${lede ? `<p class="lede">${lede}</p>` : ''}
    <div class="mast-meta">${meta || ''}</div>
  </div>
  ${labMinutes ? `<button class="timer" type="button" data-min="${labMinutes}" title="Lab timer: click to start or pause, double-click to reset"><span class="timer-k">Lab timer</span><b>${labMinutes}:00</b><small>click to start</small></button>` : ''}
</div></section>` : ''}
${labMinutes ? routeStrip(id) : ''}
<main id="main" class="${kind === 'handout' ? 'handwrap' : kind === 'index' ? 'indexwrap' : 'labwrap'}">
${body}
${prev || next ? `<div class="pager">
  ${prev ? `<a href="${prev.href}"><small>Previous</small>← ${prev.label}</a>` : '<span></span>'}
  ${next ? `<a href="${next.href}" class="next"><small>Next</small>${next.label} →</a>` : '<span></span>'}
</div>` : ''}
</main>
<footer><span><b>Spot the Forgery</b> · Larkspur &amp; Vane, its people, its lots and its package index are fictional, created for training.</span><span>Quill's pull requests are written in advance, so every run gives the same result.</span></footer>
<div class="stepper" hidden><span class="stepper-n"></span><span class="stepper-t"></span></div>
<script src="${prefix}assets/site.js?v=${V}"></script>
</body>
</html>`;
}

// ── Markdown components ───────────────────────────────────────────────────────
const blocks = [];
function stash(html) { blocks.push(html); return `\n\n@@BLOCK${blocks.length - 1}@@\n\n`; }
const inline = s => marked.parseInline(s.trim());

function parseOptions(lines) {
  return lines.filter(l => /^[+-] /.test(l)).map(l => {
    const ok = l[0] === '+';
    const [text, why = ''] = l.slice(2).split(/\s::\s/);
    return { ok, text: inline(text), why: inline(why) };
  });
}
function choiceBlock(q, opts, cls, n) {
  return `<div class="${cls}"${n ? ` data-n="${n}"` : ''}><p class="q"${n ? ` data-n="${n}"` : ''}>${inline(q)}</p><ol class="opts">${opts.map(o =>
    `<li><button type="button" data-ok="${o.ok ? 1 : 0}">${o.text}</button><div class="fb" hidden>${o.why}</div></li>`).join('')}</ol></div>`;
}
function fenced(md) {
  return md.replace(/^```(quickcheck|quiz|ticket|quill)[^\n]*\n([\s\S]*?)^```\s*$/gm, (m, kind, body) => {
    if (kind === 'ticket') return stash(`<div class="bubble prompt"><span class="bk">The ticket says</span><div class="bt">${esc(body.trim()).replace(/\n/g, '<br>')}</div></div>`);
    if (kind === 'quill') return stash(`<div class="bubble reply"><span class="bk">Quill writes</span><div class="bt">${inline(body.trim().replace(/\n/g, '  \n'))}</div></div>`);
    const groups = body.trim().split(/\n\s*\n/).map(g => g.split('\n').map(l => l.trimEnd()).filter(Boolean));
    if (kind === 'quickcheck') {
      const g = groups[0];
      return stash(`<section class="qc-wrap"><span class="qc-k">Quick check</span>${choiceBlock(g[0], parseOptions(g.slice(1)), 'qc')}</section>`);
    }
    return stash(`<section class="quiz"><div class="quiz-h"><span class="qc-k">Quiz · ${groups.length} questions</span><span class="quiz-score" aria-live="polite"></span></div>${groups.map((g, i) => choiceBlock(g[0].replace(/^\d+[.)]\s*/, ''), parseOptions(g.slice(1)), 'qq', i + 1)).join('')}</section>`);
  });
}

const ALERTS = {
  NOTE: ['note', '📝', 'Note'], TIP: ['tip', '💡', 'Tip'], IMPORTANT: ['important', '❗', 'Important'], WARNING: ['warning', '⚠️', 'Heads up'], CAUTION: ['caution', '🛑', 'Careful'],
  CONCEPT: ['concept', '🔎', 'New idea'], PREDICT: ['predict', '🖼️', 'Predict first'], PROVED: ['proved', '✅', 'What you just proved'],
  BLOCKED: ['blocked', '🚧', 'Stuck?'], STORY: ['story', '🔨', ''], OVERVIEW: ['overview', '🧭', 'Overview'],
  TAKEAWAYS: ['takeaways', '🎯', 'Key takeaways'], ATWORK: ['atwork', '🛠️', 'At your work'], CHECKPOINT: ['checkpoint', '🏁', 'Checkpoint'], WHY: ['why', '', 'Why'],
};
function alerts(html) {
  return html.replace(/<blockquote>\s*<p>\[!([A-Z]+)\]([^\n<]*)(?:\n|<br>)?([\s\S]*?)<\/blockquote>/g, (m, k, title, inner) => {
    const a = ALERTS[k]; if (!a) return m;
    const [cls, ico, lbl] = a;
    title = title.trim();
    inner = '<p>' + inner;
    inner = inner.replace(/^<p>\s*<\/p>/, '');
    if (cls === 'story') return `<aside class="story"><span class="story-k">${ico} At the desk: ${title}</span>${inner}</aside>`;
    if (cls === 'overview') inner = inner.replace(/<p>(?:<strong>)?New ideas(?::<\/strong>|<\/strong>:|:)\s*([^<]+)<\/p>/, (mm, list) => `<p class="ov-learn"><b>New ideas, each taught in the step that uses it:</b>${list.split(/\s*[,·]\s*/).filter(Boolean).map(x => `<span>${x.trim()}</span>`).join('')}</p>`);
    const label = cls === 'concept' && title ? `${lbl} · ${title}` : (title || lbl);
    return `<div class="callout ${cls}">${ico ? `<div class="ico">${ico}</div>` : ''}<div><span class="box-lbl">${label}</span>${inner}</div></div>`;
  });
}
function reveals(html) {
  return html.replace(/<details>\s*<summary>([\s\S]*?)<\/summary>([\s\S]*?)<\/details>/g, (m, sum, body) => {
    const t = sum.replace(/<[^>]+>/g, '');
    const cls = /hint/i.test(t) ? 'hint' : /solution|answer/i.test(t) ? 'solution' : 'plain';
    return `<details class="reveal ${cls}"><summary>${sum}</summary><div class="body">${body}</div></details>`;
  });
}
function steps(html) {
  // ### 1.2 · Title {5 min} | {stretch} | {demo 10 min}
  return html.replace(/<h3>([\s\S]*?)\s*\{(stretch|demo\s+\d+\s*min|\d+\s*min)\}\s*<\/h3>/g, (m, t, chip) => {
    const n = (chip.match(/\d+/) || [0])[0];
    const id = 'step-' + (t.match(/^(\d+(?:\.\d+)?)/) || ['', ''])[1].replace('.', '-');
    const c = /stretch/.test(chip) ? '<span class="mins stretch">Stretch</span>'
      : /demo/.test(chip) ? `<span class="mins demo" data-step-minutes="${n}">Demo · ${n} min</span>`
      : `<span class="mins" data-step-minutes="${n}">${n} min</span>`;
    return `<h3 class="step"${id !== 'step-' ? ` id="${id}"` : ''}>${t}${c}</h3>`;
  }).replace(/<h3>(Challenge [AB][^<]*)<\/h3>/g, '<h3 class="challenge-h">$1</h3>');
}
function paras(html) {
  return html
    .replace(/<p><strong>You should see(:?)<\/strong>/g, '<p class="see"><strong>You should see$1</strong>')
    .replace(/<p><strong>Expected(:?)<\/strong>/g, '<p class="expected"><strong>Expected$1</strong>')
    .replace(/<p><strong>Why(:?)<\/strong>/g, '<p class="why"><strong>Why$1</strong>');
}
function images(html) {
  return html
    .replace(/<p>\s*<img src="(images\/diagrams\/[^"]+)" alt="([^"]*)"(?: title="([^"]*)")?\s*\/?>\s*<\/p>/g, (m, src, alt, cap) =>
      `<figure class="diagram"><img src="${src}" alt="${alt}" loading="lazy">${cap ? `<figcaption>${cap}</figcaption>` : ''}</figure>`)
    .replace(/<p>\s*<img src="(images\/shots\/[^"]+)" alt="([^"]*)"(?: title="([^"]*)")?\s*\/?>\s*<\/p>/g, (m, src, alt, cap) =>
      `<figure class="shot"><div class="bezel"><span></span><span></span><span></span><em>127.0.0.1:8470 · The Viewing Room</em></div><img src="${src}" alt="${alt}" loading="lazy">${cap ? `<figcaption>${cap}</figcaption>` : ''}</figure>`);
}
const slug = s => s.toLowerCase().replace(/<[^>]+>/g, '').replace(/&[a-z]+;/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
function toc(html) {
  const items = [];
  html = html.replace(/<h2>([\s\S]*?)<\/h2>/g, (m, t) => { const id = slug(t); items.push({ id, t: t.replace(/<[^>]+>/g, '') }); return `<h2 id="${id}">${t}</h2>`; });
  return { html, list: items.length > 2 ? `<details class="toc" open><summary>On this page</summary><ol>${items.map(i => `<li><a href="#${i.id}">${i.t}</a></li>`).join('')}</ol></details>` : '' };
}
function render(md) {
  blocks.length = 0;
  let html = marked.parse(fenced(md), { gfm: true, breaks: false });
  html = html.replace(/<p>@@BLOCK(\d+)@@<\/p>/g, (m, i) => blocks[+i]);
  html = alerts(html); html = reveals(html); html = steps(html); html = paras(html); html = images(html);
  return html;
}

// Pull "# title", "> *tagline*" and the at-a-glance table out of a page.
function header(md) {
  const titleM = md.match(/^# (.+)$/m);
  const title = titleM ? titleM[1].replace(/^Lab \d+ · /, '') : '';
  md = md.replace(/^# .+$\n/m, '');
  const tagM = md.match(/^> \*(.+)\*\s*$/m);
  const lede = tagM ? marked.parseInline(tagM[1]) : '';
  if (tagM) md = md.replace(tagM[0] + '\n', '');
  let rows = [];
  const tbl = md.match(/^\| \| \|\n\|---\|---\|\n((?:\|.*\|\n)+)/m);
  if (tbl) { rows = tbl[1].trim().split('\n').map(r => r.split('|').slice(1, -1).map(c => c.trim().replace(/\*\*/g, ''))); md = md.replace(tbl[0], ''); }
  return { md, title, lede, rows };
}
function chips(rows) {
  return rows.map(([k, v]) => {
    const dry = /dry run/i.test(k);
    return `<span class="chip${dry ? ' dry' : ''}${/leave/i.test(k) ? ' leave' : ''}"><b>${k}</b> <span class="cv">${marked.parseInline(v)}</span></span>`;
  }).join('');
}

// ── Build lab pages ───────────────────────────────────────────────────────────
function buildLab(lab, i) {
  const src = path.join(ROOT, 'labs', lab.md);
  if (!fs.existsSync(src)) { console.log('skip (missing)', lab.md); return null; }
  const h = header(fs.readFileSync(src, 'utf8'));
  let html = render(h.md);
  const t = toc(html);
  const d = DAYS[lab.day - 1];
  const prev = i > 0 ? LABS[i - 1] : null, next = i < LABS.length - 1 ? LABS[i + 1] : null;
  const out = shell({
    id: lab.id, title: h.title || lab.title, docTitle: `Lab ${num(lab.id)} · ${lab.title}`, hueClass: d.hue, body: t.list + t.html,
    kicker: `Day ${d.n} · ${d.name} &nbsp;·&nbsp; Lab ${num(lab.id)} of ${LABS.length}`, lede: h.lede, meta: chips(h.rows), labMinutes: lab.min,
    prev: prev ? { href: prev.id + '.html', label: `Lab ${num(prev.id)} · ${prev.title}` } : { href: 'index.html', label: 'Course home' },
    next: next ? { href: next.id + '.html', label: `Lab ${num(next.id)} · ${next.title}` } : { href: 'resources.html', label: 'Resources' },
  });
  fs.writeFileSync(path.join(DOCS, lab.id + '.html'), out);
  return out;
}
function buildExtra(p) {
  const src = path.join(ROOT, 'pages', p.md);
  if (!fs.existsSync(src)) { console.log('skip (missing)', p.md); return null; }
  const h = header(fs.readFileSync(src, 'utf8'));
  let html = render(h.md);
  const t = p.kind === 'handout' ? { html, list: '' } : toc(html);
  const out = shell({ id: p.id, title: h.title || p.title, hueClass: 'd0', body: t.list + t.html, kicker: p.kicker, lede: h.lede, meta: chips(h.rows), kind: p.kind || 'page', mast: p.kind !== 'handout' });
  fs.writeFileSync(path.join(DOCS, p.id + '.html'), out);
  return out;
}

// ── Index: inject agenda + lab cards into pages/index.html ────────────────────
function agendaTable(n) {
  let total = 0;
  const rows = AGENDA[n].map(([t, what, m]) => {
    if (labById[what]) { const l = labById[what]; total += l.min; return `<tr class="ag-lab"><td>${t}</td><td><a href="${l.id}.html"><b>Lab ${num(l.id)} · ${l.title}</b></a> <span>${l.sub}</span></td><td>${l.min}</td></tr>`; }
    if (m < 0) return `<tr class="ag-break"><td>${t}</td><td>${what}</td><td>${-m}</td></tr>`;
    total += m; return `<tr><td>${t}</td><td>${what}</td><td>${m}</td></tr>`;
  }).join('');
  if (total !== 360) throw new Error(`Day ${n} class minutes = ${total}, expected 360`);
  return `<table class="agenda"><thead><tr><th>Time</th><th>Block</th><th>Min</th></tr></thead><tbody>${rows}</tbody><tfoot><tr><td></td><td>Class time, plus a 30-minute lunch and two 15-minute breaks</td><td>${total}</td></tr></tfoot></table>`;
}
function labCards(n) {
  return `<div class="labs">${LABS.filter(l => l.day === n).map(l => `<a class="lab ${DAYS[n - 1].hue}" href="${l.id}.html" data-lab="${l.id}">
    <span class="num">LAB ${String(num(l.id)).padStart(2, '0')}</span><span class="note" aria-hidden="true">✓</span>
    <h3>${l.title}</h3><p class="sub">${l.sub}</p><p class="leave"><b>You'll leave with</b> ${l.leave}</p>
    <div class="meta"><span>⏱ ${l.min} min</span><span>${l.file}</span></div><span class="go">Open →</span></a>`).join('')}</div>`;
}
function buildIndex() {
  const src = path.join(ROOT, 'pages', 'index.html');
  let body = fs.readFileSync(src, 'utf8');
  const hero = path.join(ROOT, 'pages', 'hero.svg');
  if (fs.existsSync(hero)) body = body.replace('<!-- HERO -->', fs.readFileSync(hero, 'utf8'));
  for (const d of DAYS) {
    body = body.replace(`<!-- AGENDA:${d.n} -->`, agendaTable(d.n)).replace(`<!-- LABS:${d.n} -->`, labCards(d.n));
  }
  const out = shell({ id: 'index', title: SITE, body, mast: false, hueClass: 'd0', kind: 'index' });
  fs.writeFileSync(path.join(DOCS, 'index.html'), out);
}

// ── Instructor pages: instructor-src/*.md -> docs/instructor-<slug>-<name>.html (git-ignored, noindex, unlinked)
function buildInstructor() {
  const dir = path.join(ROOT, 'instructor-src');
  const slugFile = path.join(dir, 'SLUG');
  if (!fs.existsSync(slugFile)) return;
  const slugv = fs.readFileSync(slugFile, 'utf8').trim();
  for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.md') && !f.startsWith('_'))) {
    const raw = fs.readFileSync(path.join(dir, f), 'utf8').replace(/<!-- SOLUTION:(\S+) -->/g, (m, p) => '```python\n' + fs.readFileSync(path.join(ROOT, 'solutions', p), 'utf8').trim() + '\n```');
    const h = header(raw);
    let html = render(h.md); const t = toc(html);
    const name = f.replace(/\.md$/, '');
    const out = shell({ id: 'instructor', title: h.title || name, hueClass: 'd0', body: t.list + t.html, kicker: 'Instructor only · unlisted', lede: h.lede, meta: chips(h.rows), kind: 'page', noindex: true });
    fs.writeFileSync(path.join(DOCS, `instructor-${slugv}-${name}.html`), out);
    console.log('built instructor page', name);
  }
}

// ── Main ─────────────────────────────────────────────────────────────────────
if (process.argv[1] === fileURLToPath(import.meta.url)) {
  LABS.forEach((l, i) => { const o = buildLab(l, i); if (o) console.log('built', l.id + '.html', `(${Math.round(o.length / 1024)} KB)`); });
  EXTRA.forEach(p => { const o = buildExtra(p); if (o) console.log('built', p.id + '.html'); });
  buildIndex(); console.log('built index.html');
  buildInstructor();
  // Downloads: the lab kit (only files listed in lab-kit/PUBLISH.txt)
  const list = path.join(ROOT, 'lab-kit', 'PUBLISH.txt');
  if (fs.existsSync(list)) {
    const dl = path.join(DOCS, 'downloads'); fs.mkdirSync(dl, { recursive: true });
    for (const rel of fs.readFileSync(list, 'utf8').split('\n').map(s => s.trim()).filter(s => s && !s.startsWith('#'))) {
      const s = path.join(ROOT, 'lab-kit', rel);
      if (fs.existsSync(s)) fs.copyFileSync(s, path.join(dl, path.basename(rel))); else console.log('missing download', rel);
    }
  }
}
