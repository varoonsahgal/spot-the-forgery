// Spot the Forgery · slide engine.
// Keys: → / Space / PageDown next · ← / PageUp back · Home / End · N speaker notes · O overview · F fullscreen.
// #N in the URL opens slide N. ?check runs the overflow check on every slide and prints a report.
(() => {
  const SITE = 'Spot the Forgery';
  const stage = document.getElementById('stage');
  const slides = [...stage.querySelectorAll('.slide')];
  const count = document.getElementById('count');
  const bar = document.getElementById('bar');
  const hint = document.getElementById('hint');
  const panel = document.getElementById('notes-panel');
  const params = new URLSearchParams(location.search);
  let cur = 0;

  function fit() {
    if (document.body.classList.contains('overview')) {
      const cols = innerWidth > 1400 ? 5 : innerWidth > 900 ? 4 : innerWidth > 560 ? 2 : 1;
      const w = (Math.min(innerWidth, 2000) - 48 - (cols - 1) * 22) / cols;
      document.documentElement.style.setProperty('--os', (w / 1920).toFixed(4));
      return;
    }
    const s = Math.min(innerWidth / 1920, innerHeight / 1080);
    stage.style.transform = `translate(${-960 * s}px, ${-540 * s}px) scale(${s})`;
  }

  function showNotes() {
    const n = slides[cur].querySelector('.notes');
    panel.innerHTML = `<p class="nh">Slide ${cur + 1} of ${slides.length} · ${slides[cur].dataset.title || ''}</p>` +
      (n ? n.innerHTML : '<p>No notes for this slide.</p>');
  }

  function go(i, push = true) {
    i = Math.max(0, Math.min(slides.length - 1, i));
    slides[cur].classList.remove('active');
    slides[cur].querySelectorAll('.flip.on').forEach(f => f.classList.remove('on'));
    cur = i;
    void slides[cur].offsetWidth; // restart the reveal animations
    slides[cur].classList.add('active');
    slides.forEach((s, k) => s.classList.toggle('current', k === cur));
    count.textContent = `${cur + 1} / ${slides.length}`;
    bar.style.width = `${((cur + 1) / slides.length) * 100}%`;
    document.title = `${slides[cur].dataset.title} · ${SITE}`;
    showNotes();
    if (push) history.replaceState(null, '', `${location.search}#${cur + 1}`);
  }

  const next = () => go(cur + 1), prev = () => go(cur - 1);
  const toggleNotes = () => document.body.classList.toggle('show-notes');

  function toggleOverview(force) {
    const on = document.body.classList.toggle('overview', force);
    fit();
    if (on) slides[cur].scrollIntoView({ block: 'center' });
  }

  function fullscreen() {
    if (!document.fullscreenElement) document.documentElement.requestFullscreen?.();
    else document.exitFullscreen?.();
  }

  addEventListener('keydown', e => {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    const k = e.key;
    if (document.body.classList.contains('overview')) {
      if (k === 'Escape' || k === 'o' || k === 'O') toggleOverview(false);
      return;
    }
    if (['ArrowRight', 'PageDown', ' ', 'Enter'].includes(k)) {
      if (k === 'Enter' && e.target.closest('button, a')) return;
      e.preventDefault(); next();
    } else if (['ArrowLeft', 'PageUp', 'Backspace'].includes(k)) { e.preventDefault(); prev(); }
    else if (k === 'Home') go(0);
    else if (k === 'End') go(slides.length - 1);
    else if (k === 'n' || k === 'N') toggleNotes();
    else if (k === 'o' || k === 'O') toggleOverview(true);
    else if (k === 'f' || k === 'F') fullscreen();
    hint.classList.add('gone');
  });

  document.getElementById('next').onclick = next;
  document.getElementById('prev').onclick = prev;
  document.getElementById('fs').onclick = fullscreen;
  document.getElementById('ovw').onclick = () => toggleOverview();
  document.getElementById('nts').onclick = toggleNotes;

  slides.forEach((s, i) => s.addEventListener('click', e => {
    if (document.body.classList.contains('overview')) { e.preventDefault(); toggleOverview(false); go(i); }
  }));

  // Click-to-reveal: true/false answers and trap cards.
  document.querySelectorAll('.flip').forEach(f => f.addEventListener('click', e => {
    if (document.body.classList.contains('overview')) return;
    e.stopPropagation(); f.classList.toggle('on');
  }));

  // Touch swipe
  let tx = null, ty = null;
  addEventListener('touchstart', e => { tx = e.touches[0].clientX; ty = e.touches[0].clientY; }, { passive: true });
  addEventListener('touchend', e => {
    if (tx === null || document.body.classList.contains('overview')) return;
    const dx = e.changedTouches[0].clientX - tx, dy = e.changedTouches[0].clientY - ty;
    if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy)) { dx < 0 ? next() : prev(); hint.classList.add('gone'); }
    tx = null;
  });

  addEventListener('resize', fit);
  addEventListener('hashchange', () => { const n = parseInt(location.hash.slice(1)); if (n) go(n - 1, false); });
  setTimeout(() => hint.classList.add('gone'), 5000);

  // ── ?check: every slide, at the current window size ──────────────────────────
  // Flags: text or visuals outside a 48px safe area (or off the slide), clipped boxes,
  // images that failed to load, empty slides, slides without speaker notes, and wordy slides.
  function check() {
    document.body.classList.add('checking');
    document.body.classList.remove('overview', 'show-notes');
    fit();
    const scale = stage.getBoundingClientRect().width / 1920;
    const safe = 48 * scale, tol = 1;
    const label = el => {
      const c = typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/).join('.') : '';
      return `${el.tagName.toLowerCase()}${c} "${(el.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 48)}"`;
    };
    const ownText = el => [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    const flips = [...document.querySelectorAll('.flip')];
    flips.forEach(f => f.classList.add('on')); // check the revealed state, the larger one
    const report = []; let bad = 0, visuals = 0, wordy = 0;
    slides.forEach((s, i) => {
      slides.forEach(x => x.classList.remove('active'));
      s.classList.add('active');
      void s.offsetWidth;
      const sr = s.getBoundingClientRect();
      const issues = [], warns = [];
      s.querySelectorAll('*').forEach(el => {
        if (el.closest('.notes')) return;
        const tag = el.tagName.toLowerCase();
        if (el.closest('svg') && tag !== 'svg') return;
        const cs = getComputedStyle(el);
        if (cs.display === 'none' || cs.visibility === 'hidden') return;
        const r = el.getBoundingClientRect();
        if (r.width < 1 && r.height < 1) return;
        if (r.left < sr.left - tol || r.top < sr.top - tol || r.right > sr.right + tol || r.bottom > sr.bottom + tol) issues.push('off the slide: ' + label(el));
        else if ((ownText(el) || tag === 'img' || tag === 'svg') &&
          (r.left < sr.left + safe || r.top < sr.top + safe || r.right > sr.right - safe || r.bottom > sr.bottom - safe)) issues.push('outside the safe area: ' + label(el));
        if (/(hidden|clip|auto|scroll)/.test(cs.overflowX + cs.overflowY) && tag !== 'svg' &&
          (el.scrollHeight > el.clientHeight + 2 || el.scrollWidth > el.clientWidth + 2)) issues.push('clipped: ' + label(el));
        if (tag === 'img' && !(el.complete && el.naturalWidth)) issues.push('image did not load: ' + el.getAttribute('src'));
      });
      if (!s.querySelector('.notes') || !s.querySelector('.notes').textContent.trim()) issues.push('no speaker notes');
      const text = (s.innerText || '').trim();
      const hasVis = !!s.querySelector('.vis');
      if (hasVis) visuals++;
      if (text.replace(/\s/g, '').length < 20 && !hasVis) issues.push('looks empty');
      // body words: everything visible except headings, kicker, footer lists and the agenda
      const clone = s.cloneNode(true);
      clone.querySelectorAll('.notes, h1, h2, .kicker, .pretitle, .daylist, .bar, .sh, .labno, svg, .chips, .go, .links, .tgrid p, .tgrid i').forEach(n => n.remove());
      const words = (clone.textContent || '').trim().split(/\s+/).filter(w => /[A-Za-z0-9]/.test(w)).length;
      if (words > 36) { warns.push(`wordy: ${words} body words`); wordy++; }
      if (issues.length) bad++;
      if (issues.length || warns.length) report.push(`#${i + 1} ${s.dataset.title}\n  - ` + [...new Set([...issues, ...warns])].slice(0, 8).join('\n  - '));
    });
    flips.forEach(f => f.classList.remove('on'));
    slides.forEach(x => x.classList.remove('active'));
    const head = `CHECK ${bad ? 'FAIL' : 'PASS'} · ${slides.length} slides · ${bad} with layout problems · ${wordy} wordy · ${visuals} with a visual (${Math.round(visuals / slides.length * 100)}%) · window ${innerWidth}×${innerHeight}`;
    const box = document.createElement('pre');
    box.id = 'check-report'; box.className = bad ? 'fail' : 'pass';
    box.textContent = head + (report.length ? '\n\n' + report.join('\n') : '');
    document.body.appendChild(box);
    document.body.classList.remove('checking');
    console.log(box.textContent);
    cur = 0; go(0, false);
    document.title = head;
  }

  fit();
  const start = parseInt(location.hash.slice(1));
  go(start ? start - 1 : 0, false);
  if (params.has('overview')) toggleOverview(true);
  if (params.has('notes')) toggleNotes();
  if (params.has('check')) (document.fonts ? document.fonts.ready : Promise.resolve()).then(() => setTimeout(check, 400));
})();

/* pointer-over state for mouse users: adds .is-over to the element under the pointer and its ancestors (used by the stylesheet) */
(() => { let on = []; const clear = () => { on.forEach(n => n.classList.remove('is-over')); on = []; };
  addEventListener('pointerover', e => { if (e.pointerType !== 'mouse') return; const now = e.composedPath().filter(n => n.nodeType === 1);
    on.forEach(n => { if (!now.includes(n)) n.classList.remove('is-over'); }); now.forEach(n => n.classList.add('is-over')); on = now; }, { passive: true });
  document.documentElement.addEventListener('pointerleave', clear); addEventListener('blur', clear); })();
