// Two additions to window.__zs, loaded AFTER zalo-send-helpers.js. Tested 23/12/2026 on real chats:
// 24 messages to 10 people, 1 to 12 lines each, blank lines and links included, every one delivered word for word.
(() => {
  const nf = s => (s || '').replace(/\u00a0/g, ' ').normalize('NFC');
  const flat = s => nf(s).replace(/\s+/g, ' ').trim();
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const rows = () => [...document.querySelectorAll('#richInput > div')].map(d => nf(d.innerText).replace(/\n+$/, ''));
  const toEnd = () => {
    const e = document.querySelector('#richInput'); e.focus();
    const r = document.createRange(); r.selectNodeContents(e.lastElementChild || e); r.collapse(false);
    const s = getSelection(); s.removeAllRanges(); s.addRange(r);
  };
  // Open one chat by its exact name. Search results load late: wait, look, try again up to three times.
  __zs.openSure = async (name, part) => {
    if (flat(__zs.header()) !== flat(name)) {
      let hit, seen = [];
      for (let i = 0; i < 3 && !hit; i++) {
        __zs.clearSearch(); await sleep(500); await __zs.search(part || name); await sleep(900);
        const all = [...document.querySelectorAll('#searchResultList .conv-item')]; seen = all.map(e => flat(nf(e.innerText).split('\n')[0]));
        const same = all.filter(e => flat(nf(e.innerText).split('\n')[0]) === flat(name) && !/Thành viên/.test(e.innerText));
        if (same.length > 1) { __zs.clearSearch(); throw new Error('TWO CHATS WITH THIS NAME: ask the owner which one'); }
        hit = same[0];
      }
      if (!hit) { __zs.clearSearch(); throw new Error('NOT FOUND exactly «' + name + '». Zalo shows: ' + (seen.length ? seen.slice(0, 5).map(s => '«' + s + '»').join(', ') : 'nobody')); }
      if (window.__zalo) window.__zalo.lastOpened = null; // a search click opens another chat than the reader's own open()
      hit.click(); await sleep(3000); __zs.clearSearch(); await sleep(500);
    }
    if (flat(__zs.header()) !== flat(name)) throw new Error('WRONG CHAT OPEN: ' + __zs.header());
    return { header: __zs.header(), box: __zs.inputText() === '' };
  };
  // Put a whole message in the box, line breaks and blank lines included, then prove the box holds exactly that text.
  // It never sends: press Return with the computer tool, wait 3 seconds, then call __zs.after().
  __zs.fill = async (text) => {
    if (!document.querySelector('#richInput')) throw new Error('NO MESSAGE BOX');
    if (__zs.inputText() !== '') throw new Error('BOX NOT EMPTY');
    document.querySelector('#richInput').focus();
    const want = text.split('\n').map(nf);
    for (let i = 0; i < want.length; i++) {
      for (let t = 0; i && rows().length < i + 1 && t < 4; t++) { toEnd(); document.execCommand('insertParagraph'); await sleep(160); }
      if (want[i]) { toEnd(); document.execCommand('insertText', false, want[i]); await sleep(60); }
    }
    await sleep(200);
    if (JSON.stringify(rows()) !== JSON.stringify(want)) throw new Error('TEXT IN BOX DIFFERS: ' + JSON.stringify(rows()).slice(0, 300));
    return { lines: want.length };
  };
  return 'zalo-fill-lines ready';
})();
