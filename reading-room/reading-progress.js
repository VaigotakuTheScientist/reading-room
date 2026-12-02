(() => {
  const room = new URL('.', document.currentScript.src);
  const paths = {
    novel: /^(?:retention-line\/|(?:retention-line\/)?[a-z0-9-]+(?:\.ru)?\.html)$/,
    atlas: /^atlas\/chapters\/[a-z0-9-]+\/[a-z0-9-]+\/[a-z0-9-]+\/?$/,
    story: /^(?:retention-line\/)?questionable-sequence(?:\.ru)?\.html$/,
    interview: /^(?:retention-line\/)?nate-soares-interview(?:\.ru)?\.html$/,
  };
  const key = work => `reading-room-progress-${work}`;
  const resume = 'resume';
  let active;
  let timer;

  function readingURL(work, path) {
    if (typeof path !== 'string' || !Object.hasOwn(paths, work)) return;
    const url = new URL(path, room);
    if (url.origin !== room.origin || !url.pathname.startsWith(room.pathname)) return;
    const relative = url.pathname.slice(room.pathname.length);
    if (!paths[work].test(relative)) return;
    if (work === 'novel' && /(?:^|\/)(?:contents|questionable-sequence|nate-soares-interview)(?:\.ru)?\.html$/.test(relative)) return;
    const pathWithTrailingSlash = work === 'atlas' ? url.pathname.replace(/\/?$/, '/') : url.pathname;
    return new URL(pathWithTrailingSlash, room);
  }

  function bookmark(work) {
    try {
      const saved = JSON.parse(localStorage.getItem(key(work)));
      const url = readingURL(work, saved?.path);
      if (url && Number.isFinite(saved.offset) && saved.offset >= 0) {
        return { url, offset: saved.offset };
      }
    } catch { /* Use any bookmark saved by the original reader. */ }

    try {
      if (work === 'atlas') {
        const saved = JSON.parse(localStorage.getItem('atlas-reading-position'));
        if (typeof saved?.url !== 'string') return;
        const old = new URL(saved.url, room.origin);
        const section = old.pathname.match(/\/chapters\/[^/]+\/[^/]+\/[^/]+\/?$/)?.[0];
        if (old.origin === room.origin && section) {
          const url = readingURL(work, `atlas${section}`);
          if (url) return { url };
        }
      }
      if (work === 'interview') {
        const turn = localStorage.getItem('retention-interview-RYn8d5hmKgw-turn');
        if (/^turn-\d+$/.test(turn)) return { url: new URL('nate-soares-interview.html', room), turn };
      }
    } catch { /* Links keep their default destinations when storage is unavailable. */ }
  }

  function refreshLinks() {
    for (const link of document.querySelectorAll('a[data-reading-link]')) {
      link.dataset.startHref ??= link.getAttribute('href');
      const saved = bookmark(link.dataset.readingLink);
      if (!saved) {
        link.setAttribute('href', link.dataset.startHref);
        continue;
      }
      if (saved.offset !== undefined || saved.turn) saved.url.searchParams.set(resume, '1');
      link.href = saved.url;
    }
  }

  function recordPosition() {
    if (!active || active.restoring || document.getElementById('main-content-view')?.classList.contains('hidden')) return;
    const offset = Math.max(0, Math.round(window.scrollY));
    // Returning to the top to use the header should keep the last reading spot.
    if (offset > 0 || active.offset === undefined) active.offset = offset;
  }

  function save() {
    clearTimeout(timer);
    recordPosition();
    if (!active || active.offset === active.savedOffset) return;
    const { work, path, offset } = active;
    try { localStorage.setItem(key(work), JSON.stringify({ path, offset })); } catch {}
    active.savedOffset = offset;
  }

  function init() {
    refreshLinks();
    const work = document.querySelector('meta[name="reading-room-work"]')?.content;
    const url = new URL(location.href);
    const reading = readingURL(work, url.pathname);
    if (!reading) {
      active = undefined;
      return;
    }
    const path = reading.pathname;
    if (active?.path === path) return;

    const visit = { work, path };
    active = visit;
    if (url.searchParams.get(resume) === '1') {
      const previous = bookmark(work);
      url.searchParams.delete(resume);
      history.replaceState(history.state, '', url);
      if (!url.hash && previous?.url.pathname === path) {
        visit.restoring = true;
        requestAnimationFrame(() => {
          if (active !== visit) return;
          if (previous.offset !== undefined) window.scrollTo({ top: previous.offset, behavior: 'instant' });
          else if (previous.turn) document.getElementById(previous.turn)?.scrollIntoView();
          visit.restoring = false;
          save();
        });
        return;
      }
    }
    save();
  }

  window.addEventListener('scroll', () => {
    if (!active) return;
    recordPosition();
    clearTimeout(timer);
    timer = setTimeout(save, 150);
  }, { passive: true });
  window.addEventListener('pagehide', save);
  window.addEventListener('pageshow', refreshLinks);
  window.addEventListener('storage', refreshLinks);
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'hidden') save();
  });
  document.addEventListener('astro:before-swap', () => {
    save();
    active = undefined;
  });
  document.addEventListener('astro:page-load', init);
  if (document.readyState === 'loading' || document.readyState === 'interactive') {
    document.addEventListener('DOMContentLoaded', init, { once: true });
  } else {
    init();
  }
})();
