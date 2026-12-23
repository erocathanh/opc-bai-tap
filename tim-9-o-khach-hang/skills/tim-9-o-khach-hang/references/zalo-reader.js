// zalo-reader.js — read-only helpers for chat.zalo.me, run inside the Claude desktop built-in browser
// via mcp__Claude_Browser__javascript_tool. Paste the whole file once per page load; it defines
// window.__zalo with the functions below. Nothing here sends a message or clicks "Đồng bộ".
// Measured on chat.zalo.me 2026-10-16 (DOM class names may change; check selectors first if a step returns 0).
//
// Usage, one javascript_tool call each (the tool times out at 45 s, so read in chunks of 6):
//   1. (paste this file)
//   2. await __zalo.collect('Ưu tiên')            -> number of conversations found in that tab
//   3. await __zalo.collect('Khác')               -> same for the "Khác" tab (strangers, OA, big groups)
//   4. __zalo.pickTargets(20, 7)                  -> 20 newest in "Ưu tiên" + private chats in "Khác" newer than 7 days
//   5. await __zalo.runChunk(0, 6), (6, 12), (12, 18), (18, 24) -> one status line per conversation
//   6. __zalo.dump(0, 11), __zalo.dump(11, 24)    -> compact JSON for analysis (contains real names: keep it local)
(() => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const norm = s => (s || '').replace(/\s+/g, ' ').trim();
  const NOISE = new Set(['/-heart', '/-strong', ':>', ':o', ':-((', ':-h', '/-shit', '/-rose', '/-break', '/-weak', ':))', ';xx', ';-/']);
  const listScroller = () => document.querySelector('#conversationList').parentElement; // the parent div is the real scroll box
  const ageMinutes = t => {
    if (!t) return 1e9;
    let m;
    if (/giây/.test(t)) return 0;
    if ((m = t.match(/(\d+)\s*phút/))) return +m[1];
    if ((m = t.match(/(\d+)\s*giờ/))) return +m[1] * 60;
    if (/Hôm qua/i.test(t)) return 1440;
    if ((m = t.match(/(\d+)\s*ngày/))) return +m[1] * 1440;
    if ((m = t.match(/(\d+)\s*tuần/))) return +m[1] * 10080;
    if ((m = t.match(/(\d{1,2})\/(\d{1,2})(?:\/(\d{2,4}))?/))) {
      const now = new Date();
      const y = m[3] ? (+m[3] < 100 ? 2000 + +m[3] : +m[3]) : now.getFullYear();
      return Math.max(0, Math.round((now - new Date(y, +m[2] - 1, +m[1])) / 60000));
    }
    return 1e8;
  };
  const switchTab = async name => {
    const tab = [...document.querySelectorAll('.tab-item')].find(t => t.innerText.trim().startsWith(name));
    if (tab && !tab.className.includes('selected')) { tab.click(); await sleep(1200); }
  };
  const z = window.__zalo = { lists: {}, targets: [], read: [] };

  // The conversation list is virtual and re-renders late: 0.9 to 1.0 s after a scroll while the browser pane is hidden
  // (measured 02:12 London 16/12/2026). The old fixed 350 ms wait read stale rows and skipped 15 of 131 chats in "Ưu tiên"
  // and 10 of 61 in "Khác", often the newest ones at the top. So wait until the rendered rows cover the scroll box.
  const listRows = () => [...document.querySelectorAll('#conversationList .msg-item')];
  const renderedSpan = sc => {
    const rows = listRows().map(e => e.getBoundingClientRect());
    if (!rows.length) return null;
    const toContent = y => y - sc.getBoundingClientRect().top + sc.scrollTop;
    return {
      top: toContent(Math.min(...rows.map(r => r.top))), bottom: toContent(Math.max(...rows.map(r => r.bottom))),
      rowHeight: rows[0].height,
    };
  };
  const waitRendered = async (sc, ms = 2500) => {
    const t0 = Date.now();
    for (;;) {
      await sleep(60);
      const span = renderedSpan(sc);
      if (span && span.top <= sc.scrollTop + 8 && span.bottom >= sc.scrollTop + sc.clientHeight - 8) return span;
      if (Date.now() - t0 > ms) return span; // the very last screen has an empty footer, so it always ends here
    }
  };

  // Returns the number of chats found. z.lastCollect.complete === false means the list was too long for one call (34 s cap).
  z.collect = async (tabName = 'Ưu tiên') => {
    const t0 = Date.now();
    await switchTab(tabName);
    const sc = listScroller();
    const seen = new Map();
    const grab = overwrite => {
      for (const m of listRows()) {
        const id = m.getAttribute('anim-data-id');
        if (!id || (seen.has(id) && !overwrite)) continue;
        const q = s => { const x = m.querySelector(s); return x ? x.innerText.trim() : ''; };
        const body = m.querySelector('.conv-item-body__main');
        seen.set(id, {
          id, tab: tabName, group: id.startsWith('g'), pinned: m.className.includes('pinned'),
          name: q('.conv-item-title__name'), time: q('.conv-item-title__more'),
          preview: norm(body ? body.innerText : '').slice(0, 160),
          // Unread messages: a counter badge or the bold «--unread» line (a reaction alone is not counted).
          // Measured 16/12/2026: both marks sit on the same two rows; «conv-unread-react» marks reactions only.
          unread: !!(m.querySelector('.z-noti-badge') || m.querySelector('[class*="z-conv-message"][class*="--unread"]')),
        });
      }
    };
    sc.scrollTop = 0;
    let steps = 0;
    let complete = false;
    for (;;) {
      const span = await waitRendered(sc);
      grab(false);
      complete = sc.scrollTop + sc.clientHeight >= sc.scrollHeight - 2;
      if (!span || complete || Date.now() - t0 > 34000) break;
      sc.scrollTop = Math.max(sc.scrollTop + span.rowHeight, span.bottom - 2 * span.rowHeight); // keep two rows of overlap
      steps++;
    }
    // Read the top again: a chat that got a message during the pass has just jumped there.
    sc.scrollTop = 0;
    await waitRendered(sc);
    grab(true);
    z.lists[tabName] = [...seen.values()].map(c => ({ ...c, ageMin: ageMinutes(c.time) })).sort((a, b) => a.ageMin - b.ageMin);
    if (tabName !== 'Ưu tiên') await switchTab('Ưu tiên');
    z.lastCollect = { tab: tabName, found: seen.size, complete, steps, sec: Math.round((Date.now() - t0) / 100) / 10 };
    return z.lists[tabName].length;
  };

  z.pickTargets = (n = 20, strangerDays = 7) => {
    const main = (z.lists['Ưu tiên'] || []).slice(0, n);
    const strangers = (z.lists['Khác'] || []).filter(c => !c.group && c.ageMin <= strangerDays * 1440);
    z.targets = [...main, ...strangers];
    z.read = [];
    return z.targets.map((c, i) => `${i + 1}. ${c.tab} · ${c.group ? 'nhóm' : 'riêng'} · ${c.time}`);
  };

  z.headerName = () => norm((document.querySelector('.threadChat__title .header-title') || {}).innerText);

  z.open = async conv => {
    await switchTab(conv.tab === 'Khác' ? 'Khác' : 'Ưu tiên');
    const sc = listScroller();
    let el = document.querySelector(`#conversationList .msg-item[anim-data-id="${conv.id}"]`);
    if (!el) {
      sc.scrollTop = 0; await sleep(400);
      for (let i = 0; i < 60 && !el; i++) {
        el = document.querySelector(`#conversationList .msg-item[anim-data-id="${conv.id}"]`);
        if (!el) { sc.scrollTop += 400; await sleep(300); }
      }
    }
    if (!el) return { ok: false, why: 'not found in list' };
    el.scrollIntoView({ block: 'center' }); await sleep(250);
    const target = el.querySelector('.conv-item') || el;
    for (const t of ['mousedown', 'mouseup', 'click']) target.dispatchEvent(new MouseEvent(t, { bubbles: true, cancelable: true, view: window }));
    const key = norm(conv.name).slice(0, 12);
    for (let i = 0; i < 12 && !z.headerName().startsWith(key); i++) await sleep(300);
    await sleep(700);
    const ok = !!key && z.headerName().startsWith(key);
    return { ok, why: ok ? '' : 'header=' + z.headerName().slice(0, 20) };
  };

  z.messages = (n = 15) => {
    const scroll = document.querySelector('#messageViewScroll');
    if (!scroll) return [];
    const out = [];
    for (const block of scroll.querySelectorAll('.block-date')) {
      const dateEl = block.querySelector('.chat-date');
      const date = dateEl ? dateEl.innerText.trim() : '';
      let lastSender = '';
      for (const it of block.querySelectorAll('.chat-item')) {
        const me = /(^|\s)me(\s|$)/.test(it.className);
        const sEl = it.querySelector('.message-sender-name-content-wrapper'); // only on the first message of a run
        let sender = sEl ? sEl.innerText.trim() : '';
        if (me) lastSender = ''; else if (sender) lastSender = sender; else sender = lastSender;
        const tEl = it.querySelector('.card-send-time__sendTime'); // only on the last message of a run
        const texts = [...it.querySelectorAll('[data-component="message-text-content"]')].map(t => t.innerText.trim()).filter(Boolean);
        const quote = it.querySelector('.message-quote-fragment__title');
        let type = 'text';
        let content = texts.join(' / ');
        if (!content) {
          const raw = it.innerText;
          if (it.querySelector('[class*="sticker"]')) type = 'sticker';
          else if (it.querySelector('video, [class*="video"]')) type = 'video';
          else if (it.querySelector('[class*="file-message"], [class*="file"]')) type = 'file';
          else if (it.querySelector('img[class*="img-msg"], [class*="image"], [class*="photo"], [class*="img-"]')) type = 'image';
          else if (it.querySelector('[class*="link"]')) type = 'link';
          else if (/thu hồi/i.test(raw)) type = 'recalled';
          else if (it.querySelector('[class*="call"]')) type = 'call';
          else type = 'other';
          content = raw.split('\n').map(s => s.trim())
            .filter(s => s && s.length > 1 && !NOISE.has(s) && !/^([01]?\d|2[0-3]):[0-5]\d$/.test(s) && !/^\d+$/.test(s) && s !== sender)
            .join(' ').slice(0, 200);
        }
        out.push({ date, time: tEl ? tEl.innerText.trim() : '', me, sender: me ? '' : sender, quoteOf: quote ? quote.innerText.trim() : '', type, content: content.slice(0, 600) });
      }
    }
    return out.slice(-n);
  };

  // z.messages only sees what is loaded. The real scroll box is the parent of #messageViewScroll, so scroll that
  // one up until the count stops growing, then return to the newest message. Measured 2026-11-06: 15 -> 28 messages.
  z.loadOlder = async (rounds = 30) => {
    const inner = document.querySelector('#messageViewScroll');
    if (!inner) return 0;
    let box = inner;
    while (box && !(/auto|scroll/.test(getComputedStyle(box).overflowY) && box.scrollHeight > box.clientHeight + 2)) box = box.parentElement;
    const count = () => inner.querySelectorAll('.chat-item').length;
    if (!box) return count();
    let stable = 0, last = count();
    for (let i = 0; i < rounds && stable < 5; i++) {
      box.scrollTop = 0; await sleep(450);
      const c = count();
      stable = c === last ? stable + 1 : 0;
      last = c;
    }
    box.scrollTop = box.scrollHeight;
    return last;
  };

  // Filter z.targets with the private skip list (du-lieu-rieng/zalo/danh-sach-bo-qua.json), before any chat is opened,
  // so family, bots, promotional accounts and club groups are never marked "seen".
  // Matching keeps accents (NFC, lower case): with accents stripped, a generic entry like «thông báo» can skip
  // a made-up contact name sharing the same ASCII letters, and the keyword «hỏi» can fire on «hội».
  // A list name must match from the start of a word; a keyword must match a whole word («giá» is not «giám»).
  // luon_doc: always open · khong_mo: never open · chi_xem_dong_dau: open only when the list preview has a keyword.
  // Names in no list are opened (they may be new customers).
  z.norm = s => String(s || '').normalize('NFC').toLowerCase().replace(/\s+/g, ' ').trim();
  z.applyList = (cfg = {}) => {
    const esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    const name = x => (typeof x === 'string' ? x : (x && x.ten) || '');
    const re = (x, whole) => new RegExp('(^|[^\\p{L}\\p{N}])' + esc(z.norm(x)) + (whole ? '(?![\\p{L}\\p{N}])' : ''), 'u');
    const has = (n, arr) => (arr || []).some(x => z.norm(name(x)) && re(name(x), false).test(z.norm(n)));
    const kw = (cfg.tu_khoa_mo || []).filter(k => z.norm(k)).map(k => re(k, true));
    const out = { mo: [], chi_xem: [], bo_qua: [] };
    for (const c of z.targets) {
      if (has(c.name, cfg.luon_doc)) out.mo.push(c);
      else if (has(c.name, cfg.khong_mo)) out.bo_qua.push(c);
      else if (has(c.name, cfg.chi_xem_dong_dau)) (kw.some(r => r.test(z.norm(c.preview))) ? out.mo : out.chi_xem).push(c);
      else out.mo.push(c);
    }
    z.targets = out.mo; z.read = [];
    return { mo: out.mo.length, chi_xem: out.chi_xem.map(c => c.name + ' · ' + (c.preview || '').slice(0, 60)), bo_qua: out.bo_qua.length };
  };

  z.runChunk = async (from, to, n = 15) => {
    for (let i = from; i < Math.min(to, z.targets.length); i++) {
      const conv = z.targets[i];
      const r = await z.open(conv);
      z.read[i] = { ...conv, opened: r.ok, why: r.why, msgs: r.ok ? z.messages(n) : [] };
    }
    return z.read.slice(from, to).map((x, k) => `${from + k + 1}. ${x.opened ? 'OK' : 'LỖI'} ${x.time} ${x.msgs.length} tin ${x.why || ''}`);
  };

  // Find a conversation by (part of) its name. Zalo names can be NFC or NFD Unicode, so compare without accents.
  z.strip = s => (s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd').replace(/Đ/g, 'D').replace(/\s+/g, ' ').trim().toLowerCase();
  z.findByName = q => [...(z.lists['Ưu tiên'] || []), ...(z.lists['Khác'] || [])].find(c => z.strip(c.name).includes(z.strip(q)));

  // Images in a chat are blob: URLs; the pane cannot download them or POST them to localhost (both blocked).
  // To read one: draw it on a full-viewport canvas and take a Browser screenshot (the screenshot file is saved
  // under the session's tool-results folder). k = index among images in the open chat; (sx, sy) = top-left of the
  // crop in image pixels; scale 1.5-2 makes small UI text readable. Call z.hideImage() afterwards.
  z.images = () => [...document.querySelectorAll('#messageViewScroll .chat-item img.zimg-el')];
  z.showImage = async (k, sx = 0, sy = 0, scale = 0) => {
    const img = z.images()[k];
    if (!img) return 'no image ' + k;
    img.scrollIntoView({ block: 'center' });
    for (let i = 0; i < 20 && !(img.complete && img.naturalWidth); i++) await sleep(300);
    const s = scale || Math.min(window.innerWidth / img.naturalWidth, window.innerHeight / img.naturalHeight);
    let c = document.getElementById('__zalo_img');
    if (!c) {
      c = document.createElement('canvas'); c.id = '__zalo_img';
      Object.assign(c.style, { position: 'fixed', left: '0px', top: '0px', zIndex: '2147483647' });
      document.documentElement.appendChild(c);
    }
    c.width = window.innerWidth; c.height = window.innerHeight;
    c.style.width = c.width + 'px'; c.style.height = c.height + 'px';
    const g = c.getContext('2d');
    g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); g.imageSmoothingQuality = 'high';
    g.drawImage(img, sx, sy, c.width / s, c.height / s, 0, 0, c.width, c.height);
    await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
    return [img.naturalWidth, img.naturalHeight, +s.toFixed(2)];
  };
  z.hideImage = () => { const c = document.getElementById('__zalo_img'); if (c) c.remove(); return 'hidden'; };

  z.dump = (from, to, cut = 220) => JSON.stringify(z.read.slice(from, to).map((c, k) => ({
    n: from + k + 1, tab: c.tab, group: c.group, pinned: c.pinned, name: c.name, time: c.time,
    msgs: c.msgs.map(m => [m.date, m.time, m.me ? 'CHU' : (m.sender || 'HỌ'), m.type, (m.quoteOf ? '[trả lời ' + m.quoteOf + '] ' : '') + m.content.slice(0, cut)]),
  })));

  // Chat history export: save each Zalo conversation to a local JSON file on this machine.
  // Returns {hoi_thoai, uid, doc_luc, tin:[...]} for the open chat: every message with Zalo's global id
  // (span#mtc-<id>), exact time (div#bb_msg_id_<epoch ms>), side, type and full text. Long links keep the whole
  // URL from a.text-is-link[data-content] (the visible text is cut with «…»). Call z.loadOlder() first.
  // Save with: python3 references/save_zalo_chat.py --file <export.json>
  z.peerUid = () => {
    const scroll = document.querySelector('#messageViewScroll');
    if (!scroll) return '';
    // A group chat has no single peer: the first avatar is just one member, and using it would merge the
    // group into that member's private history file. Group headers show «N thành viên» (measured 13/12/2026).
    const title = (document.querySelector('.threadChat__title') || {}).innerText || '';
    if (/\d+\s*thành viên/.test(title)) return '';
    for (const it of scroll.querySelectorAll('.chat-item')) {
      if (/(^|\s)me(\s|$)/.test(it.className)) continue;
      const im = it.querySelector('img[data-ava-uid]');
      if (im) return im.getAttribute('data-ava-uid');
    }
    for (const q of scroll.querySelectorAll('[data-qid]')) { // my own messages: "<gid>@<cli>_0_<peer uid>"
      const p = (q.getAttribute('data-qid') || '').split('_');
      if (p.length === 3 && p[1] === '0' && /^\d{6,}$/.test(p[2])) return p[2];
    }
    return '';
  };
  z.exportChat = () => {
    const scroll = document.querySelector('#messageViewScroll');
    if (!scroll) return null;
    const tin = [];
    for (const block of scroll.querySelectorAll('.block-date')) {
      const dateEl = block.querySelector('.chat-date');
      const date = dateEl ? dateEl.innerText.trim() : '';
      let lastSender = '';
      for (const it of block.querySelectorAll('.chat-item')) {
        const me = /(^|\s)me(\s|$)/.test(it.className);
        const sEl = it.querySelector('.message-sender-name-content-wrapper');
        let sender = sEl ? sEl.innerText.trim() : '';
        if (me) lastSender = ''; else if (sender) lastSender = sender; else sender = lastSender;
        const bb = it.querySelector('[id^="bb_msg_id_"]');
        const ms = bb ? +bb.id.replace('bb_msg_id_', '') : 0;
        const mtc = it.querySelector('[id^="mtc-"]');
        const textEls = [...it.querySelectorAll('[data-component="message-text-content"]')];
        let content = textEls.map(t => {
          const c = t.cloneNode(true);
          c.querySelectorAll('a.text-is-link[data-content]').forEach(a => { a.textContent = a.getAttribute('data-content'); });
          return c.innerText.trim();
        }).filter(Boolean).join('\n');
        let type = 'text';
        if (!content) {
          const raw = it.innerText;
          if (it.querySelector('[class*="sticker"]')) type = 'sticker';
          else if (it.querySelector('video, [class*="video"]')) type = 'video';
          else if (it.querySelector('[class*="file-message"], [class*="file"]')) type = 'file';
          else if (it.querySelector('img.zimg-el, img[class*="img-msg"], [class*="image"], [class*="photo"]')) type = 'image';
          else if (it.querySelector('[class*="link"]')) type = 'link';
          else if (/thu hồi/i.test(raw)) type = 'recalled';
          else if (it.querySelector('[class*="call"]')) type = 'call';
          else type = 'other';
          content = raw.split(/\s*\n\s*|\s+(?=\/-|:[-()>o])/).map(s => s.trim())
            .filter(s => s && s.length > 1 && !NOISE.has(s) && !/^([01]?\d|2[0-3]):[0-5]\d$/.test(s) && !/^\d+$/.test(s)
              && s !== sender && !/^Đã (nhận|gửi|xem)$/.test(s))
            .join(' ').slice(0, 500);
        }
        const quote = it.querySelector('.message-quote-fragment__title');
        tin.push({
          id: mtc ? mtc.id.replace('mtc-', '') : '', ts: ms ? new Date(ms).toISOString() : '', ngay_hien: date,
          ben: me ? 'chu' : 'ho', nguoi_gui: me ? 'CHU' : sender, loai: type, noi_dung: content,
          tra_loi: quote ? quote.innerText.trim() : '',
        });
      }
    }
    return { hoi_thoai: z.headerName(), uid: z.peerUid(), doc_luc: new Date().toISOString(), tin };
  };

  return 'zalo-reader ready';
})();
