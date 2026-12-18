document.getElementById('y').textContent = new Date().getFullYear();

const root = document.documentElement;

// Always white: clear any dark setting saved by the old toggle
try { localStorage.removeItem('theme'); } catch (e) {}

// Thin line under the nav once the page is scrolled
const nav = document.querySelector('.nav');
const onScroll = () => nav.classList.toggle('scrolled', scrollY > 8);
addEventListener('scroll', onScroll, { passive: true });
onScroll();

// "How it works" walkthrough on project pages: click a step, or use Back / Next
// (or the arrow keys). Picture parts marked data-step="n" appear from step n on.
document.querySelectorAll('[data-walkthrough]').forEach(w => {
  const items = [...w.querySelectorAll('.step-list li')];
  const parts = [...w.querySelectorAll('[data-step]')];
  const prev = w.querySelector('[data-prev]');
  const next = w.querySelector('[data-next]');
  const label = w.querySelector('[data-current]');
  let cur = 0;

  const show = n => {
    cur = Math.max(0, Math.min(items.length - 1, n));
    items.forEach((li, i) => {
      li.querySelector('.step-btn').setAttribute('aria-expanded', i === cur);
      li.classList.toggle('done', i < cur);
    });
    parts.forEach(el => {
      const k = +el.dataset.step;
      el.classList.toggle('pending', k > cur + 1);
      el.classList.toggle('current', k === cur + 1);
    });
    prev.disabled = cur === 0;
    next.textContent = cur === items.length - 1 ? 'Start over ↺' : 'Next step →';
    label.textContent = cur + 1;
  };

  items.forEach((li, i) => li.querySelector('.step-btn').addEventListener('click', () => show(i)));
  prev.addEventListener('click', () => show(cur - 1));
  next.addEventListener('click', () => show(cur === items.length - 1 ? 0 : cur + 1));
  addEventListener('keydown', e => {
    if (e.target.closest('input, textarea')) return;
    if (e.key === 'ArrowRight') show(cur + 1);
    if (e.key === 'ArrowLeft') show(cur - 1);
  });
  show(0);
});

// Work page: filter the project list by group
document.querySelectorAll('[data-filters]').forEach(box => {
  const chips = [...box.querySelectorAll('.chip')];
  const rows = [...box.querySelectorAll('.proj')];
  chips.forEach(chip => chip.addEventListener('click', () => {
    const g = chip.dataset.filter;
    chips.forEach(c => c.setAttribute('aria-pressed', c === chip));
    rows.forEach(r => { r.hidden = g !== 'all' && r.dataset.group !== g; });
  }));
});

// About page: a robot arm following the same path, with and without GC pauses.
document.querySelectorAll('[data-arm]').forEach(fig => {
  const svg = fig.querySelector('svg');
  const l1 = svg.querySelector('.arm-l1'), l2 = svg.querySelector('.arm-l2');
  const j1 = svg.querySelector('.arm-j1'), tip = svg.querySelector('.arm-tip');
  const trail = svg.querySelector('.arm-trail');
  const toggle = fig.querySelector('.arm-toggle');
  const status = fig.querySelector('.arm-status');
  const BX = 180, BY = 174, L1 = 74, L2 = 62;
  const rand = (a, b) => a + Math.random() * (b - a);
  let gc = true, t = 0, last = 0, frozenUntil = 0, nextPause = 0, running = false, visible = false;
  const pts = [];

  const draw = () => {
    const a1 = -Math.PI / 2 + 0.75 * Math.sin(t * 1.1);
    const a2 = 0.5 + 0.9 * Math.sin(t * 1.6 + 0.8);
    const x1 = BX + L1 * Math.cos(a1), y1 = BY + L1 * Math.sin(a1);
    const x2 = x1 + L2 * Math.cos(a1 + a2), y2 = y1 + L2 * Math.sin(a1 + a2);
    l1.setAttribute('x2', x1); l1.setAttribute('y2', y1);
    l2.setAttribute('x1', x1); l2.setAttribute('y1', y1); l2.setAttribute('x2', x2); l2.setAttribute('y2', y2);
    j1.setAttribute('cx', x1); j1.setAttribute('cy', y1);
    tip.setAttribute('cx', x2); tip.setAttribute('cy', y2);
    pts.push(x2.toFixed(1) + ',' + y2.toFixed(1));
    if (pts.length > 70) pts.shift();
    trail.setAttribute('points', pts.join(' '));
  };

  const frame = now => {
    if (!running) return;
    const dt = last ? Math.min((now - last) / 1000, 0.5) : 0;
    last = now;
    t += dt;                                   // real time keeps moving, paused or not
    if (gc && now >= nextPause && now >= frozenUntil) {
      const ms = Math.round(rand(140, 260));
      frozenUntil = now + ms;
      nextPause = frozenUntil + rand(450, 1000);
      status.textContent = 'GC pause · ' + ms + ' ms';
      fig.classList.add('paused');
    }
    if (now < frozenUntil) { requestAnimationFrame(frame); return; }   // frozen: nothing moves
    if (fig.classList.contains('paused')) {
      fig.classList.remove('paused');
      status.textContent = gc ? 'Running · GC pauses on' : 'Running smoothly';
    }
    draw();
    requestAnimationFrame(frame);
  };

  const start = () => { if (running) return; running = true; last = 0; requestAnimationFrame(frame); };
  const stop = () => { running = false; };

  toggle.addEventListener('click', () => {
    gc = !gc;
    toggle.setAttribute('aria-pressed', gc);
    toggle.innerHTML = 'GC pauses: <b>' + (gc ? 'ON' : 'OFF') + '</b>';
    frozenUntil = 0; nextPause = performance.now() + 300; pts.length = 0;
    fig.classList.remove('paused');
    status.textContent = gc ? 'Running · GC pauses on' : 'Running smoothly';
    if (visible) start();
  });

  draw();
  status.textContent = 'Running · GC pauses on';
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) {
    status.textContent = 'Animation off (reduced motion)';
    return;
  }
  new IntersectionObserver(([e]) => { visible = e.isIntersecting; visible ? start() : stop(); }).observe(fig);
});

// Redis page: a tiny in-browser imitation of redis-cli (strings, lists, sorted sets, expiry).
document.querySelectorAll('[data-redis]').forEach(box => {
  const out = box.querySelector('.cli-out');
  const form = box.querySelector('.cli-in');
  const input = form.querySelector('input');
  const db = new Map();
  const hist = []; let hi = 0;

  const get = k => {
    const e = db.get(k);
    if (e && e.exp && Date.now() >= e.exp) { db.delete(k); return undefined; }
    return e;
  };
  const err = m => ({ err: m });
  const WRONG = err('WRONGTYPE Operation against a key holding the wrong kind of value');
  const ARGS = c => err("ERR wrong number of arguments for '" + c.toLowerCase() + "' command");
  const isInt = s => /^-?\d+$/.test(s);
  const typed = (k, type) => { const e = get(k); if (e && e.type !== type) throw WRONG; return e; };
  const range = (len, a, b) => {
    a = +a; b = +b;
    if (a < 0) a = Math.max(len + a, 0);
    if (b < 0) b = len + b;
    return [a, Math.min(b, len - 1)];
  };
  const zsorted = e => [...e.v.entries()].sort((x, y) => x[1] - y[1] || (x[0] < y[0] ? -1 : 1));

  const cmds = {
    PING: a => a.length > 1 ? ARGS('PING') : a.length ? a[0] : { ok: 'PONG' },
    ECHO: a => a.length !== 1 ? ARGS('ECHO') : a[0],
    SET: a => {
      if (a.length < 2) return ARGS('SET');
      let exp = 0;
      for (let i = 2; i < a.length; i += 2) {
        const opt = a[i].toUpperCase(), n = a[i + 1];
        if (!['EX', 'PX'].includes(opt) || !isInt(n || '')) return err('ERR syntax error');
        exp = Date.now() + +n * (opt === 'EX' ? 1000 : 1);
      }
      db.set(a[0], { type: 'string', v: a[1], exp }); return { ok: 'OK' };
    },
    GET: a => { if (a.length !== 1) return ARGS('GET'); const e = typed(a[0], 'string'); return e ? e.v : null; },
    DEL: a => a.length ? a.filter(k => get(k) && db.delete(k)).length : ARGS('DEL'),
    EXISTS: a => a.length ? a.filter(k => get(k)).length : ARGS('EXISTS'),
    INCR: a => a.length !== 1 ? ARGS('INCR') : cmds.INCRBY([a[0], '1']),
    DECR: a => a.length !== 1 ? ARGS('DECR') : cmds.INCRBY([a[0], '-1']),
    INCRBY: a => {
      if (a.length !== 2) return ARGS('INCRBY');
      const e = typed(a[0], 'string');
      if ((e && !isInt(e.v)) || !isInt(a[1])) return err('ERR value is not an integer or out of range');
      const n = (e ? +e.v : 0) + +a[1];
      db.set(a[0], { type: 'string', v: String(n), exp: e ? e.exp : 0 }); return n;
    },
    EXPIRE: a => { if (a.length !== 2 || !isInt(a[1])) return ARGS('EXPIRE'); const e = get(a[0]); if (!e) return 0; e.exp = Date.now() + +a[1] * 1000; return 1; },
    TTL: a => { if (a.length !== 1) return ARGS('TTL'); const e = get(a[0]); return !e ? -2 : !e.exp ? -1 : Math.ceil((e.exp - Date.now()) / 1000); },
    TYPE: a => { if (a.length !== 1) return ARGS('TYPE'); const e = get(a[0]); return { ok: e ? e.type : 'none' }; },
    KEYS: a => {
      if (a.length !== 1) return ARGS('KEYS');
      const re = new RegExp('^' + a[0].replace(/[.+^${}()|[\]\\]/g, '\\$&').replace(/\*/g, '.*').replace(/\?/g, '.') + '$');
      return [...db.keys()].filter(k => get(k) && re.test(k));
    },
    LPUSH: a => push(a, 'LPUSH', true),
    RPUSH: a => push(a, 'RPUSH', false),
    LPOP: a => { if (a.length !== 1) return ARGS('LPOP'); const e = typed(a[0], 'list'); if (!e) return null; const v = e.v.shift(); if (!e.v.length) db.delete(a[0]); return v; },
    RPOP: a => { if (a.length !== 1) return ARGS('RPOP'); const e = typed(a[0], 'list'); if (!e) return null; const v = e.v.pop(); if (!e.v.length) db.delete(a[0]); return v; },
    LLEN: a => { if (a.length !== 1) return ARGS('LLEN'); const e = typed(a[0], 'list'); return e ? e.v.length : 0; },
    LRANGE: a => {
      if (a.length !== 3 || !isInt(a[1]) || !isInt(a[2])) return ARGS('LRANGE');
      const e = typed(a[0], 'list'); if (!e) return [];
      const [s, t] = range(e.v.length, a[1], a[2]); return s > t ? [] : e.v.slice(s, t + 1);
    },
    ZADD: a => {
      if (a.length < 3 || a.length % 2 === 0) return ARGS('ZADD');
      const pairs = [];
      for (let i = 1; i < a.length; i += 2) { if (isNaN(+a[i])) return err('ERR value is not a valid float'); pairs.push([+a[i], a[i + 1]]); }
      let e = typed(a[0], 'zset');
      if (!e) { e = { type: 'zset', v: new Map(), exp: 0 }; db.set(a[0], e); }
      let added = 0;
      for (const [s, m] of pairs) { if (!e.v.has(m)) added++; e.v.set(m, s); }
      return added;
    },
    ZRANGE: a => {
      const ws = a.length === 4 && a[3].toUpperCase() === 'WITHSCORES';
      if ((a.length !== 3 && !ws) || !isInt(a[1]) || !isInt(a[2])) return ARGS('ZRANGE');
      const e = typed(a[0], 'zset'); if (!e) return [];
      const all = zsorted(e), [s, t] = range(all.length, a[1], a[2]);
      return s > t ? [] : all.slice(s, t + 1).flatMap(([m, sc]) => ws ? [m, String(sc)] : [m]);
    },
    ZSCORE: a => { if (a.length !== 2) return ARGS('ZSCORE'); const e = typed(a[0], 'zset'); return e && e.v.has(a[1]) ? String(e.v.get(a[1])) : null; },
    ZCARD: a => { if (a.length !== 1) return ARGS('ZCARD'); const e = typed(a[0], 'zset'); return e ? e.v.size : 0; },
    FLUSHALL: () => { db.clear(); return { ok: 'OK' }; },
    HELP: () => ({ raw: 'Commands in this demo:\n  PING ECHO SET GET DEL EXISTS INCR DECR INCRBY EXPIRE TTL TYPE KEYS\n  LPUSH RPUSH LPOP RPOP LLEN LRANGE\n  ZADD ZRANGE ZSCORE ZCARD FLUSHALL CLEAR\nThe real Java server also supports streams, pub/sub, geo,\ntransactions, persistence and replication.' }),
  };
  function push(a, name, left) {
    if (a.length < 2) return ARGS(name);
    let e = typed(a[0], 'list');
    if (!e) { e = { type: 'list', v: [], exp: 0 }; db.set(a[0], e); }
    for (const v of a.slice(1)) left ? e.v.unshift(v) : e.v.push(v);
    return e.v.length;
  }

  const fmt = r => {
    if (r === null || r === undefined) return '(nil)';
    if (typeof r === 'number') return '(integer) ' + r;
    if (typeof r === 'string') return JSON.stringify(r);
    if (Array.isArray(r)) return r.length ? r.map((x, i) => (i + 1) + ') ' + JSON.stringify(x)).join('\n') : '(empty array)';
    if (r.err) return '(error) ' + r.err;
    if (r.ok) return r.ok;
    return r.raw;
  };
  const tokens = line => [...line.matchAll(/"((?:[^"\\]|\\.)*)"|'([^']*)'|(\S+)/g)].map(m => m[1] !== undefined ? m[1].replace(/\\(.)/g, '$1') : m[2] !== undefined ? m[2] : m[3]);

  const print = (text, cls) => {
    const p = document.createElement('pre');
    if (cls) p.className = cls;
    p.textContent = text;
    out.appendChild(p);
    out.scrollTop = out.scrollHeight;
  };
  const run = line => {
    line = line.trim();
    if (!line) return;
    hist.push(line); hi = hist.length;
    print('127.0.0.1:6379> ' + line, 'cmd');
    const [name, ...args] = tokens(line);
    const c = name.toUpperCase();
    if (c === 'CLEAR') { out.textContent = ''; return; }
    let r;
    try { r = cmds[c] ? cmds[c](args) : err("ERR unknown command '" + name + "', try HELP"); }
    catch (e) { r = e; }
    print(fmt(r), r && r.err ? 'error' : '');
  };

  form.addEventListener('submit', e => { e.preventDefault(); run(input.value); input.value = ''; });
  input.addEventListener('keydown', e => {
    if (e.key === 'ArrowUp' && hi > 0) { hi--; input.value = hist[hi]; e.preventDefault(); }
    if (e.key === 'ArrowDown') { hi = Math.min(hi + 1, hist.length); input.value = hist[hi] || ''; e.preventDefault(); }
  });
  box.querySelectorAll('.cli-try button').forEach(btn => btn.addEventListener('click', () => { run(btn.textContent); input.focus({ preventScroll: true }); }));
  out.addEventListener('click', () => input.focus());
  print('# Type a Redis command and press Enter, or tap one below. HELP lists them all.', 'muted-line');
});
