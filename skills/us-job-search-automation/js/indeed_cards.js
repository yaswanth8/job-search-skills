// Indeed search results: a list with one line per card (the tool cuts each string at 1,000 characters, not the list).
// Line: id|title|company|location|pay|tags (id indeed-<jk>; tags: easy, new).
// Drops ghost ids (runs like 890abcdef0123456). When Indeed found nothing it fills the page with
// "similar jobs": the header then says so, and those cards are not search results.
window.__ic = () => {
  const SEQ = '0123456789abcdef';
  const ghost = id => [...Array(Math.max(0, id.length - 5)).keys()].some(k => SEQ.includes(id.slice(k, k + 6)));
  const cut = (s, n) => String(s || '').replace(/\|/g, '/').replace(/\s+/g, ' ').trim().slice(0, n);
  const noResults = /did not match any jobs|didn.t find any results|no results found/i.test(document.body.innerText.slice(0, 4000));
  const rows = [], seen = new Set();
  document.querySelectorAll('.job_seen_beacon, [data-testid="slider_item"]').forEach(c => {
    const a = c.querySelector('a[data-jk]'), jk = a && a.getAttribute('data-jk');
    if (!jk || ghost(jk) || seen.has(jk)) return;
    seen.add(jk);
    const q = sel => (c.querySelector(sel) || {}).innerText || '';
    const title = (c.querySelector('h2 span[title]') || {}).title || c.innerText.split('\n')[0];
    const pay = c.innerText.split('\n').map(s => s.trim()).find(l => /^\$/.test(l)) || '';
    const tags = [/Easily apply/.test(c.innerText) && 'easy', /\bNew\b/.test(c.innerText) && 'new'].filter(Boolean);
    rows.push(['indeed-' + jk, cut(title, 70), cut(q('[data-testid="company-name"]'), 30), cut(q('[data-testid="text-location"]'), 40), cut(pay, 40), tags.join(',')].join('|'));
  });
  return [(noResults ? 'NO RESULTS: these are Indeed suggestions, not matches. ' : '') + `${rows.length} cards`, ...rows];
};
__ic()
