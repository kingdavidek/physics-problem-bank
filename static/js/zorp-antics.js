/* Zorp antics: the moves (plan "Zorp: more expressions and movements", Phase 2; table in models/zorp_rig.py ANTIC_CLIPS).
   Loaded after zorp-poses.js and joined through pbZorp.register(fn). Every move is a beat clip of zorp-poses.js (pbZorp.beatClip)
   with up to four tracks of its own, transform and opacity only: a (antennae [ms, left, right] in degrees, in place of the whip),
   o (root opacity), sh (shadow opacity, in place of its track) and h (a wardrobe hat that comes off [ms, dx, dy, degrees]; FLIP). Lists end at 9e3,
   which clamps to the clip end. Each move ends standing (arm shapes back), is under 2 s and has its still face for reduced motion; hat-flip has none (a gag, so
   reduced motion skips it). buffer loops a 2 px jitter until stop() (at most LOOP ms); buffer-done is its pop to a smile.
   Adds pbZorp.canFlipHat(el).
   Phase 3 wires them in (limits and lists in models/zorp_rig.py ANTIC_LIMITS, QUIET_PAGES, GAG_CLIPS, TAP_SMALL, DANCES):
   * react(): the answer run from celebrate.js (opts.run) turns the 3rd correct in a row into spring-boing and the 5th into
     zoom-by; a milestone's flex becomes double-take; the lesson-complete dance rotates dance, robot-dance, moonwalk (tab session).
   * taps on the corner Zorp's body: one reaction at a time, TAP ms apart; a quick run builds up to bonk (5th; googly-shake away
     from quiet pages) and the deadpan stare with its line (10th). Nothing with motion off.
   * quiet pages: after GAG_WAIT ms without input, one of Zorp's own gags, at most one a page view and one every GAG_GAP ms (the
     time is kept in sessionStorage), only at full motion, never while a bubble, dialog, tour or menu is open, never with sound. */
(function () {
  'use strict';
  var pb = window.pbZorp;
  if (!pb || typeof pb.register !== 'function' || typeof pb.beatClip !== 'function' || pb.hasClip('bonk')) return;
  var FLIP = /zorp-hat--(mortarboard|toque|beanie|crown)\b/;
  var LOOP = 30000;
  var JIT = [{ transform: 'translate(0,0)' }, { offset: 0.25, transform: 'translate(1px,0)' }, { offset: 0.75, transform: 'translate(-1px,0)' }, { transform: 'translate(0,0)' }];

  pb.register(function (rt) {
    function hatOf(parts) {
      var h = parts.hatRide && parts.hatRide.firstElementChild;
      return h && FLIP.test(h.getAttribute('class') || '') ? h : null;
    }

    function clip(o) {
      var c = pb.beatClip(o);
      var base = c.tracks;
      c.tracks = function (parts, pupils, opts) {
        var out = base(parts, pupils, opts);
        var at = function (ms) { return Math.min(1, ms / c.dur); };
        var fade = function (l) { return l.map(function (p) { return { offset: at(p[0]), opacity: p[1] }; }); };
        var ant = function (i) { return o.a.map(function (p) { return { offset: at(p[0]), transform: 'rotate(' + p[i] + 'deg)' }; }); };
        if (o.a) {
          out = out.filter(function (x) { return x[0] !== parts.antL && x[0] !== parts.antR; });
          out.push([parts.antL, ant(1)], [parts.antR, ant(2)]);
        }
        if (o.o) out.push([parts.root, fade(o.o)]);
        // sh replaces the shadow's own track: its counter-lift would stretch the root's box, and the box sets the pivot
        if (o.sh) out = out.filter(function (x) { return x[0] !== parts.shadow; }).concat([[parts.shadow, fade(o.sh)]]);
        var hat = o.h && hatOf(parts);
        if (hat) {
          // the hat's own translate is an attribute, which a CSS transform replaces: every frame starts from it
          var m = /translate\(([-\d.]+)[ ,]+([-\d.]+)/.exec(hat.getAttribute('transform') || '') || [0, 0, 0];
          out.push([hat, o.h.map(function (p) {
            return { offset: at(p[0]), transform: 'translate(' + (+m[1] + p[1]) + 'px,' + (+m[2] + p[2]) + 'px) rotate(' + p[3] + 'deg)' };
          })]);
        }
        return out;
      };
      return c;
    }
    function add(name, c) { rt.clips[name] = c; if (rt.names.indexOf(name) === -1) rt.names.push(name); }
    var UP = [36, -36];
    function roll(ms) { return [{ pose: 'point-down', y: -1.5, r: -3, ms: ms, ease: 'out' }, { pose: 'point-down', y: 0.5, r: 1, ms: ms, ease: 'in' }]; }
    function snap(pose, more) {
      var b = { pose: pose, ms: 70, hold: 190, ease: 'out', aease: 'out' };
      Object.keys(more || {}).forEach(function (k) { b[k] = more[k]; });
      return b;
    }

    // ---- celebrations ----
    add('double-take', clip({ reduced: 'jaw-drop', beats: [
      { expr: 'nudge', dx: 3, hr: 10, ms: 110, hold: 150, ease: 'out' },
      { ms: 90, hold: 110, ease: 'out' },
      { expr: 'double-take', y: -4, s: [0.94, 1.07], ms: 80, hold: 150, ease: 'out' },
      { expr: 'jaw-drop', s: [1.03, 0.97], ms: 110, hold: 200, ease: 'in' }],
      a: [[0, 0, 0], [460, 0, 0], [530, UP[0], UP[1]], [1000, UP[0], UP[1]], [9e3, 0, 0]] }));
    add('drumroll', clip({ reduced: 'mischief', beats: [].concat(
      [{ pose: 'point-down', expr: 'mischief', ms: 120, hold: 60, ease: 'out' }], roll(90), roll(70), roll(55), roll(45), roll(40),
      [{ pose: 'shrug-hi', expr: 'grin', y: -2, ms: 160, hold: 160, ease: 'overshoot' }, { ms: 150, ease: 'out' }]) }));
    add('robot-dance', clip({ reduced: 'grin', beats: [
      snap('flex', { expr: 'grin', cue: 'beep', r: -6 }), snap('point-r'), snap('flex', { r: 6 }), snap('point-l'),
      snap('victory', { y: -2, hold: 210 }), { ms: 160, ease: 'out' }],
      a: [[0, 0, 0], [70, -12, 12], [260, -12, 12], [330, 12, -12], [520, 12, -12], [590, -12, 12], [780, -12, 12], [850, 12, -12],
        [1040, 12, -12], [1110, 0, 0], [9e3, 0, 0]] }));
    add('moonwalk', clip({ reduced: 'grin', view: 'side', beats: [
      { pose: 'dance-a', expr: 'smug', dx: -3, r: -4, ms: 170, ease: 'io' },
      { dx: -6, r: -4, ms: 170, ease: 'io' },
      { pose: 'dance-a', dx: -9, r: -4, ms: 170, ease: 'io' },
      { dx: -12, r: -4, ms: 170, ease: 'io' },
      { pose: 'fist-up', expr: 'grin', y: -2, ms: 150, hold: 170, ease: 'overshoot' }, { ms: 140, ease: 'out' }] }));
    add('spring-boing', clip({ reduced: 'hyped', beats: [
      { pose: 'crouch', expr: 'determined', y: 2, s: [1.12, 0.88], ms: 130, hold: 60, ease: 'out' },
      { expr: 'hyped', fx: 'none', cue: 'boing', y: -16, s: [0.9, 1.12], ms: 160, ease: 'out' },
      { y: 1, s: [1.1, 0.9], ms: 120, ease: 'in' },
      { y: -8, s: [0.95, 1.06], ms: 120, ease: 'out' },
      { s: [1.06, 0.94], ms: 100, ease: 'in' },
      { y: -3, ms: 90, ease: 'out' },
      { s: [1.03, 0.97], ms: 80, ease: 'in' },
      { ms: 120, ease: 'overshoot' }] }));
    add('zoom-by', clip({ reduced: 'hyped', beats: [
      { pose: 'crouch', expr: 'hyped', fx: 'none', ms: 120, hold: 80, ease: 'out' },
      { fx: 'speed', dx: 32, r: 10, ms: 170, ease: 'in' },
      { dx: -32, r: 10, ms: 10, hold: 110 },
      { r: -4, ms: 200, ease: 'out' },
      { fx: 'none', ms: 130, ease: 'overshoot' },
      { pose: 'fist-up', expr: 'grin', ms: 150, hold: 170, ease: 'out' }, { ms: 140, ease: 'out' }],
      o: [[0, 1], [330, 1], [370, 0], [490, 0], [530, 1], [9e3, 1]] }));

    // ---- Zorp's own gags (quiet pages, taps) ----
    // zero-g turns about the body's centre: the root pivots near the feet (about 22 units below it; measured in Chromium), so each
    // quarter turn adds the offset. sh keeps the shadow out of the root's box, which would move the pivot.
    add('zero-g', clip({ reduced: 'grin', beats: [
      { pose: 'float', expr: 'curious', fx: 'none', y: -6, ms: 320, ease: 'out' },
      { pose: 'float', r: 90, dx: -22, y: -28, ms: 380, ease: 'io' },
      { pose: 'float', r: 180, y: -49, ms: 380, ease: 'io' },
      { pose: 'float', expr: 'deadpan', r: 180, y: -49, ms: 60, hold: 300 },
      { pose: 'crouch', expr: 'googly', fx: 'dust', r: 360, y: 1, s: [1.12, 0.88], ms: 200, ease: 'in' },
      { expr: 'grin', fx: 'none', r: 360, ms: 180, ease: 'overshoot' }],
      sh: [[0, 1], [140, 0], [1500, 0], [1640, 1], [9e3, 1]] }));
    add('sneeze', clip({ reduced: 'grin', beats: [
      { expr: 'startled', ms: 80, hold: 200, ease: 'out' },
      { expr: 'curious', fx: 'none', r: -8, y: -2, s: [0.92, 1.08], ms: 280, hold: 120, ease: 'io' },
      { expr: 'laugh', dx: -6, r: 9, y: 1, s: [1.08, 0.93], ms: 70, hold: 170, ease: 'out' },
      { expr: 'googly', dx: -2, r: -4, ms: 160, hold: 200, ease: 'overshoot' },
      { expr: 'grin', ms: 160, hold: 80, ease: 'out' }],
      a: [[0, 0, 0], [80, UP[0], UP[1]], [280, UP[0], UP[1]], [560, 10, -10], [680, 0, 0], [750, 24, 24], [900, -10, -10], [1040, 0, 0], [9e3, 0, 0]] }));
    add('static-zap', clip({ reduced: 'grin', beats: [
      { pose: 'wave-hi', expr: 'curious', fx: 'none', ms: 150, ease: 'out' },
      { pose: 'wave-lo', ms: 90, ease: 'io' }, { pose: 'wave-hi', ms: 90, ease: 'io' }, { pose: 'wave-lo', ms: 90, ease: 'io' },
      { expr: 'startled', fx: 'zap', y: -3, s: [0.95, 1.06], ms: 70, hold: 210, ease: 'out' },
      { expr: 'deadpan', ms: 120, hold: 280, ease: 'out' },
      { expr: 'grin', ms: 160, ease: 'out' }],
      a: [[0, 0, 0], [420, 0, 0], [490, -20, 20], [540, -14, 14], [590, -22, 22], [640, -15, 15], [700, -20, 20], [1100, -18, 18], [1260, 0, 0], [9e3, 0, 0]] }));
    add('bonk', clip({ reduced: 'grin', beats: [
      { pose: 'crouch', expr: 'determined', ms: 100, ease: 'out' },
      { expr: 'grin', dx: 8, y: -8, r: 10, s: [0.95, 1.06], ms: 160, ease: 'out' },
      { expr: 'startled', fx: 'none', dx: 12, s: [0.88, 1.06], ms: 70, hold: 120, ease: 'in' },
      { expr: 'cross-eyed', dx: 4, y: -2, r: -6, ms: 160, hold: 360, ease: 'out' },
      { dx: 4, r: 6, ms: 80, ease: 'io' }, { dx: 2, r: -6, ms: 80, ease: 'io' }, { r: 4, ms: 70, ease: 'io' },
      { expr: 'grin', ms: 120, hold: 100, ease: 'out' }] }));
    add('hat-flip', clip({ beats: [
      { expr: 'startled', y: -2, ms: 80, hold: 420, ease: 'out' },
      { expr: 'deadpan', fx: 'none', ms: 100, hold: 380, ease: 'out' },
      { pose: 'wave-hi', expr: 'grin', ms: 160, hold: 120, ease: 'out' },
      { ms: 180, ease: 'out' }],
      a: [[0, 0, 0], [80, UP[0], UP[1]], [480, UP[0], UP[1]], [580, 0, 0], [9e3, 0, 0]],
      h: [[0, 0, 0, 0], [90, 0, -8, -20], [260, 0, -18, 190], [420, 1, -6, 330], [500, 2, 1, 386], [980, 2, 1, 386], [1140, 0, 0, 360], [9e3, 0, 0, 360]] }));
    // tap reactions (spring-boing and bonk too)
    add('giggle', clip({ reduced: 'laugh', beats: [
      { expr: 'laugh', r: -7, ms: 80, ease: 'out' }, { r: 6, ms: 90, ease: 'io' }, { r: -5, ms: 90, ease: 'io' }, { r: 4, ms: 90, ease: 'io' },
      { expr: 'grin', ms: 120, ease: 'out' }] }));
    add('googly-shake', clip({ reduced: 'grin', beats: [
      { expr: 'googly', dx: -2, hr: -6, ms: 60, ease: 'out' }, { dx: 2, hr: 6, ms: 70, ease: 'io' }, { dx: -2, hr: -6, ms: 70, ease: 'io' },
      { dx: 2, hr: 6, ms: 70, ease: 'io' }, { ms: 80, hold: 220, ease: 'out' }, { expr: 'grin', ms: 120, ease: 'out' }] }));
    add('deadpan-stare', clip({ reduced: 'grin', beats: [
      { expr: 'deadpan', ms: 120, hold: 1100, ease: 'out' }, { expr: 'grin', ms: 160, ease: 'out' }] }));

    // ---- the AI helper ----
    // buffer: the buffering face (its rings turn by CSS at full motion) and a 2 px jitter, until stop() or LOOP. Reduced and off: the face.
    add('buffer', { dur: 600, reducedFace: 'buffering', custom: function (inst) {
      rt.tempFace(inst, 'buffering', LOOP);
      var root = inst.parts.root;
      if (rt.level() === 'full' && root && typeof root.animate === 'function') {
        inst.anims.push(root.animate(JIT, { duration: 600, iterations: LOOP / 600, easing: 'linear' }));
      }
      rt.after(inst, LOOP, function () { inst.busy = false; });
      return Promise.resolve(true);
    } });
    add('buffer-done', clip({ reduced: 'soft-smile', beats: [
      { expr: 'soft-smile', y: -3, s: [0.96, 1.05], ms: 90, ease: 'out' }, { s: [1.04, 0.96], ms: 90, ease: 'in' }, { ms: 120, ease: 'overshoot' }] }));

    pb.canFlipHat = function (el) { var i = rt.inst({ el: el }); return !!(i && hatOf(i.parts)); };

    // ---- Phase 3: the wiring ----
    var D = document;
    var W = window;
    var GAG_WAIT = 40000;
    var GAG_GAP = 600000;
    var TAP = 1500;
    var TAP_RUN = 4000;
    var QUIET = ['profile', 'topics_index'];
    var GAGS = ['zero-g', 'sneeze', 'static-zap', 'bonk', 'hat-flip'];
    var SMALL = ['spring-boing', 'giggle', 'googly-shake'];
    var DANCES = ['dance', 'robot-dance', 'moonwalk'];
    // BEGIN COPY (Zorp's voice; models/zorp_voice.py extract_antics_copy lints it)
    var COPY = {
      tickle: 'I’m a bot, but that tickles.'
    };
    // END COPY
    function keep(k, v) {
      try {
        if (v === undefined) return W.sessionStorage.getItem(k);
        W.sessionStorage.setItem(k, v);
      } catch (e) { /* no storage: the limits fall back to this page view */ }
      return null;
    }
    function page() { return (D.body && D.body.getAttribute('data-guide-endpoint')) || ''; }
    function quiet() { return QUIET.indexOf(page()) !== -1; }
    function corner() { return D.querySelector('#study-buddy [data-buddy-face]'); }
    function pick(list, not) {
      var pool = list.filter(function (n) { return n !== not; });
      return pool[Math.floor(Math.random() * pool.length)];
    }

    rt.react(function (kind, now, o) {
      var p = pb.reactPlan(kind, now, true);
      var run = o && o.run;
      function swap(clip) { p = { clip: clip, big: true, dur: rt.clips[clip].dur, cue: p.cue }; }
      if (!p) return p;
      if (kind === 'streak' && run === 3) swap('spring-boing');
      else if (kind === 'correct' && run === 5) swap('zoom-by');
      else if (kind === 'milestone' && p.clip === 'flex') swap('double-take');
      else if (kind === 'lesson_complete' && p.clip === 'dance') {
        var i = (parseInt(keep('pb-zorp-dance'), 10) || 0) % DANCES.length;
        keep('pb-zorp-dance', String(i + 1));
        if (i) swap(DANCES[i]);
      }
      return p;
    });

    var taps = { n: 0, at: 0, played: -1e9, last: '', bonk: 0, stare: 0 };
    function say(text) {
      var host = D.getElementById('app-toast-host');
      if (!host) return;
      var el = D.createElement('div');
      el.className = 'app-toast is-info';
      el.setAttribute('aria-hidden', 'true');   // a joke, not news: screen readers hear nothing new
      el.textContent = text;
      host.appendChild(el);
      W.setTimeout(function () {
        el.classList.add('is-leaving');
        W.setTimeout(function () { if (el.parentNode) el.parentNode.removeChild(el); }, 300);
      }, 2600);
    }
    function tap() {
      var el = corner();
      if (!el || rt.level() === 'off' || D.body.classList.contains('guide-open')) return;
      var t = Date.now();
      if (t - taps.at > TAP_RUN) { taps.n = 0; taps.bonk = taps.stare = 0; }
      taps.n += 1;
      taps.at = t;
      if (t - taps.played < TAP) return;
      var clip;
      if (taps.n >= 10 && !taps.stare) { clip = 'deadpan-stare'; taps.stare = 1; }
      else if (taps.n >= 5 && !taps.bonk) { clip = quiet() ? 'bonk' : 'googly-shake'; taps.bonk = 1; }
      else clip = pick(SMALL, taps.last);
      taps.played = t;
      taps.last = clip;
      pb.play(clip, { el: el, cue: clip === 'spring-boing' });
      if (clip === 'deadpan-stare') say(COPY.tickle);
    }

    var gag = { t: 0, done: false };
    function busy() {
      var b = D.body;
      return /\b(guide-open|guide-tour-open|pb-tour-on|pb-coach-on|nav-menu-open)\b/.test(b.className) ||
        !!D.querySelector('dialog[open], [aria-modal="true"], #study-buddy[data-buddy-state="card"]');
    }
    function arm() {
      W.clearTimeout(gag.t);
      if (!gag.done) gag.t = W.setTimeout(fire, GAG_WAIT);
    }
    function fire() {
      var el = corner();
      var inst = el && rt.inst({ el: el });
      if (!inst || rt.level() !== 'full' || Date.now() - (parseInt(keep('pb-zorp-gag'), 10) || 0) < GAG_GAP) { gag.done = true; return; }
      if (D.hidden || busy() || inst.busy) { arm(); return; }
      var g = pick(GAGS.filter(function (n) { return n !== 'hat-flip' || pb.canFlipHat(el); }), keep('pb-zorp-gag-last'));
      gag.done = true;
      keep('pb-zorp-gag', String(Date.now()));
      keep('pb-zorp-gag-last', g);
      pb.play(g, { el: el, ifIdle: true });
    }

    function wire() {
      var el = corner();
      var body = el && el.querySelector('.buddy-body');
      if (!body) return;
      body.style.pointerEvents = 'auto';   // only the body: the rest of the corner face stays click-through
      D.addEventListener('click', function (e) {
        if (e.target && e.target.closest && e.target.closest('#study-buddy .buddy-body')) tap();
      });
      if (!quiet()) return;
      ['pointerdown', 'keydown', 'wheel', 'touchstart', 'scroll'].forEach(function (ty) {
        D.addEventListener(ty, arm, { capture: true, passive: true });
      });
      arm();
    }
    if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', wire); else wire();
  });
}());
