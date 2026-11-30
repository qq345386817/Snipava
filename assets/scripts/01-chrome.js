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

  /* 3. Help page jump pills automatically open target FAQ <details> */
  document.querySelectorAll('[data-faq-jump]').forEach((link) => {
    link.addEventListener('click', () => {
      const target = document.getElementById(link.dataset.faqJump);
      if (target && target.tagName === 'DETAILS') {
        target.open = true;
      }
    });
  });

  if (window.location.hash && window.location.hash.startsWith('#q-')) {
    const target = document.getElementById(window.location.hash.slice(1));
    if (target && target.tagName === 'DETAILS') target.open = true;
  }
})();
