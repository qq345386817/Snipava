/* Global Chrome interactions: header scroll state, dropdown menus, FAQ jump, back-to-top ring */
(() => {
  const prefersReduced = () =>
    window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* 1. Language & mobile <details> menus: outside click, Escape close + focus return */
  const menus = Array.from(document.querySelectorAll('.language, .mobile-menu'));
  const closeMenu = (menu, restoreFocus) => {
    if (!menu || !menu.open) return;
    menu.open = false;
    if (restoreFocus) {
      const summary = menu.querySelector('summary');
      if (summary) summary.focus();
    }
  };

  menus.forEach((menu) => {
    menu.addEventListener('toggle', () => {
      if (menu.open) {
        menus.forEach((other) => {
          if (other !== menu) closeMenu(other, false);
        });
      }
    });
    menu.querySelectorAll('a').forEach((link) => {
      link.addEventListener('click', () => closeMenu(menu, false));
    });
  });

  document.addEventListener('click', (event) => {
    menus.forEach((menu) => {
      if (menu.open && !menu.contains(event.target)) closeMenu(menu, false);
    });
  });

  document.addEventListener('keydown', (event) => {
    if (event.key !== 'Escape') return;
    menus.forEach((menu) => {
      if (menu.open) closeMenu(menu, true);
    });
  });

  /* 2. Floating pill header scroll state + back-to-top progress ring + section active highlight */
  const header = document.querySelector('[data-header]');
  const toTop = document.querySelector('[data-to-top]');
  const navSectionLinks = Array.from(document.querySelectorAll('[data-nav-section]'));
  const trackedSections = navSectionLinks
    .map((link) => ({
      link,
      el: document.querySelector(`[data-section="${link.dataset.navSection}"]`),
    }))
    .filter((item) => item.el);

  let rafPending = false;
  const updateChrome = () => {
    rafPending = false;
    const y = window.scrollY || window.pageYOffset || 0;
    if (header) {
      header.dataset.scrolled = y > 24 ? 'true' : 'false';
    }
    if (toTop) {
      const maxScroll = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
      const progress = Math.min(1, Math.max(0, y / maxScroll));
      toTop.style.setProperty('--scroll-p', progress.toFixed(4));
      const show = y > Math.min(window.innerHeight * 0.8, 560);
      if (show) {
        toTop.hidden = false;
        toTop.classList.add('is-visible');
      } else {
        toTop.classList.remove('is-visible');
        if (y < 40) toTop.hidden = true;
      }
    }
    if (trackedSections.length) {
      const probe = y + window.innerHeight * 0.34;
      let active = null;
      for (const item of trackedSections) {
        const top = item.el.getBoundingClientRect().top + y;
        if (top <= probe) active = item.link;
      }
      navSectionLinks.forEach((link) => {
        link.classList.toggle('is-active', link === active);
      });
    }
  };

  const onScroll = () => {
    if (rafPending) return;
    rafPending = true;
    window.requestAnimationFrame(updateChrome);
  };

  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll, { passive: true });
  updateChrome();

  if (toTop) {
    toTop.addEventListener('click', () => {
      window.scrollTo({ top: 0, behavior: prefersReduced() ? 'auto' : 'smooth' });
    });
  }

  /* 3. Help page FAQ smooth height accordion + jump pills */
  const faqItems = Array.from(document.querySelectorAll('.faq-item'));
  const faqAnimState = new WeakMap();

  const toggleFaqAnimated = (details, forceOpen) => {
    const currentlyOpen = details.open;
    const nextOpen = typeof forceOpen === 'boolean' ? forceOpen : !currentlyOpen;
    if (nextOpen === currentlyOpen) return;

    const prevCleanup = faqAnimState.get(details);
    if (prevCleanup) prevCleanup();

    if (prefersReduced()) {
      details.open = nextOpen;
      return;
    }

    const summary = details.querySelector('summary');
    if (!summary) {
      details.open = nextOpen;
      return;
    }

    const startH = details.getBoundingClientRect().height;
    let endH;
    if (nextOpen) {
      details.open = true;
      endH = details.getBoundingClientRect().height;
    } else {
      endH = summary.getBoundingClientRect().height +
        parseFloat(getComputedStyle(details).borderTopWidth || '0') +
        parseFloat(getComputedStyle(details).borderBottomWidth || '0');
    }

    details.style.height = `${startH}px`;
    details.style.overflow = 'hidden';
    void details.offsetHeight;
    details.style.transition = 'height 300ms var(--ease-decelerate)';
    details.style.height = `${endH}px`;

    let timer = 0;
    const finish = () => {
      if (timer) window.clearTimeout(timer);
      details.removeEventListener('transitionend', onEnd);
      if (!nextOpen) details.open = false;
      details.style.height = '';
      details.style.overflow = '';
      details.style.transition = '';
      faqAnimState.delete(details);
    };
    const onEnd = (ev) => {
      if (ev.target === details && ev.propertyName === 'height') finish();
    };
    details.addEventListener('transitionend', onEnd);
    timer = window.setTimeout(finish, 360);
    faqAnimState.set(details, finish);
  };

  faqItems.forEach((details) => {
    const summary = details.querySelector('summary');
    if (!summary) return;
    summary.addEventListener('click', (event) => {
      if (prefersReduced()) return;
      event.preventDefault();
      toggleFaqAnimated(details);
    });
  });

  document.querySelectorAll('[data-faq-jump]').forEach((link) => {
    link.addEventListener('click', () => {
      const target = document.getElementById(link.dataset.faqJump);
      if (target && target.tagName === 'DETAILS') {
        toggleFaqAnimated(target, true);
      }
    });
  });

  if (window.location.hash && window.location.hash.startsWith('#q-')) {
    const target = document.getElementById(window.location.hash.slice(1));
    if (target && target.tagName === 'DETAILS') target.open = true;
  }
})();
