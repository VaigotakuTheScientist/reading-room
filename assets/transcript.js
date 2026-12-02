(() => {
  const article = document.getElementById('transcript-text');
  if (!article) return;
  const query = document.getElementById('transcript-query');
  const next = document.getElementById('transcript-next');
  const count = document.getElementById('transcript-count');
  const key = 'retention-interview-RYn8d5hmKgw-turn';
  const paragraphs = [...article.querySelectorAll('.turn-text')];
  const turns = [...article.querySelectorAll('.interview-turn')];
  const original = paragraphs.map(p => p.textContent);
  let matches = [], index = -1;
  document.getElementById('transcript-find').hidden = false;
  function search() {
    const term = query.value.trim().toLowerCase();
    matches = []; index = -1;
    paragraphs.forEach((p, i) => {
      const value = original[i], lower = value.toLowerCase();
      p.textContent = '';
      if (!term) { p.textContent = value; return; }
      let start = 0, pos;
      while ((pos = lower.indexOf(term, start)) !== -1) {
        p.append(document.createTextNode(value.slice(start, pos)));
        const mark = document.createElement('mark');
        mark.textContent = value.slice(pos, pos + term.length);
        p.append(mark); matches.push(mark); start = pos + term.length;
      }
      p.append(document.createTextNode(value.slice(start)));
    });
    count.textContent = term ? String(matches.length) : '';
    next.disabled = !matches.length;
  }
  query.addEventListener('input', search);
  next.addEventListener('click', () => {
    if (!matches.length) return;
    index = (index + 1) % matches.length;
    count.textContent = (index + 1) + ' / ' + matches.length;
    matches[index].scrollIntoView({block:'center'});
  });
  query.addEventListener('keydown', e => {
    if (e.key === 'Enter') { e.preventDefault(); next.click(); }
  });
  let timer;
  window.addEventListener('scroll', () => {
    clearTimeout(timer);
    timer = setTimeout(() => {
      const visible = turns.find(t => t.getBoundingClientRect().bottom > 40);
      if (visible && article.getBoundingClientRect().top < 40) {
        try { localStorage.setItem(key, visible.id); } catch {}
      } else if (article.getBoundingClientRect().top >= 40) {
        try { localStorage.removeItem(key); } catch {}
      }
    }, 250);
  }, {passive:true});
  if (!location.hash && new URLSearchParams(location.search).get('resume') !== '1') {
    try {
      const saved = document.getElementById(localStorage.getItem(key));
      if (saved && article.contains(saved)) requestAnimationFrame(() => saved.scrollIntoView({block:'start'}));
    } catch {}
  }
})();
