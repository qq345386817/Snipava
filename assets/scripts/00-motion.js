/* Zero-dependency motion primitives: Bézier easing solver, FLIP sliding pills, NumberFlow digits, smooth panel height */
(() => {
  const prefersReduced = () =>
    Boolean(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);

  /* Newton-Raphson + binary subdivision cubic-bezier solver (gre/bezier-easing algorithm) */
  const NEWTON_ITERATIONS = 4;
  const NEWTON_MIN_SLOPE = 0.001;
  const SUBDIVISION_PRECISION = 0.0000001;
  const SUBDIVISION_MAX_ITERATIONS = 10;
  const K_SPLINE_TABLE_SIZE = 11;
  const K_SAMPLE_STEP_SIZE = 1.0 / (K_SPLINE_TABLE_SIZE - 1.0);

  const calcA = (a1, a2) => 1.0 - 3.0 * a2 + 3.0 * a1;
  const calcB = (a1, a2) => 3.0 * a2 - 6.0 * a1;
  const calcC = (a1) => 3.0 * a1;
  const calcBezier = (t, a1, a2) => ((calcA(a1, a2) * t + calcB(a1, a2)) * t + calcC(a1)) * t;
  const getSlope = (t, a1, a2) => 3.0 * calcA(a1, a2) * t * t + 2.0 * calcB(a1, a2) * t + calcC(a1);

  const binarySubdivide = (x, a, b, mX1, mX2) => {
    let currentX;
    let currentT;
    let i = 0;
    do {
      currentT = a + (b - a) / 2.0;
      currentX = calcBezier(currentT, mX1, mX2) - x;
      if (currentX > 0.0) b = currentT;
      else a = currentT;
    } while (Math.abs(currentX) > SUBDIVISION_PRECISION && ++i < SUBDIVISION_MAX_ITERATIONS);
    return currentT;
  };

  const newtonRaphsonIterate = (x, guessT, mX1, mX2) => {
    for (let i = 0; i < NEWTON_ITERATIONS; ++i) {
      const slope = getSlope(guessT, mX1, mX2);
      if (slope === 0.0) return guessT;
      const currentX = calcBezier(guessT, mX1, mX2) - x;
      guessT -= currentX / slope;
    }
    return guessT;
  };

  const bezierEasing = (mX1, mY1, mX2, mY2) => {
    if (mX1 === mY1 && mX2 === mY2) return (x) => x;
    const sampleValues = new Float32Array(K_SPLINE_TABLE_SIZE);
    for (let i = 0; i < K_SPLINE_TABLE_SIZE; ++i) {
      sampleValues[i] = calcBezier(i * K_SAMPLE_STEP_SIZE, mX1, mX2);
    }
    const getTForX = (x) => {
      let intervalStart = 0.0;
      let currentSample = 1;
      const lastSample = K_SPLINE_TABLE_SIZE - 1;
      for (; currentSample !== lastSample && sampleValues[currentSample] <= x; ++currentSample) {
        intervalStart += K_SAMPLE_STEP_SIZE;
      }
      --currentSample;
      const dist = (x - sampleValues[currentSample]) / (sampleValues[currentSample + 1] - sampleValues[currentSample]);
      const guessForT = intervalStart + dist * K_SAMPLE_STEP_SIZE;
      const initialSlope = getSlope(guessForT, mX1, mX2);
      if (initialSlope >= NEWTON_MIN_SLOPE) return newtonRaphsonIterate(x, guessForT, mX1, mX2);
      if (initialSlope === 0.0) return guessForT;
      return binarySubdivide(x, intervalStart, intervalStart + K_SAMPLE_STEP_SIZE, mX1, mX2);
    };
    return (x) => {
      if (x <= 0) return 0;
      if (x >= 1) return 1;
      return calcBezier(getTForX(x), mY1, mY2);
    };
  };

  /* Motion FLIP sliding active-pill indicator (layoutId analogue) */
  const bindSlidingIndicator = (container, buttonSelector, isActiveFn) => {
    if (!container) return () => {};
    container.classList.add('has-sliding-pill');
    let pill = container.querySelector(':scope > .sliding-pill');
    if (!pill) {
      pill = document.createElement('span');
      pill.className = 'sliding-pill';
      pill.setAttribute('aria-hidden', 'true');
      container.insertBefore(pill, container.firstChild);
    }

    let initialized = false;
    const update = (immediate = false) => {
      const buttons = Array.from(container.querySelectorAll(buttonSelector));
      const active = buttons.find((btn) => isActiveFn(btn));
      if (!active) {
        pill.style.opacity = '0';
        return;
      }
      const cRect = container.getBoundingClientRect();
      const bRect = active.getBoundingClientRect();
      if (cRect.width === 0 || bRect.width === 0) return;

      const x = bRect.left - cRect.left + container.scrollLeft - container.clientLeft;
      const y = bRect.top - cRect.top + container.scrollTop - container.clientTop;
      const shouldSnap = immediate || !initialized || prefersReduced();

      if (shouldSnap) pill.classList.add('is-snap');
      pill.style.width = `${bRect.width}px`;
      pill.style.height = `${bRect.height}px`;
      pill.style.transform = `translate3d(${x}px, ${y}px, 0)`;
      pill.style.opacity = '1';

      if (shouldSnap) {
        void pill.offsetWidth;
        pill.classList.remove('is-snap');
        initialized = true;
      }
    };

    if ('ResizeObserver' in window) {
      const ro = new ResizeObserver(() => update(true));
      ro.observe(container);
      container.querySelectorAll(buttonSelector).forEach((btn) => ro.observe(btn));
    }
    window.addEventListener('resize', () => update(true), { passive: true });
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(() => update(true)).catch(() => {});
    }
    window.requestAnimationFrame(() => update(true));
    return update;
  };

  /* NumberFlow-style per-digit rolling counter with tabular-nums stability */
  const numberFlowState = new WeakMap();

  const updateNumberFlow = (el, nextText) => {
    if (!el) return;
    const text = String(nextText ?? '');
    const prevText = numberFlowState.get(el);
    if (prevText === text) return;
    numberFlowState.set(el, text);

    el.setAttribute('aria-label', text);

    if (prefersReduced() || prevText === undefined || !text.length) {
      const host = document.createElement('span');
      host.className = 'nf-wrap';
      host.setAttribute('aria-hidden', 'true');
      for (let i = 0; i < text.length; i += 1) {
        const ch = text[i];
        const span = document.createElement('span');
        span.className = /\d/.test(ch) ? 'nf-digit-static' : 'nf-static';
        span.textContent = ch;
        host.appendChild(span);
      }
      el.replaceChildren(host);
      return;
    }

    const prevDigits = Array.from(prevText).filter((ch) => /\d/.test(ch));
    const nextDigits = Array.from(text).filter((ch) => /\d/.test(ch));
    const prevNum = parseFloat(prevDigits.join('')) || 0;
    const nextNum = parseFloat(nextDigits.join('')) || 0;
    const dir = nextNum >= prevNum ? 1 : -1;

    const host = document.createElement('span');
    host.className = 'nf-wrap';
    host.setAttribute('aria-hidden', 'true');

    // Align digits from the right so tens/ones roll naturally
    const lenDiff = nextDigits.length - prevDigits.length;
    let dIdx = 0;

    for (let i = 0; i < text.length; i += 1) {
      const ch = text[i];
      if (!/\d/.test(ch)) {
        const s = document.createElement('span');
        s.className = 'nf-static';
        s.textContent = ch;
        host.appendChild(s);
        continue;
      }

      const prevCh = prevDigits[dIdx - lenDiff];
      dIdx += 1;

      if (prevCh === ch) {
        const s = document.createElement('span');
        s.className = 'nf-digit-static';
        s.textContent = ch;
        host.appendChild(s);
      } else {
        const slot = document.createElement('span');
        slot.className = 'nf-digit';
        slot.dataset.dir = dir > 0 ? 'up' : 'down';

        if (prevCh !== undefined) {
          const outSpan = document.createElement('span');
          outSpan.className = 'nf-char nf-out';
          outSpan.textContent = prevCh;
          slot.appendChild(outSpan);
        }

        const inSpan = document.createElement('span');
        inSpan.className = 'nf-char nf-in';
        inSpan.textContent = ch;
        slot.appendChild(inSpan);

        host.appendChild(slot);
      }
    }

    el.replaceChildren(host);
    window.requestAnimationFrame(() => {
      host.querySelectorAll('.nf-digit').forEach((slot) => slot.classList.add('is-rolling'));
    });
  };

  /* Smooth container height transition (Motion layout height analogue) */
  const heightTimers = new WeakMap();

  const animatePanelHeight = (wrapper, mutateDomFn) => {
    if (!wrapper) {
      mutateDomFn();
      return;
    }
    const existing = heightTimers.get(wrapper);
    if (existing) {
      window.clearTimeout(existing);
      heightTimers.delete(wrapper);
    }

    if (prefersReduced()) {
      mutateDomFn();
      wrapper.style.height = '';
      wrapper.style.overflow = '';
      wrapper.style.transition = '';
      return;
    }

    const startH = wrapper.getBoundingClientRect().height;
    wrapper.style.height = '';
    wrapper.style.transition = 'none';
    mutateDomFn();
    const endH = wrapper.getBoundingClientRect().height;

    if (Math.abs(endH - startH) <= 2) {
      wrapper.style.transition = '';
      return;
    }

    wrapper.style.height = `${startH}px`;
    wrapper.style.overflow = 'hidden';
    void wrapper.offsetHeight;
    wrapper.style.transition = 'height 280ms var(--ease-decelerate)';
    wrapper.style.height = `${endH}px`;

    const cleanup = () => {
      wrapper.style.height = '';
      wrapper.style.overflow = '';
      wrapper.style.transition = '';
      wrapper.removeEventListener('transitionend', onEnd);
      const t = heightTimers.get(wrapper);
      if (t) {
        window.clearTimeout(t);
        heightTimers.delete(wrapper);
      }
    };
    const onEnd = (ev) => {
      if (ev.target === wrapper && ev.propertyName === 'height') cleanup();
    };
    wrapper.addEventListener('transitionend', onEnd);
    heightTimers.set(wrapper, window.setTimeout(cleanup, 340));
  };

  window.SnipavaMotion = {
    prefersReduced,
    bezierEasing,
    easeDecelerate: bezierEasing(0.16, 1, 0.3, 1),
    easeSnappy: bezierEasing(0.22, 1, 0.36, 1),
    easeDisplace: bezierEasing(0.2, 0, 0, 1),
    bindSlidingIndicator,
    updateNumberFlow,
    animatePanelHeight,
  };
})();
