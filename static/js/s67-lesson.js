/* European School maths S6-S7 lessons (docs/EURSC_MATHS_S6_S7_LESSONS_PLAN.md, decisions D9 and D10).
 * Animations: the sheets' SMIL figures play only while on screen in an open section, start from the beginning the
 * first time they are seen, and have a pause/play button (WCAG 2.2.2). Under reduced motion the CSS shows the still
 * version and nothing here runs.
 * Notes: a wrong pick in a Quick Check shows that option's note (the sheet's "Watch out"). */
(function () {
  'use strict';

  var reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function setupFigure(fig) {
    var svg = fig.querySelector('svg');
    if (!svg || typeof svg.pauseAnimations !== 'function' || !svg.querySelector('animate, animateTransform, animateMotion')) return;
    var state = { seen: false, visible: false, userPaused: false };
    var section = fig.closest('details');
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'btn btn-outline btn-sm s67-anim-btn';

    function label() {
      btn.textContent = state.userPaused ? 'Play animation' : 'Pause animation';
      btn.setAttribute('aria-pressed', state.userPaused ? 'true' : 'false');
    }

    function update() {
      var open = !section || section.open;
      if (state.visible && open && !state.userPaused) {
        if (!state.seen) { state.seen = true; svg.setCurrentTime(0); }
        svg.unpauseAnimations();
      } else {
        svg.pauseAnimations();
      }
    }

    btn.addEventListener('click', function () {
      state.userPaused = !state.userPaused;
      label();
      update();
    });
    label();
    fig.insertBefore(btn, svg.nextSibling);
    svg.pauseAnimations();
    svg.setCurrentTime(0);

    if (section) section.addEventListener('toggle', update);
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          state.visible = entry.isIntersecting && entry.intersectionRatio >= 0.4;
          update();
        });
      }, { threshold: [0, 0.4, 1] }).observe(svg);
    } else {
      state.visible = true;
      update();
    }
  }

  function showNote(event) {
    var btn = event.target.closest('.s67-lesson .mcq-btn[data-note]');
    if (!btn || !btn.classList.contains('is-wrong')) return;
    var feedback = btn.closest('.mcq-inline') && btn.closest('.mcq-inline').querySelector('.mcq-feedback');
    if (!feedback || feedback.querySelector('.s67-note')) return;
    var note = document.createElement('span');
    note.className = 's67-note';
    note.textContent = btn.getAttribute('data-note');
    feedback.appendChild(note);
    if (window.MathJax && typeof window.MathJax.typesetPromise === 'function' && /\\\(/.test(note.textContent)) {
      window.MathJax.typesetPromise([note]).catch(function () {});
    }
  }

  function init() {
    document.querySelectorAll('.s67-lesson figure[data-s67-anim]').forEach(function (fig) {
      var svg = fig.querySelector('svg');
      if (reduced) { if (svg && typeof svg.pauseAnimations === 'function') svg.pauseAnimations(); }  // only the still shows
      else setupFigure(fig);
    });
    document.addEventListener('click', showNote);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
