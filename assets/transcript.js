(() => {
  const key = 'retention-transcript-RYn8d5hmKgw';
  const positionKey = key + '-position';
  const $ = id => document.getElementById(id);
  const input = $('transcript-input'), article = $('transcript-text'), file = $('transcript-file');
  const panel = $('transcript-import'), query = $('transcript-query'), status = $('transcript-status');
  const find = $('transcript-find'), count = $('transcript-count');
  let original = '', matches = [], matchIndex = -1;
  const store = (k, v) => { try { localStorage.setItem(k, v); return true; } catch { return false; } };
  const load = k => { try { return localStorage.getItem(k); } catch { return null; } };
  const remove = k => { try { localStorage.removeItem(k); } catch {} };
  function render() {
    article.replaceChildren();
    matches = []; matchIndex = -1;
    const term = query.value.trim();
    const needle = term.toLowerCase();
    let paragraphs = original.split(/\n\s*\n/).filter(p => p.trim());
    if (paragraphs.length === 1) paragraphs = original.split(/\n/).filter(p => p.trim());
    for (const paragraph of paragraphs) {
      const p = document.createElement('p');
      if (!needle) p.textContent = paragraph;
      else {
        const lower = paragraph.toLowerCase();
        let start = 0, index;
        while ((index = lower.indexOf(needle, start)) !== -1) {
          p.append(document.createTextNode(paragraph.slice(start, index)));
          const mark = document.createElement('mark');
          mark.textContent = paragraph.slice(index, index + needle.length);
          p.append(mark); matches.push(mark); start = index + needle.length;
        }
        p.append(document.createTextNode(paragraph.slice(start)));
      }
      article.append(p);
    }
    count.textContent = term ? String(matches.length) : '';
    find.hidden = !original;
    $('transcript-next').disabled = !matches.length;
  }
  function show(text, persist) {
    original = text.replace(/\r\n?/g, '\n').trim();
    query.value = '';
    input.value = original;
    render();
    panel.open = !original;
    status.textContent = '';
    if (persist) {
      remove(positionKey);
      if (!store(key, original)) status.textContent = status.dataset.unsaved;
    }
  }
  $('transcript-read').addEventListener('click', () => {
    if (!input.value.trim()) return;
    show(input.value, true);
    article.focus();
    article.scrollIntoView({block:'start'});
  });
  file.addEventListener('change', async () => {
    if (!file.files[0]) return;
    try { input.value = await file.files[0].text(); }
    catch { status.textContent = 'Could not read the file.'; }
  });
  $('transcript-clear').addEventListener('click', () => {
    remove(key); remove(positionKey);
    file.value = ''; show('', false);
  });
  query.addEventListener('input', render);
  $('transcript-next').addEventListener('click', () => {
    if (!matches.length) return;
    matchIndex = (matchIndex + 1) % matches.length;
    count.textContent = (matchIndex + 1) + ' / ' + matches.length;
    matches[matchIndex].scrollIntoView({block:'center'});
  });
  query.addEventListener('keydown', e => {
    if (e.key === 'Enter') { e.preventDefault(); $('transcript-next').click(); }
  });
  let timer;
  window.addEventListener('scroll', () => {
    if (!original) return;
    clearTimeout(timer);
    timer = setTimeout(() => {
      const rect = article.getBoundingClientRect();
      if (rect.height > 0) store(positionKey, String(Math.max(0, Math.min(1, -rect.top / rect.height))));
    }, 200);
  }, {passive:true});
  const saved = load(key);
  if (saved) {
    show(saved, false);
    const position = Number(load(positionKey));
    if (position > 0) requestAnimationFrame(() => {
      const rect = article.getBoundingClientRect();
      window.scrollTo(0, window.scrollY + rect.top + position * rect.height);
    });
  }
})();