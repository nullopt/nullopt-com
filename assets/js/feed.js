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
  const rs = document.querySelector('section.rs[data-rs-switch]');
  if (rs) {
    const rows = rs.querySelectorAll('a.rs-row[data-rs]');
    rows.forEach((r) => {
      // rows stay <a role="button"> on purpose: without JS they remain plain links to the project page
      r.setAttribute('role', 'button');
      r.setAttribute('aria-controls', 'rs-feat-' + r.dataset.rs);
    });
    const show = (slug) => {
      rs.querySelectorAll('.rs-media').forEach((f) => {
        const on = f.id === 'rs-media-' + slug;
        if (!on) { f.classList.remove('is-on'); f.hidden = true; return; }
        f.hidden = false;
        requestAnimationFrame(() => requestAnimationFrame(() => { if (!f.hidden) f.classList.add('is-on'); }));
      });
      rs.querySelectorAll('.feat').forEach((f) => { f.hidden = f.id !== 'rs-feat-' + slug; });
      rows.forEach((r) => { r.hidden = r.dataset.rs === slug; });
      const feat = document.getElementById('rs-feat-' + slug);
      const link = feat && feat.querySelector('h3 a');
      if (link) link.focus();
    };
    const act = (e) => {
      const row = e.target.closest('a.rs-row[data-rs]');
      if (!row || !rs.contains(row)) return false;
      if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey || (e.type === 'click' && e.button !== 0)) return false;
      e.preventDefault();
      show(row.dataset.rs);
      return true;
    };
    rs.addEventListener('click', act);
    rs.addEventListener('keydown', (e) => {
      if (e.repeat && e.key === 'Enter' && e.target.closest('.feat')) { e.preventDefault(); return; }
      if (e.key === 'Enter' || e.key === ' ' || e.key === 'Spacebar') act(e);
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
