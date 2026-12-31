// LinkedIn content search (/search/results/content/?keywords=...): recruiter posts, all in one call. Paste after the page loads.
// Presses "Load more" (the page starts with 2 or 3 posts), expands every "… more", and returns a LIST of strings, one a post:
//   "@@ |author|author title|author url|age" + key lines + "contacts: emails, phones"
// Bench lists, job seekers and posts that never name a stack in LANG are only counted. Paste the list as printed into S/posts.txt.
// View-only: it never follows, likes, comments or messages. NO POSTS FOUND: read the text it prints and write the "@@" lines by hand.
window.__lp = async (more = 6, LANG = /java(?!script)|spring|j2ee/i) => {
  const main = document.querySelector('main') || document.body, wait = ms => new Promise(r => setTimeout(r, ms));
  const btn = re => [...document.querySelectorAll('button')].filter(b => re.test((b.innerText || '').trim()));
  for (let i = 0; i < more; i++) { const b = btn(/^(load more|show more results)$/i)[0]; if (!b) break; b.scrollIntoView(); b.click(); await wait(2500); }
  btn(/^(…|\.\.\.)?\s*(see )?more$/i).filter(b => main.contains(b)).forEach(b => { try { b.click(); } catch (e) {} });
  await wait(1200);
  let nodes = [...main.querySelectorAll('[data-urn^="urn:li:activity"], [data-urn^="urn:li:ugcPost"], div.feed-shared-update-v2')];
  if (!nodes.length) nodes = [...main.querySelectorAll('[role="listitem"]')].filter(n => (n.innerText || '').length > 200);
  const cut = (s, n) => String(s || '').replace(/[|\n]/g, ' ').trim().slice(0, n);
  const key = /hiring|position|role|title|requirement|location|remote|hybrid|on-?site|rate|\$|duration|month|c2c|corp|w-?2|contract|full.?time|visa|h-?1b|usc|gc\b|citizen|sponsor|clearance|years|yrs|java|spring|react|angular|python|\.net|aws/i;
  const bench = /hot\s?list|bench (sales|resource)|available (consultants?|talent|technology)|consultants? (is|are|who are)? ?available|open to (new )?(work|opportunit)|(actively|i'm|i am) (now )?(looking|exploring|seeking)|my next .{0,30}role|distribution list|resume marketing|profile marketing/i;
  const seen = new Set(), posts = []; let dropped = 0;
  for (const n of nodes) {
    const L = (n.innerText || '').replace(/[\u200b\u200c\u200d\ufeff]/g, '').split('\n').map(s => s.trim()).filter(s => s && !/^(Feed post|Follow|Join|Connect|Following|Promoted|…\s*more|•\s*(\d(st|nd|rd|th)\+?|Following)?)$/i.test(s));
    if (L.length < 3) continue;
    const ai = L.findIndex(l => /^\d+\s?(mo|yr|m|h|d|w)\b/.test(l));
    let text = L.slice(ai >= 0 ? ai + 1 : 3).join('\n');
    const end = text.search(/\n(Like|Comment|Repost|Send)\n/); if (end > 0) text = text.slice(0, end);
    const k = text.replace(/\W+/g, '').slice(0, 120);
    if (text.length < 40 || seen.has(k)) continue;
    seen.add(k);
    if (bench.test(L.slice(0, ai > 0 ? ai : 3).join(' ') + '\n' + text) || !LANG.test(text)) { dropped++; continue; }
    const a = n.querySelector('a[href*="/in/"], a[href*="/company/"]') || n.querySelector('a[href*="/groups/"]');
    const title = L.slice(1, ai > 0 ? ai : 5).find(l => l.length > 8 && l !== L[0] && !/^(•|\d+(st|nd|rd|th)|\d+\s?(m|h|d|w)\b)/i.test(l));
    const grp = a && /\/groups\//.test(a.href) && title;   // a post inside a group: line 1 is the group, line 2 the person
    const head = ['@@ ', cut((grp ? title : L[0]).replace(/\s*(•.*|View .* profile.*)$/i, ''), 40), cut(grp ? L[0] : title, 60), cut(a ? a.href.split('?')[0] : '', 80), ai >= 0 ? (L[ai].match(/^\d+\s?(?:mo|yr|m|h|d|w)/) || [''])[0] : ''].join('|');
    let keep = '', first = true;
    for (const l of text.split('\n')) { if ((first || key.test(l)) && keep.length < 560) keep += l.slice(0, 130) + '\n'; first = false; }
    const em = [...new Set(text.match(/[A-Za-z0-9][A-Za-z0-9._%+-]*@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}/g) || [])].slice(0, 2);
    const ph = [...new Set(text.match(/(?:\+?1[\s.-]?)?(?:\(\d{3}\)\s?|\d{3}[\s.-])\d{3}[\s.-]\d{4}/g) || [])].slice(0, 2);
    posts.push((head + '\n' + keep + 'contacts: ' + em.concat(ph).join(', ')).replace(/[?=&%]/g, ' ').slice(0, 980));
  }
  if (!nodes.length) return ['NO POSTS FOUND (markup changed or not signed in)', main.innerText.replace(/\n{2,}/g, '\n').slice(0, 900)];
  return [`${posts.length} posts (${dropped} bench lists, job seekers or other stacks left out)`, ...posts];
};
await window.__lp()
