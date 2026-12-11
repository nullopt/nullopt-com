(() => {
  const tabs = document.querySelector('.tabs[hidden]');
  if (tabs) {
    const items = document.querySelectorAll('.item[data-entry]');
    tabs.hidden = false;
    tabs.addEventListener('click', (e) => {
      const btn = e.target.closest('button[data-f]');
      if (!btn) return;
      const f = btn.dataset.f;
      tabs.querySelectorAll('button[data-f]').forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
      items.forEach((it) => { it.hidden = f !== 'all' && it.dataset.entry !== f; });
    });
  }
  document.addEventListener('click', async (e) => {
    const btn = e.target.closest('[data-copy]');
    if (!btn) return;
    const code = btn.parentElement.querySelector('code');
    btn.dataset.label = btn.dataset.label || btn.textContent;
    let msg = 'Copied';
    try { await navigator.clipboard.writeText(code.textContent); } catch (_) { msg = 'Select and copy'; }
    btn.textContent = msg;
    clearTimeout(btn._t);
    btn._t = setTimeout(() => { btn.textContent = btn.dataset.label; }, 1200);
  });
})();
