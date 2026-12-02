(() => {
  const arrows = ':is(.chapter-arrows, .reader-arrows)';
  const editing = 'input, textarea, select, [contenteditable], [role="textbox"], [role="combobox"], [role="slider"], [role="spinbutton"], [role="listbox"], [role="tablist"], [role="menu"]';
  const overlay = ':is(:popover-open, dialog[open], .settings[open], .DocSearch-Container)';

  function describeShortcuts() {
    for (const link of document.querySelectorAll(`${arrows} a[rel]`)) {
      link.setAttribute('aria-keyshortcuts', link.rel === 'prev' ? 'ArrowLeft' : 'ArrowRight');
      link.title = `${link.getAttribute('aria-label')} (${link.textContent.trim()})`;
    }
  }

  document.addEventListener('keydown', event => {
    if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
    if (event.defaultPrevented || event.repeat || event.isComposing || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    if (event.target instanceof Element && event.target.closest(editing)) return;
    if (document.querySelector(overlay) || document.getSelection()?.isCollapsed === false) return;

    const link = document.querySelector(`${arrows} a[aria-keyshortcuts="${event.key}"]`);
    if (!link?.getClientRects().length) return;
    event.preventDefault();
    link.click();
  });

  describeShortcuts();
  document.addEventListener('astro:page-load', describeShortcuts);
})();
