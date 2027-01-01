/* 3-Mode Pure Vanilla JS Interactive Product Sandbox (OCR, Privacy Review, Stitch) */
(() => {
  const sandbox = document.querySelector('[data-sandbox]');
  const dataEl = document.getElementById('snipava-demo-data');
  if (!sandbox || !dataEl) return;

  let copy;
  try {
    copy = JSON.parse(dataEl.textContent || '{}');
  } catch {
    return;
  }

  const prefersReduced = () =>
    window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const motion = window.SnipavaMotion || null;
  const setNumFlow = (el, text) => {
    if (!el) return;
    if (motion) motion.updateNumberFlow(el, text);
    else el.textContent = text;
  };

  const sandboxBody = sandbox.querySelector('.sandbox-body');
  const sandboxTablist = sandbox.querySelector('.sandbox-tabs');
  const tryDone = document.querySelector('[data-try-done]');
  const trySteps = Array.from(document.querySelectorAll('[data-try-step]'));
  const modeTabs = Array.from(sandbox.querySelectorAll('[data-demo-tab]'));
  const modePanels = Array.from(sandbox.querySelectorAll('[data-demo-panel]'));

  const updateModePill = motion && sandboxTablist
    ? motion.bindSlidingIndicator(sandboxTablist, '[data-demo-tab]', (t) => t.getAttribute('aria-selected') === 'true')
    : () => {};

  let autoTimer = null;
  let currentMode = 'ocr';

  const markInteractive = () => {
    if (sandbox.dataset.demoState === 'interactive') return;
    sandbox.dataset.demoState = 'interactive';
    if (autoTimer) {
      window.clearInterval(autoTimer);
      autoTimer = null;
    }
  };

  const markCompleted = () => {
    if (tryDone) tryDone.hidden = false;
  };

  const switchMode = (mode, fromUser, focusTab) => {
    const changed = currentMode !== mode;
    currentMode = mode;
    sandbox.dataset.demoMode = mode;
    if (fromUser) markInteractive();

    const applySwitch = () => {
      modeTabs.forEach((tab) => {
        const selected = tab.dataset.demoTab === mode;
        tab.setAttribute('aria-selected', selected ? 'true' : 'false');
        tab.tabIndex = selected ? 0 : -1;
        if (selected && focusTab) tab.focus({ preventScroll: true });
      });

      modePanels.forEach((panel) => {
        panel.hidden = panel.dataset.demoPanel !== mode;
      });

      trySteps.forEach((step) => {
        const selected = step.dataset.tryStep === mode;
        step.classList.toggle('is-active', selected);
        step.setAttribute('aria-pressed', String(selected));
      });
    };

    if (changed && fromUser && motion) motion.animatePanelHeight(sandboxBody, applySwitch);
    else applySwitch();
    updateModePill(!fromUser);
  };

  modeTabs.forEach((tab, index) => {
    tab.addEventListener('click', () => switchMode(tab.dataset.demoTab, true, false));
    tab.addEventListener('keydown', (event) => {
      const isRtl = document.documentElement.dir === 'rtl';
      let next = null;
      if (event.key === 'ArrowRight') next = (index + (isRtl ? -1 : 1) + modeTabs.length) % modeTabs.length;
      else if (event.key === 'ArrowLeft') next = (index + (isRtl ? 1 : -1) + modeTabs.length) % modeTabs.length;
      else if (event.key === 'Home') next = 0;
      else if (event.key === 'End') next = modeTabs.length - 1;
      if (next !== null) {
        event.preventDefault();
        switchMode(modeTabs[next].dataset.demoTab, true, true);
      }
    });
  });

  trySteps.forEach((step) => {
    step.addEventListener('click', () => {
      switchMode(step.dataset.tryStep, true, true);
      if (window.matchMedia('(max-width: 62rem)').matches) {
        sandbox.scrollIntoView({ block: 'start', behavior: prefersReduced() ? 'instant' : 'smooth' });
      }
    });
  });

  window.addEventListener('snipava:duo-interactive', markInteractive);

  /* ============================================================
     MODE 1: Live OCR Selection + Format Toggle + Copy
     ============================================================ */
  const ocrCanvas = sandbox.querySelector('[data-ocr-canvas]');
  const ocrSel = sandbox.querySelector('[data-ocr-sel]');
  const ocrDim = sandbox.querySelector('[data-ocr-dim]');
  const ocrBeam = sandbox.querySelector('[data-ocr-beam]');
  const ocrSampleBtn = sandbox.querySelector('[data-ocr-sample]');
  const ocrOutput = sandbox.querySelector('[data-ocr-output]');
  const ocrStatus = sandbox.querySelector('[data-ocr-status]');
  const ocrCopyBtn = sandbox.querySelector('[data-ocr-copy]');
  const ocrCopyLabel = sandbox.querySelector('[data-ocr-copy-label]');
  const formatGroup = sandbox.querySelector('.seg-mini');
  const formatBtns = Array.from(sandbox.querySelectorAll('[data-ocr-format]'));
  const ocrLineEls = Array.from(sandbox.querySelectorAll('[data-ocr-line]'));
  const updateFormatPill = motion && formatGroup
    ? motion.bindSlidingIndicator(formatGroup, '[data-ocr-format]', (b) => b.classList.contains('is-active'))
    : () => {};

  let ocrFormat = 'keep';
  let selectedIndices = [1, 2, 3, 4];

  const formatLines = (indices) => {
    const lines = indices
      .map((idx) => (copy.ocrLines && copy.ocrLines[idx]) || '')
      .filter(Boolean);
    if (ocrFormat === 'merge') return lines.join(' ');
    return lines.join('\n');
  };

  const renderOcrText = (indices) => {
    selectedIndices = indices;
    ocrLineEls.forEach((el) => {
      const idx = Number(el.dataset.ocrLine);
      el.classList.toggle('is-hit', selectedIndices.includes(idx));
    });
    if (ocrOutput) {
      ocrOutput.value = formatLines(selectedIndices);
      if (ocrCopyBtn) ocrCopyBtn.disabled = !ocrOutput.value.trim();
    }
  };

  const triggerScanBeam = () => {
    if (!ocrBeam || prefersReduced()) return;
    ocrBeam.hidden = false;
    ocrBeam.classList.remove('is-scanning');
    void ocrBeam.offsetWidth;
    ocrBeam.classList.add('is-scanning');
    window.setTimeout(() => {
      ocrBeam.classList.remove('is-scanning');
      ocrBeam.hidden = true;
    }, 310);
  };

  const setSelectionBox = (left, top, width, height) => {
    if (!ocrSel) return;
    ocrSel.hidden = false;
    ocrSel.style.left = `${Math.round(left)}px`;
    ocrSel.style.top = `${Math.round(top)}px`;
    ocrSel.style.width = `${Math.round(width)}px`;
    ocrSel.style.height = `${Math.round(height)}px`;
    if (ocrDim) {
      setNumFlow(ocrDim, `${Math.round(width)} × ${Math.round(height)}`);
    }
  };

  const selectPresetIndices = (indices, runBeam) => {
    if (!ocrCanvas) return;
    const canvasRect = ocrCanvas.getBoundingClientRect();
    const targets = ocrLineEls.filter((el) => indices.includes(Number(el.dataset.ocrLine)));
    if (targets.length && canvasRect.width > 0) {
      let minL = Infinity;
      let minT = Infinity;
      let maxR = -Infinity;
      let maxB = -Infinity;
      targets.forEach((el) => {
        const r = el.getBoundingClientRect();
        minL = Math.min(minL, r.left - canvasRect.left);
        minT = Math.min(minT, r.top - canvasRect.top);
        maxR = Math.max(maxR, r.right - canvasRect.left);
        maxB = Math.max(maxB, r.bottom - canvasRect.top);
      });
      const pad = 8;
      const left = Math.max(6, minL - pad);
      const top = Math.max(6, minT - pad);
      const width = Math.min(canvasRect.width - left - 6, maxR - minL + pad * 2);
      const height = Math.min(canvasRect.height - top - 6, maxB - minT + pad * 2);
      setSelectionBox(left, top, Math.max(40, width), Math.max(28, height));
    }
    if (runBeam) triggerScanBeam();
    renderOcrText(indices);
  };

  let dragging = false;
  let startX = 0;
  let startY = 0;

  if (ocrCanvas) {
    ocrCanvas.addEventListener('pointerdown', (event) => {
      if (event.button && event.button !== 0) return;
      markInteractive();
      const rect = ocrCanvas.getBoundingClientRect();
      startX = Math.min(rect.width, Math.max(0, event.clientX - rect.left));
      startY = Math.min(rect.height, Math.max(0, event.clientY - rect.top));
      dragging = true;
      if (ocrCanvas.setPointerCapture) {
        try { ocrCanvas.setPointerCapture(event.pointerId); } catch {}
      }
      setSelectionBox(startX, startY, 4, 4);
    });

    ocrCanvas.addEventListener('pointermove', (event) => {
      if (!dragging) return;
      const rect = ocrCanvas.getBoundingClientRect();
      const curX = Math.min(rect.width, Math.max(0, event.clientX - rect.left));
      const curY = Math.min(rect.height, Math.max(0, event.clientY - rect.top));
      const left = Math.min(startX, curX);
      const top = Math.min(startY, curY);
      const width = Math.abs(curX - startX);
      const height = Math.abs(curY - startY);
      setSelectionBox(left, top, width, height);
    });

    const finishDrag = (event) => {
      if (!dragging) return;
      dragging = false;
      const rect = ocrCanvas.getBoundingClientRect();
      const curX = Math.min(rect.width, Math.max(0, event.clientX - rect.left));
      const curY = Math.min(rect.height, Math.max(0, event.clientY - rect.top));
      const left = Math.min(startX, curX);
      const top = Math.min(startY, curY);
      const width = Math.abs(curX - startX);
      const height = Math.abs(curY - startY);

      const box = { left: rect.left + left, top: rect.top + top,
        right: rect.left + left + width, bottom: rect.top + top + height };
      const hits = ocrLineEls.filter((el) => {
        const range = document.createRange();
        range.selectNodeContents(el);
        return Array.from(range.getClientRects()).some((r) =>
          r.right >= box.left && r.left <= box.right && r.bottom >= box.top && r.top <= box.bottom
        );
      }).map((el) => Number(el.dataset.ocrLine));

      triggerScanBeam();
      renderOcrText(hits);
      if (ocrStatus) {
        ocrStatus.classList.remove('is-ok');
        ocrStatus.textContent = hits.length ? copy.ocrReady : copy.ocrEmpty;
      }
      if (hits.length) markCompleted();
    };

    ocrCanvas.addEventListener('pointerup', finishDrag);
    ocrCanvas.addEventListener('pointercancel', () => { dragging = false; });

    ocrCanvas.addEventListener('keydown', (event) => {
      if (event.key === 'Enter' || event.key === ' ') {
        event.preventDefault();
        markInteractive();
        selectPresetIndices([1, 2, 3, 4, 5], true);
        markCompleted();
      }
    });
  }

  if (ocrSampleBtn) {
    ocrSampleBtn.addEventListener('click', () => {
      markInteractive();
      selectPresetIndices([1, 2, 3, 4, 5], true);
      if (ocrStatus) {
        ocrStatus.classList.remove('is-ok');
        ocrStatus.textContent = copy.ocrReady || '';
      }
      markCompleted();
    });
  }

  formatBtns.forEach((btn) => {
    btn.addEventListener('click', () => {
      markInteractive();
      ocrFormat = btn.dataset.ocrFormat || 'keep';
      formatBtns.forEach((b) => {
        const active = b === btn;
        b.classList.toggle('is-active', active);
        b.setAttribute('aria-pressed', active ? 'true' : 'false');
      });
      updateFormatPill(false);
      renderOcrText(selectedIndices);
      if (selectedIndices.length) markCompleted();
    });
  });

  if (ocrCopyBtn && ocrOutput) {
    ocrOutput.addEventListener('input', () => {
      ocrCopyBtn.disabled = !ocrOutput.value.trim();
    });
    ocrCopyBtn.addEventListener('click', async () => {
      markInteractive();
      const text = ocrOutput.value.trim();
      if (!text) return;
      try {
        if (navigator.clipboard && navigator.clipboard.writeText) {
          await navigator.clipboard.writeText(text);
        } else {
          ocrOutput.select();
          if (!document.execCommand('copy')) throw new Error('Copy unavailable');
        }
      } catch {
        ocrOutput.focus();
        ocrOutput.select();
        if (ocrCopyLabel) ocrCopyLabel.textContent = copy.ocrCopy;
        if (ocrStatus) {
          ocrStatus.textContent = copy.ocrCopyBlocked;
          ocrStatus.classList.remove('is-ok');
        }
        return;
      }
      if (ocrStatus) {
        ocrStatus.textContent = copy.ocrCopied || 'Copied';
        ocrStatus.classList.add('is-ok');
      }
      const prevWidth = ocrCopyBtn.getBoundingClientRect().width;
      if (prevWidth > 0) ocrCopyBtn.style.minInlineSize = `${Math.ceil(prevWidth)}px`;
      ocrCopyBtn.dataset.state = 'copied';
      if (ocrCopyLabel) {
        ocrCopyLabel.textContent = copy.ocrCopied || 'Copied';
        window.setTimeout(() => {
          ocrCopyLabel.textContent = copy.ocrCopy || 'Copy';
          ocrCopyBtn.dataset.state = 'idle';
          ocrCopyBtn.style.minInlineSize = '';
        }, 1800);
      }
      markCompleted();
    });
  }

  /* ============================================================
     MODE 2: Live Privacy Check & Solid Opaque Redaction
     ============================================================ */
  const redactScanBtn = sandbox.querySelector('[data-redact-scan]');
  const redactAllBtn = sandbox.querySelector('[data-redact-all]');
  const redactApplyBtn = sandbox.querySelector('[data-redact-apply]');
  const redactResetBtn = sandbox.querySelector('[data-redact-reset]');
  const redactList = sandbox.querySelector('[data-redact-list]');
  const redactStatus = sandbox.querySelector('[data-redact-status]');
  const redactProgressRow = sandbox.querySelector('.redact-progress-row');
  const redactRing = sandbox.querySelector('[data-redact-ring]');
  const redactMeter = sandbox.querySelector('[data-redact-meter]');
  const redactBar = sandbox.querySelector('[data-redact-bar]');
  const RING_CIRCUMFERENCE = 56.55;
  const candEls = Object.fromEntries(
    Array.from(sandbox.querySelectorAll('[data-cand]')).map((el) => [el.dataset.cand, el])
  );
  const candRowEls = Object.fromEntries(
    Array.from(sandbox.querySelectorAll('[data-cand-row]')).map((el) => [el.dataset.candRow, el])
  );
  const candLabelEls = Object.fromEntries(
    Array.from(sandbox.querySelectorAll('[data-cand-label]')).map((el) => [el.dataset.candLabel, el])
  );

  const candKeys = ['face', 'email', 'phone'];
  const decisions = { face: 'idle', email: 'idle', phone: 'idle' };

  const syncRedactUI = (verified = false) => {
    candKeys.forEach((key) => {
      const state = decisions[key];
      if (candEls[key]) candEls[key].dataset.state = state;
      if (candRowEls[key]) candRowEls[key].dataset.decision = state;
      if (candLabelEls[key]) {
        if (state === 'covered') candLabelEls[key].textContent = copy.redactCovered || '';
        else if (state === 'ignored') candLabelEls[key].textContent = copy.redactIgnored || '';
        else candLabelEls[key].textContent = copy.redactUnreviewed || '';
      }
    });
    const reviewedCount = candKeys.filter((key) => decisions[key] === 'covered' || decisions[key] === 'ignored').length;
    const totalCount = candKeys.length;
    const pct = totalCount ? Math.round((reviewedCount / totalCount) * 100) : 0;
    if (redactRing) {
      redactRing.style.strokeDashoffset = (RING_CIRCUMFERENCE * (1 - pct / 100)).toFixed(2);
    }
    if (redactBar) {
      redactBar.style.inlineSize = `${verified ? 100 : pct}%`;
    }
    if (redactMeter) {
      setNumFlow(redactMeter, `${reviewedCount}/${totalCount} · ${verified ? 100 : pct}%`);
    }
    if (redactProgressRow) {
      redactProgressRow.classList.toggle('is-verified', Boolean(verified));
    }
    const hasCovered = candKeys.some((key) => decisions[key] === 'covered');
    const isScanned = candKeys.some((key) => decisions[key] !== 'idle');
    if (redactApplyBtn) redactApplyBtn.disabled = !hasCovered;
    if (redactAllBtn) redactAllBtn.hidden = !isScanned;
  };

  if (redactScanBtn) {
    redactScanBtn.addEventListener('click', () => {
      markInteractive();
      const apply = () => {
        candKeys.forEach((key) => {
          if (decisions[key] === 'idle') decisions[key] = 'unreviewed';
        });
        if (redactList) redactList.hidden = false;
        if (redactStatus) redactStatus.hidden = true;
        syncRedactUI(false);
      };
      if (motion) motion.animatePanelHeight(sandboxBody, apply);
      else apply();
    });
  }

  if (redactAllBtn) {
    redactAllBtn.addEventListener('click', () => {
      markInteractive();
      candKeys.forEach((key) => { decisions[key] = 'covered'; });
      if (redactList) redactList.hidden = false;
      if (redactStatus) redactStatus.hidden = true;
      syncRedactUI(false);
    });
  }

  sandbox.querySelectorAll('[data-cand-action]').forEach((btn) => {
    btn.addEventListener('click', () => {
      markInteractive();
      const target = btn.dataset.candTarget;
      const action = btn.dataset.candAction;
      if (!target || !(target in decisions)) return;
      decisions[target] = action === 'cover' ? 'covered' : 'ignored';
      if (redactStatus) redactStatus.hidden = true;
      syncRedactUI(false);
    });
  });

  if (redactApplyBtn) {
    redactApplyBtn.addEventListener('click', () => {
      markInteractive();
      const apply = () => {
        candKeys.forEach((key) => {
          if (decisions[key] === 'ignored' && candEls[key]) {
            candEls[key].dataset.state = 'idle';
          }
        });
        if (redactStatus) {
          redactStatus.textContent = copy.redactApplied || '';
          redactStatus.hidden = false;
        }
        syncRedactUI(true);
      };
      if (motion) motion.animatePanelHeight(sandboxBody, apply);
      else apply();
      markCompleted();
    });
  }

  if (redactResetBtn) {
    redactResetBtn.addEventListener('click', () => {
      markInteractive();
      const apply = () => {
        candKeys.forEach((key) => { decisions[key] = 'idle'; });
        if (redactList) redactList.hidden = true;
        if (redactStatus) redactStatus.hidden = true;
        syncRedactUI(false);
      };
      if (motion) motion.animatePanelHeight(sandboxBody, apply);
      else apply();
    });
  }

  /* ============================================================
     MODE 3: Multi-Image Stitch Reorder + Overlap Slider
     ============================================================ */
  const stitchSwapBtn = sandbox.querySelector('[data-stitch-swap]');
  const stitchRange = sandbox.querySelector('[data-stitch-range]');
  const stitchPct = sandbox.querySelector('[data-stitch-pct]');
  const stitchCanvas = sandbox.querySelector('[data-stitch-canvas]');
  const stitchStack = sandbox.querySelector('[data-stitch-stack]');
  const stitchReadout = sandbox.querySelector('[data-stitch-readout]');

  const updateStitch = (fromUser) => {
    if (!stitchRange || !stitchCanvas) return;
    const pct = Number(stitchRange.value || 0);
    stitchCanvas.style.setProperty('--seam', String(pct));
    if (stitchPct) setNumFlow(stitchPct, `${pct}%`);
    const combinedPx = Math.round(1800 - pct * 9);
    if (stitchReadout) {
      setNumFlow(stitchReadout, `${copy.stitchHeightLabel || 'Height'}: ${combinedPx} px`);
    }
    if (fromUser) {
      markInteractive();
      markCompleted();
    }
  };

  if (stitchRange) {
    stitchRange.addEventListener('input', () => updateStitch(true));
    updateStitch(false);
  }

  let stitchAnimating = false;
  const swapSlicesFlip = () => {
    if (!stitchStack || stitchAnimating) return;
    const slices = Array.from(stitchStack.querySelectorAll('.stitch-slice'));
    const seam = stitchStack.querySelector('.stitch-seam-line');
    if (slices.length !== 2 || !seam) return;

    const commit = () => {
      stitchStack.appendChild(slices[1]);
      stitchStack.appendChild(seam);
      stitchStack.appendChild(slices[0]);
    };

    if (prefersReduced()) {
      commit();
      markCompleted();
      return;
    }

    stitchAnimating = true;
    const firstTop = slices[0].getBoundingClientRect().top;
    const secondTop = slices[1].getBoundingClientRect().top;
    const dist = secondTop - firstTop;
    slices[0].style.transform = `translate3d(0, ${dist}px, 0)`;
    slices[1].style.transform = `translate3d(0, ${-dist}px, 0)`;
    window.setTimeout(() => {
      slices[0].style.transition = 'none';
      slices[1].style.transition = 'none';
      slices[0].style.transform = '';
      slices[1].style.transform = '';
      commit();
      void stitchStack.offsetHeight;
      slices[0].style.transition = '';
      slices[1].style.transition = '';
      stitchAnimating = false;
      markCompleted();
    }, 240);
  };

  if (stitchSwapBtn && stitchStack) {
    stitchSwapBtn.addEventListener('click', () => {
      markInteractive();
      swapSlicesFlip();
    });
  }

  /* dnd-kit-style pointer drag-reorder with live sibling pre-displacement */
  if (stitchStack) {
    let dragState = null;

    const onPointerMove = (event) => {
      if (!dragState || event.pointerId !== dragState.pointerId) return;
      const dy = event.clientY - dragState.startY;
      dragState.dragged.style.transform = `translate3d(0, ${dy}px, 0) scale(1.025)`;

      const threshold = Math.max(24, dragState.dist * 0.42);
      const shouldSwap = dragState.index === 0 ? dy > threshold : dy < -threshold;
      if (shouldSwap !== dragState.willSwap) {
        dragState.willSwap = shouldSwap;
        const shift = dragState.index === 0 ? -dragState.dist : dragState.dist;
        dragState.sibling.style.transform = shouldSwap ? `translate3d(0, ${shift}px, 0)` : '';
      }
    };

    const finishDrag = (event) => {
      if (!dragState || (event && event.pointerId !== dragState.pointerId)) return;
      const { dragged, sibling, index, dist, willSwap, seam } = dragState;
      dragState = null;
      window.removeEventListener('pointermove', onPointerMove);
      window.removeEventListener('pointerup', finishDrag);
      window.removeEventListener('pointercancel', finishDrag);

      dragged.classList.remove('is-dragging');
      dragged.style.transition = 'transform 200ms var(--ease-decelerate)';
      const settleY = willSwap ? (index === 0 ? dist : -dist) : 0;
      dragged.style.transform = settleY ? `translate3d(0, ${settleY}px, 0)` : '';

      window.setTimeout(() => {
        dragged.style.transition = 'none';
        sibling.style.transition = 'none';
        dragged.style.transform = '';
        sibling.style.transform = '';
        if (willSwap && seam) {
          const newFirst = index === 0 ? sibling : dragged;
          const newSecond = index === 0 ? dragged : sibling;
          stitchStack.appendChild(newFirst);
          stitchStack.appendChild(seam);
          stitchStack.appendChild(newSecond);
          markCompleted();
        }
        void stitchStack.offsetHeight;
        dragged.style.transition = '';
        sibling.style.transition = '';
      }, willSwap ? 210 : 180);
    };

    stitchStack.addEventListener('pointerdown', (event) => {
      if (event.button && event.button !== 0) return;
      const card = event.target.closest('.stitch-slice');
      if (!card || stitchAnimating) return;
      const slices = Array.from(stitchStack.querySelectorAll('.stitch-slice'));
      const seam = stitchStack.querySelector('.stitch-seam-line');
      if (slices.length !== 2) return;
      const index = slices.indexOf(card);
      if (index === -1) return;

      markInteractive();
      const sibling = slices[1 - index];
      const dist = Math.abs(slices[1].getBoundingClientRect().top - slices[0].getBoundingClientRect().top);
      dragState = {
        pointerId: event.pointerId,
        startY: event.clientY,
        dragged: card,
        sibling,
        seam,
        index,
        dist,
        willSwap: false,
      };
      card.classList.add('is-dragging');
      if (card.setPointerCapture) {
        try { card.setPointerCapture(event.pointerId); } catch {}
      }
      window.addEventListener('pointermove', onPointerMove);
      window.addEventListener('pointerup', finishDrag);
      window.addEventListener('pointercancel', finishDrag);
    });

    stitchStack.addEventListener('keydown', (event) => {
      const card = event.target.closest('.stitch-slice');
      if (!card) return;
      if (event.key === 'ArrowUp' || event.key === 'ArrowDown' || event.key === ' ' || event.key === 'Enter') {
        event.preventDefault();
        markInteractive();
        swapSlicesFlip();
      }
    });
  }

  /* ============================================================
     Hero Initial Preview & Gentle Autoplay Micro-Loop
     ============================================================ */
  const presets = [
    [1, 2, 3, 4],
    [3, 4, 5],
  ];
  let presetIndex = 0;

  window.requestAnimationFrame(() => {
    selectPresetIndices(presets[0], false);
    if (prefersReduced()) {
      markInteractive();
      return;
    }
    autoTimer = window.setInterval(() => {
      if (sandbox.dataset.demoState !== 'autoplay' || currentMode !== 'ocr') return;
      presetIndex = (presetIndex + 1) % presets.length;
      selectPresetIndices(presets[presetIndex], true);
    }, 4500);
  });
})();
