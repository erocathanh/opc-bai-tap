// Zalo send helpers for the skill cham-soc-khach-qua-zalo.
// Load order on https://chat.zalo.me/ inside the Claude Desktop built-in browser (mcp__Claude_Browser__javascript_tool):
//   1. paste zalo-reader.js (skill doc-zalo-goi-y-tra-loi)                     -> must return 'zalo-reader ready'
//   2. paste this whole file in ONE javascript_tool call                         -> must return 'zalo-send-helpers ready'
// A page reload or an app restart wipes both: load them again.
// Everything lives under window.__zs so it never clashes with other helpers on the page.
// Send ONE approved message:
//   const base = __zs.lastIds(10) right before typing  ->  __zs.focus(name)  ->  type the text with the computer tool
//   ->  __zs.before(name, text)  ->  press Return  ->  await __zs.after(name, text, base)
//   ->  __zs.linkOk(url, text) if it holds a link.
// after() and linkOk() look for MY message among the last 10 messages (not only the very last one), so a member who
// writes right after me in a busy group does not make a sent message look lost.
(() => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const nfc = s => String(s || '').normalize('NFC').replace(/ /g, ' ').replace(/[​﻿]/g, '').replace(/\s+/g, ' ').trim();
  const mask = s => String(s || '')
    .replace(/[\w.+-]+@[\w-]+\.[\w.]+/g, '<email>')
    .replace(/(?:\+?\d[\s.-]?){8,}/g, '<so>')
    .replace(/(mật khẩu|password|pass)\s*[:=]?\s*\S+/gi, '$1 <che>');
  const input = () => document.querySelector('#richInput');
  const header = () => nfc((document.querySelector('.threadChat__title .header-title') || {}).innerText);
  const sameName = (a, b) => nfc(a) === nfc(b);
  const needReader = () => { if (!window.__zalo) throw new Error('LOAD zalo-reader.js FIRST'); };

  const zs = {};
  zs.nfc = nfc;
  zs.mask = mask;
  zs.header = header;
  zs.inputText = () => nfc((input() || {}).innerText);

  // Placeholder of the message box, e.g. «Nhập @, tin nhắn tới <name>»: tells who the next message goes to.
  zs.placeholder = () => {
    const el = input();
    if (!el) return '';
    const own = el.getAttribute('placeholder') || el.getAttribute('data-placeholder') || el.getAttribute('aria-label');
    if (own) return nfc(own);
    const box = el.closest('div[class*="chat-input"], div[class*="input"]') || el.parentElement;
    const ph = box && box.querySelector('[class*="placeholder"]');
    return nfc(ph ? ph.innerText || ph.textContent : '');
  };

  // Last n message ids with who sent them; take it before writing a draft, compare right before typing.
  // Same rules as zalo-reader.js: a message of mine has the class «me» on .chat-item; a text message carries
  // span#mtc-<id>. Files and images have no mtc id (measured 14/12/2026), so fall back to div#bb_msg_id_<epoch ms>.
  zs.lastIds = (n = 3) => [...document.querySelectorAll('#messageViewScroll .chat-item')].slice(-n).map(e => {
    const me = /(^|\s)me(\s|$)/.test(e.className);
    const m = e.querySelector('[id^="mtc-"]') || e.querySelector('[id^="bb_msg_id_"]');
    return (m ? m.id : '?') + ':' + (me ? 'me' : 'them');
  });
  // NO MESSAGE BOX from focus() in a group usually means only the group owner and deputies may post there.

  // Contact search box. cmd+a does not select text in the app's browser pane, so set the value directly.
  zs.search = async (q) => {
    const el = document.getElementById('contact-search-input');
    if (!el) throw new Error('NO SEARCH BOX');
    const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
    el.focus();
    setter.call(el, q);
    el.dispatchEvent(new Event('input', { bubbles: true }));
    let items = [];
    for (let i = 0; i < 20; i++) {
      await sleep(300);
      items = [...document.querySelectorAll('#searchResultList .conv-item')];
      if (items.length) break;
    }
    const firstLines = items.map(e => nfc((e.innerText || '').split('\n')[0]));
    return { valueOk: el.value === q, n: items.length, exact: firstLines.filter(t => t === nfc(q)).length, firstLines: firstLines.slice(0, 8).map(mask) };
  };

  zs.clearSearch = () => {
    const el = document.getElementById('contact-search-input');
    if (!el) return { ok: false };
    const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
    setter.call(el, '');
    el.dispatchEvent(new Event('input', { bubbles: true }));
    el.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
    return { ok: el.value === '' };
  };

  // Open the search result whose first line is exactly `name`, then wait until the chat header shows it.
  zs.openExact = async (name) => {
    const items = [...document.querySelectorAll('#searchResultList .conv-item')]
      .filter(e => nfc((e.innerText || '').split('\n')[0]) === nfc(name));
    if (items.length !== 1) return { ok: false, why: 'exact matches = ' + items.length };
    // The reader may fall back to the chat its own z.open() opened last; a search click opens another one.
    if (window.__zalo) window.__zalo.lastOpened = null;
    items[0].click();
    for (let i = 0; i < 20; i++) {
      await sleep(300);
      if (sameName(header(), name)) break;
    }
    return { ok: sameName(header(), name), header: header(), placeholder: zs.placeholder() };
  };

  // Right conversation, empty box, caret inside: then type with the computer tool.
  zs.focus = (name) => {
    if (!sameName(header(), name)) throw new Error('WRONG CHAT: ' + header());
    const el = input();
    if (!el) throw new Error('NO MESSAGE BOX');
    if (nfc(el.innerText) !== '') throw new Error('BOX NOT EMPTY: [' + nfc(el.innerText) + ']');
    el.focus();
    const sel = window.getSelection();
    const range = document.createRange();
    range.selectNodeContents(el);
    range.collapse(false);
    sel.removeAllRanges();
    sel.addRange(range);
    return { ok: document.activeElement === el, header: header(), placeholder: zs.placeholder() };
  };

  // Exact approved text must be in the box before pressing Return.
  zs.before = (name, text) => {
    if (!sameName(header(), name)) throw new Error('WRONG CHAT: ' + header());
    const v = zs.inputText();
    if (v !== nfc(text)) throw new Error('BOX TEXT DIFFERS FROM APPROVED TEXT: [' + v + ']');
    return { ok: true, header: header(), length: v.length, active: document.activeElement === input() };
  };

  const isMine = e => /(^|\s)me(\s|$)/.test(e.className);
  const idOf = e => { const m = e.querySelector('[id^="mtc-"]') || e.querySelector('[id^="bb_msg_id_"]'); return m ? m.id : ''; };
  // Text of one message bubble, with long links restored from data-content (the visible text is cut with «…»).
  const textOf = e => [...e.querySelectorAll('[data-component="message-text-content"]')].map(t => {
    const c = t.cloneNode(true);
    c.querySelectorAll('a.text-is-link[data-content]').forEach(a => { a.textContent = a.getAttribute('data-content'); });
    return c.innerText;
  }).join(' ');
  // Status words only: the message text is removed first, so a message that itself says «thử lại» is not a failure.
  // English labels are guesses (not measured yet on an English Zalo).
  const statusOf = e => {
    const c = e.cloneNode(true);
    c.querySelectorAll('[data-component="message-text-content"]').forEach(t => t.remove());
    const s = c.innerText || '';
    return {
      failed: /Gửi lỗi|Không gửi được|Gửi lại|thử lại|Failed|Not sent|Retry/i.test(s),
      state: (s.match(/Đã gửi|Đã nhận|Đã xem|Đang gửi|Sent|Received|Seen|Sending/) || [null])[0],
    };
  };
  // Newest message of mine, among the last n, whose text starts like `text` and whose id is not in `skip`.
  const mine = (text, n = 10, skip = []) => {
    const want = nfc(text).slice(0, 60);
    const items = [...document.querySelectorAll('#messageViewScroll .chat-item')].slice(-n).reverse();
    return items.find(e => isMine(e) && !skip.includes(idOf(e)) && nfc(textOf(e)).startsWith(want)) || null;
  };

  // After Return: my message (not one in the baseline taken before typing) is among the last 10, box empty.
  zs.after = async (name, text, baseline = []) => {
    const skip = (baseline || []).map(s => String(s).split(':')[0]).filter(Boolean);
    for (let i = 0; i < 25; i++) {
      await sleep(400);
      if (!sameName(header(), name)) throw new Error('WRONG CHAT AFTER SEND: ' + header());
      const el = mine(text, 10, skip);
      if (el && zs.inputText() === '') {
        const tm = el.querySelector('.card-send-time__sendTime');
        return { sent: true, header: header(), id: idOf(el), time: tm ? tm.innerText.trim() : '', ...statusOf(el) };
      }
    }
    throw new Error('SENT MESSAGE NOT FOUND AMONG THE LAST 10; box=[' + zs.inputText() + ']');
  };

  // Zalo turns a link into a.text-is-link (no href). Its text or data-content must equal the URL exactly,
  // otherwise punctuation glued to the link broke it. Checks my message that starts with `text`
  // (or, without `text`, my newest message among the last 10).
  zs.linkOk = (url, text) => {
    const items = [...document.querySelectorAll('#messageViewScroll .chat-item')].slice(-10).reverse();
    const el = text ? mine(text) : items.find(isMine);
    const links = el ? [...el.querySelectorAll('a.text-is-link')] : [];
    const seen = links.map(a => ({ text: nfc(a.textContent), data: a.getAttribute('data-content') || '' }));
    return { ok: seen.some(l => l.data === url || l.text === url), seen };
  };

  zs.tail = (n = 5) => {
    needReader();
    return { header: header(), messages: window.__zalo.messages(n).map(m => [m.date, m.time, m.me ? 'me' : 'them', mask(m.content).slice(0, 200)]) };
  };

  // Wait for a reply after my last message; throws 'NEW MESSAGE ...' when the other side writes.
  zs.waitReply = async (name, ms = 33000) => {
    needReader();
    const t0 = Date.now();
    const fresh = () => {
      if (!sameName(header(), name)) throw new Error('WRONG CHAT: ' + header());
      const all = window.__zalo.messages(30);
      let k = all.length;
      while (k > 0 && !all[k - 1].me) k--;
      return all.slice(k);
    };
    while (Date.now() - t0 < ms) {
      const f = fresh();
      if (f.length) {
        await sleep(9000);
        throw new Error('NEW MESSAGE ' + JSON.stringify(fresh().map(m => [m.time, mask(m.content).slice(0, 700)])));
      }
      await sleep(1500);
    }
    return 'no reply yet';
  };

  window.__zs = zs;
})();
'zalo-send-helpers ready'
