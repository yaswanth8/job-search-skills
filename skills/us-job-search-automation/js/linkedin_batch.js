// LinkedIn job search page: read the cards, then open jobs from the same page. Paste once after each navigate, then:
//   __lc()                                  every card: "|title|company|location||tags" (tags applied, viewed, easy)
//   await __run([[title, company], ...])    clicks up to 6 cards, reads each pane: "title @@ company @@ OK|MISMATCH id n", head, key sentences
// Both return a LIST of strings: the tool cuts each string at 1,000 characters, not the list, so one call carries everything
// (a "+" string continues the one before). Paste lists as printed into S/browser-cards.txt and S/browser-jobs.txt.
// A job that rules out sponsorship, needs a clearance or never names a known stack prints only that sentence.
window.__lc = () => {
  const L = (document.querySelector('main') || document.body).innerText.split('\n').map(s => s.trim()).filter(Boolean);
  const locRe = /\((Remote|Hybrid|On-site)\)$|United States$|, [A-Z]{2}( \d{5})?$|Metropolitan Area$/;
  const cut = (s, n) => String(s || '').replace(/\|/g, '/').slice(0, n), rows = [], seen = new Set();
  for (let i = 2; i < L.length; i++) {
    if (!locRe.test(L[i])) continue;
    const company = L[i - 1], title = L[i - 2].replace(/\s*\(Verified job\)$/, ''), k = title + company + L[i];
    if (title === company || title.length > 140 || /^Be an early applicant$/.test(title) || /^(Be an early applicant|Promoted|Viewed)$/.test(company) || seen.has(k)) continue;
    seen.add(k);
    const tail = L.slice(i + 1, i + 7), stop = tail.findIndex(l => l === 'Easy Apply' || l === 'Applied');
    const b = (stop >= 0 ? tail.slice(0, stop + 1) : tail).join(' ');
    rows.push(['', cut(title, 90), cut(company, 30), cut(L[i], 40), '', [/\bApplied\b/.test(b) && 'applied', /\bViewed\b/.test(b) && 'viewed', /Easy Apply/.test(b) && 'easy'].filter(Boolean).join(',')].join('|'));
  }
  const out = [rows.length + ' cards'];
  for (let i = 0; i < rows.length; i += 6) out.push(rows.slice(i, i + 6).join('\n'));
  return out;
};
window.__run = async (pairs) => {
  const wait = ms => new Promise(r => setTimeout(r, ms)), norm = s => String(s || '').replace(/\s+/g, ' ').trim();
  const main = document.querySelector('main') || document.body, out = [];
  const stopRe = /not (?:able to |currently )?(?:offer |provide )?(?:visa )?sponsor|unable to (?:offer |provide )?(?:visa )?sponsor|without (?:requiring |needing |the need for )?(?:visa )?sponsorship|must be a u\.?s\.? citizen|(?:secret|public trust|security) clearance/i;
  const pri = /sponsor|visa|h-?1b|citizen|clearance|green card|public trust|authoriz|\bgc\b|\busc\b|w-?2\b|c2c|corp.to.corp|\$\d|per hour|local|on-?site|hybrid(?! cloud)|in.office|reside|within \d+ miles|\d+\+? ?(years|yrs)/i;
  const key = /java|spring|remote|relocat|contract|full.time|required|react|angular|python|\.net|c#|golang|\bgo\b|kotlin|node|typescript/i;
  const noise = /discriminat|equal (employment )?opportunity|without regard|#[A-Za-z]+ #|marathon|fitness|tuition|401\(?k|parental leave|vacation|sick (and|time)|dental/i;
  for (const [title, company] of pairs) {
    const el = [...main.querySelectorAll('li, div[role="button"], a, div')].filter(e => { const t = e.innerText || ''; return t.includes(title) && t.includes(company) && t.length < 600; })
      .sort((a, b) => a.innerText.length - b.innerText.length)[0];
    if (!el) { out.push(`${title} @@ ${company} @@ NOT FOUND`); continue; }
    (el.querySelector('a, [role=button]') || el).click();
    await wait(2800);
    const id = new URLSearchParams(location.search).get('currentJobId'), dt = document.title.split(' | ');
    const t = main.innerText, i = t.indexOf('About the job');
    const head = (i >= 0 ? t.slice(Math.max(0, i - 700), i) : '').split('\n').map(x => x.trim())
      .filter(x => /^(Remote|Hybrid|On-site|Full-time|Contract|Part-time|Easy Apply)$|\$\d|\bago\b.*·|· .*\bago\b/.test(x)).slice(0, 6).join(' ; ').slice(0, 220);
    let desc = i >= 0 ? t.slice(i + 13, i + 12000) : '';
    // LinkedIn's own panels follow the text: applicant statistics and AI-written company notes are not the job.
    const end = desc.search(/\n(Featured benefits|Benefits found in job post|See how you compare|Set alert for similar jobs|About the company|Company focus areas|Applicants for this job|Job search faster|More jobs)\b/);
    if (end > 200) desc = desc.slice(0, end);
    const hi = t.indexOf('Meet the hiring team');
    const hl = hi >= 0 ? t.slice(hi + 20, hi + 300).split('\n').map(x => x.trim()).filter(x => x && !/^(•|\d|Job poster|Message)/.test(x)) : [];
    const em = [...new Set(desc.match(/[A-Za-z0-9][A-Za-z0-9._%+-]*@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}/g) || [])].filter(x => !/accomm?odation|accessib|disabilit/i.test(x)).slice(0, 2);
    const all = desc.split(/(?<=[.!?])\s+|\n/).map(x => x.trim()).filter(x => x.length > 12 && !noise.test(x));
    const stop = all.find(x => stopRe.test(x));
    const body = stop ? stop.slice(0, 300) : all.filter(x => pri.test(x)).concat(all.filter(x => !pri.test(x) && key.test(x))).join(' ');
    const ok = norm(dt[0]) === norm(title) && (dt[1] || '').includes(company);
    const s = (`${title} @@ ${company} @@ ${ok ? 'OK' : 'MISMATCH page: ' + norm(dt[0])} id ${id}\nhead: ${head}\n`
      + (hl.length ? `hiring: ${hl[0].replace(/\s*•.*$/, '').slice(0, 40)} | ${(hl[1] || '').slice(0, 50)}\n` : '') + (em.length ? `contacts: ${em.join(', ')}\n` : '') + body)
      .replace(/https?:\S+/g, '').replace(/[?=&%]/g, ' ');
    out.push(s.slice(0, 950));
    if (s.length > 950) out.push('+' + s.slice(950, 1890));
    await wait(600 + Math.random() * 900);
  }
  return out;
};
window.__lc()
