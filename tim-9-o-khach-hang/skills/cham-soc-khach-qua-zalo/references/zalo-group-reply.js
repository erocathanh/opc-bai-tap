// Three additions to window.__zs, loaded AFTER zalo-send-helpers.js and zalo-fill-lines.js.
// Tested 23/12/2026 on real groups: four quoted replies in three groups, each with a real mention, all delivered.
//   openGroup(name, part)   a group row in the search results starts with its member count, so openSure() misses it
//   quote(needle, who)      hover one message that contains `needle`, click «Trả lời», return the mention Zalo put in the box
//   append(rest, whole)     add the approved text after that mention, then prove the box holds exactly `whole`
// Nothing here sends: press Return with the computer tool, wait 3 seconds, then call __zs.after(name, whole, base).
(() => {
  const nf = s => (s || '').replace(/\u00a0/g, ' ').normalize('NFC');
  const flat = s => nf(s).replace(/\s+/g, ' ').trim();
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  __zs.openGroup = async (name, part) => {
    if (flat(__zs.header()) !== flat(name)) {
      let hit;
      for (let i = 0; i < 3 && !hit; i++) {
        __zs.clearSearch(); await sleep(500); await __zs.search(part || name); await sleep(900);
        const same = [...document.querySelectorAll('#searchResultList .conv-item')].filter(e => {
          const l = nf(e.innerText).split('\n').map(flat);
          return (/^\d+\+?$/.test(l[0]) && l[1] === flat(name)) || (l[0] === flat(name) && !/Thành viên/.test(e.innerText));
        });
        if (same.length > 1) { __zs.clearSearch(); throw new Error('TWO GROUPS WITH THIS NAME: ask the owner which one'); }
        hit = same[0];
      }
      if (!hit) { __zs.clearSearch(); throw new Error('GROUP NOT FOUND'); }
      if (window.__zalo) window.__zalo.lastOpened = null;
      hit.click(); await sleep(3000); __zs.clearSearch(); await sleep(500);
    }
    if (flat(__zs.header()) !== flat(name)) throw new Error('WRONG CHAT OPEN: ' + __zs.header());
    return { header: __zs.header(), box: __zs.inputText() === '' };
  };
  __zs.quote = async (needle, who) => {
    if (__zs.inputText() !== '') throw new Error('BOX NOT EMPTY');
    const hits = [...document.querySelectorAll('#messageViewScroll .chat-item')].slice(-12)
      .filter(e => !/(^|\s)me(\s|$)/.test(e.className) && nf(e.innerText).includes(nf(needle)));
    if (hits.length !== 1) throw new Error('MESSAGES THAT MATCH: ' + hits.length);
    const t = hits[0]; t.scrollIntoView({ block: 'center' }); await sleep(500);
    const tc = t.querySelector('[data-component="message-text-content"]');
    const bubble = (tc && tc.closest('[class*="card"], [class*="message"]')) || t;
    for (const ev of ['pointerover', 'mouseover', 'mouseenter', 'mousemove']) bubble.dispatchEvent(new MouseEvent(ev, { bubbles: true }));
    await sleep(700);
    const b = [...t.querySelectorAll('.MSABtn-btn')].find(x => nf(x.getAttribute('title')) === 'Trả lời');
    if (!b) throw new Error('NO REPLY BUTTON');
    b.click(); await sleep(1200);
    const chip = [...document.querySelectorAll('#richInput .clnMention')].map(x => nf(x.innerText));
    if (!document.querySelector('.quote-banner') || chip.length !== 1 || !chip[0].includes(nf(who))) throw new Error('QUOTE NOT READY ' + JSON.stringify(chip));
    return chip[0];
  };
  __zs.append = async (rest, whole) => {
    const rows = () => [...document.querySelectorAll('#richInput > div')].map(d => nf(d.innerText).replace(/\n+$/, ''));
    const toEnd = () => {
      const e = document.querySelector('#richInput'); e.focus();
      const r = document.createRange(); r.selectNodeContents(e.lastElementChild || e); r.collapse(false);
      const s = getSelection(); s.removeAllRanges(); s.addRange(r);
    };
    const base = rows().length, lines = rest.split('\n').map(nf);
    for (let i = 0; i < lines.length; i++) {
      for (let t = 0; i && rows().length < base + i && t < 4; t++) { toEnd(); document.execCommand('insertParagraph'); await sleep(160); }
      if (lines[i]) { toEnd(); document.execCommand('insertText', false, lines[i]); await sleep(80); }
    }
    await sleep(250);
    const tidy = s => s.replace(/ +/g, ' ').trim();
    if (JSON.stringify(rows().map(tidy)) !== JSON.stringify(nf(whole).split('\n').map(tidy))) throw new Error('TEXT IN BOX DIFFERS: ' + JSON.stringify(rows()).slice(0, 300));
    return { lines: rows().length, mention: document.querySelectorAll('#richInput .clnMention').length, quote: !!document.querySelector('.quote-banner') };
  };
  return 'zalo-group-reply ready';
})();
