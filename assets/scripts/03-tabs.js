/* Accessible ARIA tab controller with Motion FLIP sliding pill for Platform Comparison (#platforms) */
(() => {
  const motion = window.SnipavaMotion;

  document.querySelectorAll('[data-tabs]').forEach((root) => {
    const tablist = root.querySelector('[role="tablist"]');
    const tabs = Array.from(root.querySelectorAll('[role="tab"]'));
    const panels = Array.from(root.querySelectorAll('[role="tabpanel"]'));
    if (!tabs.length || !panels.length) return;

    const updatePill = motion && tablist
      ? motion.bindSlidingIndicator(tablist, '[role="tab"]', (t) => t.getAttribute('aria-selected') === 'true')
      : () => {};

    const activate = (name, focusTab, immediate = false) => {
      tabs.forEach((tab) => {
        const selected = tab.dataset.tab === name;
        tab.setAttribute('aria-selected', selected ? 'true' : 'false');
        tab.tabIndex = selected ? 0 : -1;
        if (selected && focusTab) tab.focus();
      });
      panels.forEach((panel) => {
        panel.hidden = panel.dataset.panel !== name;
      });
      updatePill(immediate);
    };

    tabs.forEach((tab, index) => {
      tab.addEventListener('click', () => activate(tab.dataset.tab, false));
      tab.addEventListener('keydown', (event) => {
        const isRtl = document.documentElement.dir === 'rtl';
        let nextIndex = null;
        if (event.key === 'ArrowRight') {
          nextIndex = (index + (isRtl ? -1 : 1) + tabs.length) % tabs.length;
        } else if (event.key === 'ArrowLeft') {
          nextIndex = (index + (isRtl ? 1 : -1) + tabs.length) % tabs.length;
        } else if (event.key === 'Home') {
          nextIndex = 0;
        } else if (event.key === 'End') {
          nextIndex = tabs.length - 1;
        }
        if (nextIndex !== null) {
          event.preventDefault();
          activate(tabs[nextIndex].dataset.tab, true);
        }
      });
    });

    const initial = tabs.find((tab) => tab.getAttribute('aria-selected') === 'true') || tabs[0];
    activate(initial.dataset.tab, false, true);
  });
})();
