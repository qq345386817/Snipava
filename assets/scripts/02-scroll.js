/* Scroll choreography: --duo-p sticky stage progress + bulletproof IntersectionObserver reveals */
(() => {
  const prefersReduced = () =>
    window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* 1. Reveal elements on scroll (IntersectionObserver + synchronous scroll sweep fallback) */
  const pendingReveals = new Set(Array.from(document.querySelectorAll('.reveal')));

  const revealEl = (el, observer) => {
    el.classList.add('is-in');
    pendingReveals.delete(el);
    if (observer) observer.unobserve(el);
  };

  if (pendingReveals.size) {
    if (prefersReduced() || !('IntersectionObserver' in window)) {
      pendingReveals.forEach((el) => el.classList.add('is-in'));
      pendingReveals.clear();
    } else {
      const io = new IntersectionObserver(
        (entries) => {
          entries.forEach((entry) => {
            if (entry.isIntersecting) revealEl(entry.target, io);
          });
        },
        { threshold: 0.01, rootMargin: '80px 0px 80px 0px' }
      );
      pendingReveals.forEach((el) => io.observe(el));

      const sweepReveals = () => {
        if (!pendingReveals.size) return;
        const limit = window.innerHeight + 80;
        pendingReveals.forEach((el) => {
          if (el.getBoundingClientRect().top <= limit) {
            revealEl(el, io);
          }
        });
      };

      window.addEventListener('scroll', sweepReveals, { passive: true });
      window.addEventListener('resize', sweepReveals, { passive: true });
      window.requestAnimationFrame(sweepReveals);
    }
  }

  /* 2. Duo-stage scroll progress (--duo-p: 0 -> 1) */
  const duo = document.querySelector('[data-duo]');
  const tryEl = document.getElementById('try');
  if (!duo || !tryEl) return;

  let rafId = 0;
  let crossedInteractive = false;

  const updateDuo = () => {
    rafId = 0;
    const isDesktop = window.innerWidth >= 992;
    if (!isDesktop || prefersReduced()) {
      duo.style.setProperty('--duo-p', '0');
      return;
    }
    const duoRect = duo.getBoundingClientRect();
    const span = Math.max(1, duoRect.height - window.innerHeight);
    const scrolled = Math.min(span, Math.max(0, -duoRect.top));
    const p = Math.min(1, Math.max(0, scrolled / (span * 0.72)));
    duo.style.setProperty('--duo-p', p.toFixed(4));

    if (p >= 0.35 && !crossedInteractive) {
      crossedInteractive = true;
      window.dispatchEvent(new CustomEvent('snipava:duo-interactive'));
    }
  };

  const schedule = () => {
    if (rafId) return;
    rafId = window.requestAnimationFrame(updateDuo);
  };

  window.addEventListener('scroll', schedule, { passive: true });
  window.addEventListener('resize', schedule, { passive: true });
  updateDuo();
})();
