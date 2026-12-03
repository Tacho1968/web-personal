// Filtros del archivo de publicaciones (año y línea). Sin JS se ven todas.
{
  const sel = document.getElementById('f-año');
  const chips = [...document.querySelectorAll('.chips button')];
  const grupos = [...document.querySelectorAll('.grupo')];
  const n = document.getElementById('n');
  let linea = '';
  const aplicar = () => {
    const año = sel.value;
    let total = 0;
    for (const g of grupos) {
      let vis = 0;
      for (const li of g.querySelectorAll('li[data-l]')) {
        const ok = (!linea || li.dataset.l.split(' ').includes(linea)) && (!año || g.dataset.y === año);
        li.hidden = !ok;
        if (ok) vis++;
      }
      g.hidden = vis === 0;
      total += vis;
    }
    n.textContent = total;
    chips.forEach(c => c.setAttribute('aria-pressed', String(c.dataset.l === linea)));
  };
  const desdeHash = () => {
    const h = location.hash.slice(1);
    linea = chips.some(c => c.dataset.l === h) ? h : '';
    aplicar();
  };
  chips.forEach(c => c.addEventListener('click', () => {
    linea = c.dataset.l;
    try { history.replaceState(null, '', linea ? '#' + linea : location.pathname); } catch (e) {}
    aplicar();
  }));
  sel.addEventListener('change', aplicar);
  window.addEventListener('hashchange', desdeHash);
  desdeHash();
}
