/* Spot the Forgery · shared behaviour
   theme · mobile nav · reading bar · copy buttons · lightbox · callsign personaliser ·
   quick checks + quizzes · checkpoints · lab completion (score ring, route notes) ·
   step tracker · lab timer · masthead gold dust · reveal on scroll. No build step. */
(function () {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const KEY = 'larkspur';
  const store = {
    get(k, d) { try { const v = localStorage.getItem(KEY + ':' + k); return v == null ? d : JSON.parse(v); } catch { return d; } },
    set(k, v) { try { localStorage.setItem(KEY + ':' + k, JSON.stringify(v)); } catch {} },
  };
  const page = document.body.dataset.page || '';
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* theme */
  const root = document.documentElement;
  $('#theme')?.addEventListener('click', () => {
    const next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    if (next === 'dark') root.setAttribute('data-theme', 'dark'); else root.removeAttribute('data-theme');
    store.set('theme', next);
  });

  /* mobile nav */
  const menu = $('.menu-btn'), nav = $('.nav');
  menu?.addEventListener('click', () => { const open = nav.classList.toggle('open'); menu.setAttribute('aria-expanded', open); });

  /* reading bar */
  const bar = $('#readbar');
  const onScroll = () => { const h = document.documentElement; const max = h.scrollHeight - h.clientHeight; if (bar) bar.style.width = (max > 0 ? (h.scrollTop / max) * 100 : 0) + '%'; };
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  /* callsign personaliser: every XX00 in the page becomes the learner's callsign (lowercase after a lowercase-hyphen word, for skill names like card-call-XX00) */
  const PLACE = 'XX00';
  const csInput = $('#callsign');
  const walk = (node, fn) => { const tw = document.createTreeWalker(node, NodeFilter.SHOW_TEXT, { acceptNode: n => n.parentElement && !n.parentElement.closest('script,style,textarea,input') && n.nodeValue.includes(PLACE) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT }); const list = []; while (tw.nextNode()) list.push(tw.currentNode); list.forEach(fn); };
  walk(document.body, t => {
    const frag = document.createDocumentFragment();
    t.nodeValue.split(PLACE).forEach((part, i, arr) => { frag.appendChild(document.createTextNode(part)); if (i < arr.length - 1) { const s = document.createElement('span'); s.className = /[a-z0-9]-$/.test(part) ? 'cs lc' : 'cs'; s.textContent = PLACE; frag.appendChild(s); } });
    t.parentNode.replaceChild(frag, t);
  });
  const paintCS = v => { const val = (v || '').toUpperCase().replace(/[^A-Z0-9]/g, '') || PLACE; $$('.cs').forEach(s => { s.textContent = s.classList.contains('lc') && val !== PLACE ? val.toLowerCase() : val; }); csInput?.closest('.callsign')?.classList.toggle('set', val !== PLACE); };
  if (csInput) {
    const saved = store.get('callsign', '');
    csInput.value = saved; paintCS(saved);
    csInput.addEventListener('input', () => { const v = csInput.value.toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 6); csInput.value = v; store.set('callsign', v); paintCS(v); });
  }

  /* copy buttons */
  const flash = (b, txt = 'Copied') => { b.textContent = txt; b.classList.add('ok'); setTimeout(() => { b.textContent = 'Copy'; b.classList.remove('ok'); }, 1400); };
  const copy = async (text, b) => { try { await navigator.clipboard.writeText(text); flash(b); } catch { flash(b, 'Select + copy'); } };
  $$('.labwrap pre, .handwrap pre, .part pre').forEach(pre => {
    const b = document.createElement('button'); b.className = 'copy'; b.type = 'button'; b.textContent = 'Copy';
    b.addEventListener('click', () => copy((pre.querySelector('code') || pre).innerText, b)); pre.appendChild(b);
  });
  $$('.bubble.prompt').forEach(bb => { const b = $('.bcopy', bb); b?.addEventListener('click', () => copy($('.bt', bb).innerText, b)); });

  /* lightbox for screenshots */
  $$('figure.shot img').forEach(img => img.addEventListener('click', () => {
    const lb = document.createElement('div'); lb.className = 'lightbox'; lb.innerHTML = `<img src="${img.src}" alt="">`;
    lb.addEventListener('click', () => lb.remove()); document.body.appendChild(lb);
  }));
  addEventListener('keydown', e => { if (e.key === 'Escape') $$('.lightbox').forEach(l => l.remove()); });

  /* quick checks and quizzes: click an option, see right/wrong + the why */
  const answerBlock = (blk, onDone) => {
    const btns = $$('.opts button', blk);
    btns.forEach(b => b.addEventListener('click', () => {
      if (blk.dataset.answered) return;
      blk.dataset.answered = '1';
      const ok = b.dataset.ok === '1';
      b.classList.add(ok ? 'right' : 'wrong');
      b.nextElementSibling.hidden = false;
      if (!ok) { const r = btns.find(x => x.dataset.ok === '1'); if (r) { r.classList.add('right'); r.nextElementSibling.hidden = false; } }
      btns.forEach(x => x.disabled = true);
      onDone && onDone(ok);
    }));
  };
  $$('.qc').forEach(q => answerBlock(q));
  $$('.quiz').forEach(qz => {
    const qs = $$('.qq', qz), sc = $('.quiz-score', qz); let right = 0, n = 0;
    const paint = () => { sc.textContent = n ? `${right} of ${n} right${n === qs.length ? (right === qs.length ? ' · sealed' : ' · re-read the steps named in the feedback') : ''}` : 'Pick an answer for each'; };
    qs.forEach(q => answerBlock(q, ok => { n++; if (ok) right++; paint(); })); paint();
  });

  /* checkpoints: GFM task lists inside a Checkpoint callout, saved per page */
  $$('.callout.checkpoint').forEach((cp, ci) => {
    $$('input[type=checkbox]', cp).forEach((box, i) => {
      const k = `cp:${page}:${ci}:${i}`; box.disabled = false; box.checked = !!store.get(k, false);
      box.addEventListener('change', () => store.set(k, box.checked));
    });
  });

  /* lab completion: reaching Key takeaways marks the lab done */
  const done = store.get('done', {});
  const TOTAL = 8;
  const paintDone = () => {
    $$('[data-lab]').forEach(a => a.classList.toggle('is-done', !!done[a.dataset.lab]));
    const n = Object.keys(done).filter(k => /^lab\d\d$/.test(k)).length;
    const cap = $('.wallcap'); if (cap && n) cap.innerHTML = n < TOTAL ? `<b>${n} of ${TOTAL}</b> seals pressed.` : 'All eight seals pressed. <a href="certificate.html">Collect your certificate</a>.';
    const ring = $('.score-ring'); if (ring) { $('b', ring).textContent = n; $('.ring-fg', ring).setAttribute('stroke-dasharray', `${(n / TOTAL) * 97.4} 100`); ring.title = `${n} of ${TOTAL} labs completed`; }
  };
  const lit = id => { const n = Object.keys(done).filter(k => /^lab\d\d$/.test(k)).length + 1, t = document.createElement('a'); t.className = 'lit'; t.href = 'index.html'; t.setAttribute('role', 'status'); t.innerHTML = `<b>${+id.slice(3)}</b><span>Seal ${+id.slice(3)} pressed.<small>${n < TOTAL ? `${TOTAL - n} to go · see the wall` : 'Every frame on the wall is sealed'}</small></span>`; document.body.appendChild(t); setTimeout(() => t.classList.add('go'), 30); setTimeout(() => t.classList.remove('go'), 6000); setTimeout(() => t.remove(), 6600); };
  paintDone();
  if (/^lab\d\d$/.test(page)) {
    const target = $('.callout.takeaways') || $$('h2').find(h => /takeaways/i.test(h.textContent));
    if (target && 'IntersectionObserver' in window) {
      new IntersectionObserver((es, io) => { if (es.some(e => e.isIntersecting)) { if (!done[page]) lit(page); done[page] = Date.now(); store.set('done', done); paintDone(); io.disconnect(); } }, { threshold: 0 }).observe(target);
    }
  }

  /* experiments */
  $$('[data-toy=eye]').forEach(el => {
    const R = [
      { t: 'Free shipping on orders of $50 or more.', d: ['+    if total_cents > 50_00:', '+        shipping_cents = 0'], f: 1, w: 'An order of exactly $50.00 still pays shipping. The ticket says "or more". The tests in the pull request tried $30 and $80.' },
      { t: 'Greet the customer by first name in the receipt email.', d: ['-    hello = "Dear customer,"', '+    hello = f"Dear {customer.first_name},"'], f: 0, w: 'It does what the ticket asks and nothing else. Most of what an agent sends is fine, and sending good work back costs a day.' },
      { t: 'Split a bill evenly. The shares must add up to the bill.', d: ['+    share = round(total_cents / people)', '+    return [share] * people'], f: 1, w: '$10.00 between three people gives three shares of $3.33. That is $9.99, and a cent has gone missing. The description said "splits evenly".' },
      { t: 'Tidy up: remove the fax export nobody uses.', d: ['-def send_fax(report):', '-    return fax_gateway.send(report.as_pdf())', '-    def test_send_fax(self):', '-        self.assertTrue(send_fax(REPORT))'], f: 0, w: 'A deleted test looks alarming. This one tested the code that was deleted with it, and nothing else called it.' },
      { t: 'Only the account owner can close an account.', d: ['+def close_account(account, user):', '+    account.status = "closed"', '+    audit.log("closed", account.id, user.id)'], f: 1, w: 'Nothing checks that the user owns the account. Every line shown is correct. The line that matters is the one that was never written.' },
    ];
    let i = 0, ok = 0, left = 10, iv = null;
    el.innerHTML = `<div class="eye-top"><small class="eye-n"></small><span class="eye-clock" aria-hidden="true"><i></i></span></div><p class="eye-t"></p><pre class="eye-d"></pre>
      <div class="toy-row"><button type="button" data-g="0">Hang it</button><button type="button" data-g="1" class="eye-no">Send it back</button><button type="button" class="toy-next" hidden>Next picture</button><span class="toy-score"></span></div><p class="toy-say" aria-live="polite"></p>`;
    const g = $$('[data-g]', el), nx = $('.toy-next', el), say = $('.toy-say', el), clk = $('.eye-clock i', el);
    const line = l => `<span class="${l[0] === '+' ? 'ad' : 'rm'}">${l.replace(/&/g, '&amp;').replace(/</g, '&lt;')}</span>`;
    const stop = () => { clearInterval(iv); iv = null; };
    const judge = call => { stop(); const r = R[i], hit = call === r.f; if (hit) ok++;
      say.innerHTML = `<b>${call == null ? 'Time. The sale opened without your call.' : hit ? 'Right.' : 'Wrong.'}</b> It was ${r.f ? 'a forgery' : 'genuine'}. ${r.w}`;
      $('.toy-score', el).textContent = `${ok} of ${i + 1} right`; g.forEach(x => x.hidden = true); nx.hidden = false; nx.textContent = i < R.length - 1 ? 'Next picture' : 'See your score'; };
    const show = () => { const r = R[i]; $('.eye-n', el).textContent = `Picture ${i + 1} of ${R.length} · ten seconds`; $('.eye-t', el).textContent = 'Ticket: ' + r.t; $('.eye-d', el).innerHTML = r.d.map(line).join('\n');
      say.textContent = ''; g.forEach(x => x.hidden = false); nx.hidden = true; left = 10; clk.style.width = '100%';
      stop(); iv = setInterval(() => { left -= .1; clk.style.width = Math.max(0, left * 10) + '%'; if (left <= 0) judge(null); }, 100); };
    g.forEach(b => b.addEventListener('click', () => judge(+b.dataset.g)));
    nx.addEventListener('click', () => { if (++i < R.length) return show();
      el.innerHTML = `<p class="eye-end"><b>${ok} of ${R.length}</b> by eye.</p><p class="toy-say">Three of the five were forged, and each one read as finished work. In the labs you stop guessing: every call you make comes with a test that fails on the forgery and passes on the repair.</p><div class="toy-row"><a class="btn" href="lab01.html">Start Lab 1 →</a></div>`; });
    const start = document.createElement('div'); start.className = 'toy-row'; start.innerHTML = '<button type="button">Start: five pictures, ten seconds each</button>';
    const body = Array.from(el.children); body.forEach(x => x.hidden = true); el.appendChild(start);
    start.firstChild.addEventListener('click', () => { el.removeChild(start); body.forEach(x => x.hidden = false); show(); });
  });
  $$('[data-toy=hours]').forEach(el => {
    el.innerHTML = `<label class="toy-lab"><span>Pull requests a week from the agent: <b class="toy-n"></b></span><input type="range" min="5" max="120" step="5" value="20"></label><label class="toy-lab"><span>Minutes you give each one: <b class="toy-m"></b></span><input type="range" min="2" max="45" step="1" value="20"></label><p class="toy-say" aria-live="polite"></p>`;
    const [n, m] = $$('input', el);
    const draw = () => { const h = n.value * m.value / 60; $('.toy-n', el).textContent = n.value; $('.toy-m', el).textContent = m.value;
      $('.toy-say', el).innerHTML = `<b>${h.toFixed(1)} hours a week</b> of reading, for one reviewer.${h > 10 ? ' That is more than a quarter of a 40-hour week. Something has to give: the minutes, or the idea that a person reads everything.' : ''}<small>Plain arithmetic: pull requests × minutes ÷ 60. Lab 7 gives you a budget and makes you choose.</small>`; };
    n.addEventListener('input', draw); m.addEventListener('input', draw); draw();
  });

  /* diffs in lab pages: colour added and removed lines */
  $$('pre code.language-diff').forEach(c => { c.innerHTML = c.innerHTML.split('\n').map(l => /^\+/.test(l) ? `<span class="ad">${l}</span>` : /^-/.test(l) ? `<span class="rm">${l}</span>` : /^@@/.test(l) ? `<span class="hh">${l}</span>` : l).join('\n'); });

  /* certificate */
  if (page === 'certificate') {
    const f = { name: ['#lic-name', 'Your name'], cs: ['#lic-cs', 'XX·00'], score: ['#lic-score', '—'] }, L = k => $(`[data-lic=${k}]`);
    const saved = store.get('licence', { cs: store.get('callsign', '') });
    const paint = () => { for (const k in f) { let v = (saved[k] || '').trim(); if (k === 'cs') v = v.toUpperCase(); if (k === 'score' && v) v = Math.max(0, Math.min(100, +v || 0)) + ' of 100'; L(k).textContent = v || f[k][1]; } };
    for (const k in f) { const i = $(f[k][0]); i.value = saved[k] || ''; i.addEventListener('input', () => { saved[k] = i.value; store.set('licence', saved); paint(); }); }
    L('date').textContent = new Date().toLocaleDateString(undefined, { year: 'numeric', month: 'long', day: 'numeric' });
    $('.lic-row').innerHTML = Array.from({ length: TOTAL }, (_, i) => `<i class="d${Math.floor(i / 4) + 1}${done['lab' + String(i + 1).padStart(2, '0')] ? ' on' : ''}">${i + 1}</i>`).join('');
    paint();
  }

  /* step tracker pill: "Step 4/11 · title" */
  const stepsH = $$('h3.step');
  const pill = $('.stepper');
  if (stepsH.length > 2 && pill && 'IntersectionObserver' in window) {
    const seen = new Set();
    const io = new IntersectionObserver(es => {
      es.forEach(e => { if (e.isIntersecting) seen.add(e.target); });
      let cur = null; stepsH.forEach(h => { if (h.getBoundingClientRect().top < innerHeight * .4) cur = h; });
      if (!cur) { pill.hidden = true; return; }
      const i = stepsH.indexOf(cur);
      pill.hidden = false;
      $('.stepper-n', pill).textContent = `Step ${i + 1}/${stepsH.length}`;
      $('.stepper-t', pill).textContent = cur.childNodes[0].textContent.replace(/^\s*\d+(\.\d+)?\s*·\s*/, '');
    }, { rootMargin: '0px 0px -55% 0px' });
    stepsH.forEach(h => io.observe(h));
    addEventListener('scroll', () => { if (scrollY < 200) pill.hidden = true; }, { passive: true });
  }

  /* lab timer: click start/pause, double-click reset */
  const tm = $('.timer');
  if (tm) {
    const total = (+tm.dataset.min) * 60; let left = total, iv = null;
    const b = $('b', tm), s = $('small', tm);
    const show = () => { const m = Math.floor(Math.abs(left) / 60), sec = Math.abs(left) % 60; b.textContent = `${left < 0 ? '-' : ''}${m}:${String(sec).padStart(2, '0')}`; tm.classList.toggle('low', left <= total * .2 && left > 0); tm.classList.toggle('out', left <= 0); };
    tm.addEventListener('click', () => { if (iv) { clearInterval(iv); iv = null; tm.classList.remove('run'); s.textContent = 'paused'; } else { iv = setInterval(() => { left--; show(); }, 1000); tm.classList.add('run'); s.textContent = 'running · double-click resets'; } });
    tm.addEventListener('dblclick', () => { clearInterval(iv); iv = null; left = total; tm.classList.remove('run'); s.textContent = 'click to start'; show(); });
  }

  /* reveal on scroll (index cards) */
  const ups = $$('.lab, .player, .card, .daybadge');
  if (!reduce && 'IntersectionObserver' in window) {
    ups.forEach(el => el.classList.add('reveal-up'));
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { threshold: 0 });
    ups.forEach(el => io.observe(el));
  }

  /* masthead: gold dust drifting up through the lamp light */
  $$('canvas.mast-fx').forEach(cv => {
    if (reduce) return;
    const ctx = cv.getContext('2d'), dpr = devicePixelRatio || 1, cols = ['#D8B25C', '#F5DC94', '#F5DC94', '#EBCF8C', '#FFF6D6'];
    const pick = () => cols[Math.floor(Math.random() * cols.length)];
    let w, h, lights = [], visible = true;
    const size = () => { w = cv.width = cv.offsetWidth * dpr; h = cv.height = cv.offsetHeight * dpr; };
    const light = y => ({ x: Math.random() * w, y: y ?? h + 8, r: (.6 + Math.random() * 1.5) * dpr, v: (.06 + Math.random() * .2) * dpr, c: pick(), p: Math.random() * 6 });
    size(); addEventListener('resize', size);
    for (let i = 0; i < 38; i++) lights.push(light(Math.random() * h));
    if ('IntersectionObserver' in window) new IntersectionObserver(es => { const was = visible; visible = es[0].isIntersecting; if (visible && !was) requestAnimationFrame(frame); }).observe(cv);
    function frame(t) {
      if (!visible) return;
      ctx.clearRect(0, 0, w, h);
      lights.forEach(l => { l.y -= l.v; if (l.y < -8) Object.assign(l, light()); l.x += Math.sin(t / 1900 + l.p) * .12 * dpr; ctx.globalAlpha = .22 + .2 * Math.sin(t / 900 + l.p); ctx.fillStyle = l.c; ctx.beginPath(); ctx.arc(l.x, l.y, l.r, 0, 7); ctx.fill(); });
      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  });
})();

/* pointer-over state for mouse users: adds .is-over to the element under the pointer and its ancestors (used by the stylesheet) */
(() => { let on = []; const clear = () => { on.forEach(n => n.classList.remove('is-over')); on = []; };
  addEventListener('pointerover', e => { if (e.pointerType !== 'mouse') return; const now = e.composedPath().filter(n => n.nodeType === 1);
    on.forEach(n => { if (!now.includes(n)) n.classList.remove('is-over'); }); now.forEach(n => n.classList.add('is-over')); on = now; }, { passive: true });
  document.documentElement.addEventListener('pointerleave', clear); addEventListener('blur', clear); })();
