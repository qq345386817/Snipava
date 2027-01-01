/* Scroll choreography: --duo-p sticky stage progress + bulletproof IntersectionObserver reveals */
(() => {
  const prefersReduced = () =>
    window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* 0. Progressive React Bits-inspired BlurText hero entrance (RTL & CJK safe) */
  const heroTitle = document.querySelector('.hero-title');
  if (heroTitle && !prefersReduced()) {
    const lang = (document.documentElement.lang || 'en').toLowerCase();
    const isCjkNoSpace = lang.startsWith('zh') || lang.startsWith('ja');
    let wordIndex = 0;

    Array.from(heroTitle.querySelectorAll(':scope > span')).forEach((line) => {
      const text = (line.textContent || '').trim();
      if (!text) return;
      line.setAttribute('aria-label', text);

      let tokens;
      let joinWithSpace = true;
      if (isCjkNoSpace && typeof Intl !== 'undefined' && Intl.Segmenter) {
        const seg = new Intl.Segmenter(lang, { granularity: 'word' });
        const raw = Array.from(seg.segment(text), (s) => s.segment).filter((s) => s.length > 0);
        // Merge tiny punctuation/particle tokens to keep stagger crisp (< ~8 words)
        tokens = [];
        const maxTokens = 8;
        const step = Math.max(1, Math.ceil(raw.length / maxTokens));
        for (let i = 0; i < raw.length; i += step) {
          tokens.push(raw.slice(i, i + step).join(''));
        }
        joinWithSpace = false;
      } else {
        // Strictly preserve whole words for Arabic RTL ligatures, Hindi conjuncts, Latin, Cyrillic, Korean
        tokens = text.split(/\s+/);
        joinWithSpace = true;
      }

      const frag = document.createDocumentFragment();
      tokens.forEach((tok, idx) => {
        const span = document.createElement('span');
        span.className = 'rb-word';
        span.setAttribute('aria-hidden', 'true');
        span.style.setProperty('--w-i', String(wordIndex));
        span.textContent = tok;
        frag.appendChild(span);
        if (joinWithSpace && idx < tokens.length - 1) {
          frag.appendChild(document.createTextNode(' '));
        }
        wordIndex += 1;
      });
      line.replaceChildren(frag);
    });

    window.requestAnimationFrame(() => {
      window.requestAnimationFrame(() => heroTitle.classList.add('is-ready'));
    });
  } else if (heroTitle) {
    heroTitle.classList.add('is-ready');
  }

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
