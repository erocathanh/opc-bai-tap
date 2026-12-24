// zalo-tools.js — every Zalo command of this skill in one file: window.__zalo reads, window.__zs opens the right chat, fills the box and
// checks before and after each message. Load the whole file once per page load on https://chat.zalo.me/ inside the browser pane of the
// Claude desktop app; it must return 'zalo-tools ready'. A page reload or an app restart wipes it: load it again.
// Nothing in here presses Return. Only the Return key of the computer tool sends a message.

// zalo-reader.js — read-only helpers for chat.zalo.me, run inside the Claude desktop built-in browser
// via mcp__Claude_Browser__javascript_tool. Paste the whole file once per page load; it defines
// window.__zalo with the functions below. Nothing here sends a message or clicks "Đồng bộ".
// Built for the Vietnamese screen of chat.zalo.me (DOM class names may change; check selectors first if a step returns 0).
//
// Usage, one javascript_tool call each (the tool times out at 45 s, so read in chunks of 6):
//   1. (paste this file)
//   2. await __zalo.collect('Ưu tiên')            -> number of conversations found in that tab
//   3. await __zalo.collect('Khác')               -> same for the "Khác" tab (strangers, OA, big groups)
//   4. __zalo.pickTargets(20, 7)                  -> 20 newest in "Ưu tiên" + private chats in "Khác" newer than 7 days
//   5. __zalo.applyList(<text of the skip list>)  -> takes out what must never be opened; { khong_mo: [] } when there is no list yet
//   6. __zalo.preview(), then __zalo.keep([0, 2]) -> the list lines, nothing opened; keep only the numbers that are surely customers
//   7. await __zalo.runChunk(0, 6), (6, 12) ...   -> one status line per conversation, up to the number keep() returned
//   8. __zalo.dump(0, 12), (12, 24) ...           -> compact JSON for analysis (contains real names: keep it local)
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

  // Hide passwords people paste into a chat (remote-control codes, app logins) before any text leaves the page.
  // Only the value after «mật khẩu: …», «password: …», «pass: …», «mk: …», «pwd = …» goes; links such as Zoom's ?pwd= stay whole.
  z.mask = s => {
    const t = (s || '').normalize('NFC');
    const m = t.replace(/(^|[^\p{L}\p{N}?&])(mật\s*khẩu|mat\s*khau|password|passcode|pass|pwd|mk)(\s*[:：=]\s*)([^\s,;]+)/giu, '$1$2$3[CHE]');
    const FILL = '(?:wifi|zalo|facebook|fb|email|gmail|app|web|máy|nhà|của|em|anh|chị|mình|tôi|mới|cũ|là|la|is)';
    const loose = new RegExp('(^|[^\\p{L}\\p{N}?&])(mật\\s*khẩu|mat\\s*khau|password|passcode|pass|pwd)(\\s+(?:' + FILL + '\\s+){0,4})([^\\s,;]+)', 'giu');
    const code = w => w.length >= 4 && (/\d/.test(w) || /[@#$!%^&*]/.test(w) || /\p{Ll}\p{Lu}/u.test(w)); // looks like a password, not a word
    const k = m.replace(loose, (all, a, b, c, w) => code(w) && w !== '[CHE]' ? a + b + c + '[CHE]' : all);
    return k === t ? s || '' : k;
  };

  // The conversation list is virtual and re-renders late: 0.9 to 1.0 s after a scroll while the browser pane is hidden.
  // A short fixed wait reads stale rows and skips chats, often the newest ones at the top. So wait until the rendered rows cover the scroll box.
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
          preview: z.mask(norm(body ? body.innerText : '')).slice(0, 160),
          // Unread messages: a counter badge or the bold «--unread» line (a reaction alone is not counted).
          // «conv-unread-react» marks reactions only.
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
    z.read = []; z.kept = false;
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
    z.lastOpened = ok ? { id: conv.id, name: conv.name, group: !!conv.group, at: Date.now() } : null;
    return { ok, why: ok ? '' : 'header=' + z.headerName().slice(0, 20) };
  };

  // A voice message. Zalo writes its words under a divider once its own button has been pressed (measured 24/12/2026).
  const voiceBusy = v => !!v.querySelector('[class*="processing-voice-to-text"]');
  const voiceWords = v => { const line = !voiceBusy(v) && v.querySelector('hr.z-divider'); return line && line.nextElementSibling ? norm(line.nextElementSibling.innerText) : ''; };
  const voiceLength = v => norm((v.querySelector('[class*="meta-duration"]') || {}).innerText);
  const voiceContent = v => voiceWords(v) || `[tin thoại ${voiceLength(v)}, chưa chuyển thành chữ: await __zalo.voiceText()]`;

  // Presses Zalo's own «voice to text» button under the voice messages now on screen and waits for the words. Sends nothing.
  // The other side's messages only; voiceText({ mine: true }) takes mine too. One row each, oldest first: { time, length, text },
  // or { time, length, why } when there is no text. Never guess what a voice message says from the messages around it.
  z.voiceText = async ({ mine = false, max = 36000 } = {}) => {
    const end = Date.now() + max, rows = [];
    for (const it of document.querySelectorAll('#messageViewScroll .chat-item')) {
      const v = it.querySelector('.voice-message');
      if (!v || (!mine && /(^|\s)me(\s|$)/.test(it.className))) continue;
      const tEl = it.querySelector('.card-send-time__sendTime'), row = { time: tEl ? tEl.innerText.trim() : '', length: voiceLength(v) };
      const busy = () => voiceBusy(v);
      if (!voiceWords(v) && !busy()) {
        const button = v.querySelector('.voice-to-text-entry-point');
        if (!button) { rows.push({ ...row, why: 'NO BUTTON: Zalo does not offer the words of this one, the owner listens to it' }); continue; }
        if (Date.now() > end - 8000) { rows.push({ ...row, why: 'NOT TRIED YET: call voiceText() again' }); continue; }
        button.click(); await sleep(700);
      }
      let quiet = 0; // no words and nothing being worked on: give up after five seconds of that
      while (Date.now() < end && !voiceWords(v) && quiet < 10) { quiet = busy() ? 0 : quiet + 1; await sleep(500); }
      const text = voiceWords(v), said = norm(v.innerText).replace(/^\d{1,2}:\d{2}\s*•?\s*/, '');
      if (!text) rows.push({ ...row, why: busy() ? 'STILL WORKING: call voiceText() again' : 'NO WORDS CAME BACK' + (said ? ', Zalo says «' + said.slice(0, 120) + '»' : '') + ': the owner listens to it' });
      else if (text.length < 90 && /^(Không (thể|nhận|chuyển|có)|Chưa (thể|chuyển)|Đã (có|xảy ra) lỗi|Lỗi)|thử lại/i.test(text)) rows.push({ ...row, why: 'ZALO SAYS «' + text + '»: the owner listens to it' });
      else rows.push({ ...row, text: z.mask(text) });
    }
    return rows;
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
          if (it.querySelector('.voice-message')) type = 'voice';
          else if (it.querySelector('[class*="sticker"]')) type = 'sticker';
          else if (it.querySelector('video, [class*="video"]')) type = 'video';
          else if (it.querySelector('[class*="file-message"], [class*="file"]')) type = 'file';
          else if (it.querySelector('img[class*="img-msg"], [class*="image"], [class*="photo"], [class*="img-"]')) type = 'image';
          else if (it.querySelector('[class*="link"]')) type = 'link';
          else if (/thu hồi/i.test(raw)) type = 'recalled';
          else if (it.querySelector('[class*="call"]')) type = 'call';
          else type = 'other';
          content = type === 'voice' ? voiceContent(it.querySelector('.voice-message')) : raw.split('\n').map(s => s.trim())
            .filter(s => s && s.length > 1 && !NOISE.has(s) && !/^([01]?\d|2[0-3]):[0-5]\d$/.test(s) && !/^\d+$/.test(s) && s !== sender)
            .join(' ').slice(0, 200);
        }
        out.push({ date, time: tEl ? tEl.innerText.trim() : '', me, sender: me ? '' : sender, quoteOf: quote ? quote.innerText.trim() : '', type, content: z.mask(content).slice(0, 600) });
      }
    }
    return out.slice(-n);
  };

  // z.messages only sees what is loaded. The real scroll box is the parent of #messageViewScroll, so scroll that
  // one up until the count stops growing, then return to the newest message.
  // untilMs (optional, epoch ms): stop once the oldest loaded message is at or before that time, so a chat already
  // saved up to then is not scrolled back to its first message on every save.
  z.loadOlder = async (rounds = 30, untilMs = 0) => {
    const inner = document.querySelector('#messageViewScroll');
    if (!inner) return 0;
    let box = inner;
    while (box && !(/auto|scroll/.test(getComputedStyle(box).overflowY) && box.scrollHeight > box.clientHeight + 2)) box = box.parentElement;
    const count = () => inner.querySelectorAll('.chat-item').length;
    if (!box) return count();
    const oldestMs = () => { const b = inner.querySelector('[id^="bb_msg_id_"]'); return b ? +b.id.replace('bb_msg_id_', '') : 0; };
    let stable = 0, last = count();
    for (let i = 0; i < rounds && stable < 5; i++) {
      if (untilMs && oldestMs() && oldestMs() <= untilMs) break;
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
  // a contact whose name has the same plain letters, and the keyword «hỏi» can fire on «hội» (see test-apply-list.js).
  // A list name must match from the start of a word; a keyword must match a whole word («giá» is not «giám»).
  // luon_doc: always open · khong_mo: never open · chi_xem_dong_dau: open only when the list preview has a keyword.
  // A name in both khong_mo and another list stays closed: khong_mo wins.
  // Names in no list stay in z.targets: show z.preview() to the owner and z.keep() only the ones he or she confirms.
  // Any error empties z.targets, so nothing unfiltered can be opened: pick the targets again after fixing the list.
  z.norm = s => String(s || '').normalize('NFC').toLowerCase().replace(/\s+/g, ' ').trim();
  z.readRules = cfg => {
    if (typeof cfg === 'string') {
      try { cfg = JSON.parse(cfg); }
      catch (_) { throw new Error('Danh sách lọc: chuỗi JSON không hợp lệ; chạy lại pickTargets rồi applyList với danh sách đúng.'); }
    }
    const isRecord = value => Object.prototype.toString.call(value) === '[object Object]';
    if (!isRecord(cfg)) throw new Error('Danh sách lọc phải là một đối tượng; chạy lại pickTargets rồi applyList với danh sách đúng.');
    const isString = value => typeof value === 'string';
    const isName = value => isString(value) || (isRecord(value) && isString(value.ten));
    for (const key of ['luon_doc', 'khong_mo', 'chi_xem_dong_dau', 'tu_khoa_mo']) {
      if (!(key in cfg)) continue;
      const entries = cfg[key];
      if (!Array.isArray(entries) || !Array.from(entries).every(key === 'tu_khoa_mo' ? isString : isName)) {
        throw new Error(`Danh sách lọc: trường ${key} sai kiểu hoặc có mục sai kiểu; chạy lại pickTargets rồi applyList với danh sách đúng.`);
      }
    }
    if (!('khong_mo' in cfg)) throw new Error('Danh sách lọc thiếu trường khong_mo; chạy lại pickTargets rồi applyList với danh sách đúng.');
    return cfg;
  };
  z.applyList = cfg => {
    const targets = z.targets;
    z.targets = []; z.read = []; z.kept = false;
    cfg = z.readRules(cfg);
    const esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    const kw = (cfg.tu_khoa_mo || []).filter(k => z.norm(k)).map(k => new RegExp('(^|[^\\p{L}\\p{N}])' + esc(z.norm(k)) + '(?![\\p{L}\\p{N}])', 'u'));
    const out = { mo: [], chi_xem: [], bo_qua: [] };
    for (const c of targets) {
      c.sure = z.hasName(c.name, cfg.luon_doc) || z.hasName(c.name, cfg.chi_xem_dong_dau); // the owner has already said what this chat is
      if (z.hasName(c.name, cfg.khong_mo)) out.bo_qua.push(c);
      else if (z.hasName(c.name, cfg.luon_doc)) out.mo.push(c);
      else if (z.hasName(c.name, cfg.chi_xem_dong_dau)) (kw.some(r => r.test(z.norm(c.preview))) ? out.mo : out.chi_xem).push(c);
      else out.mo.push(c);
    }
    z.targets = out.mo;
    return { mo: out.mo.length, chua_ro: out.mo.filter(c => !c.sure).length, chi_xem: out.chi_xem.map(c => c.name + ' · ' + (c.preview || '').slice(0, 60)), bo_qua: out.bo_qua.length };
  };

  // Plan ranges only. Run each range in its own runChunk call after filtering.
  z.runAll = (size = 6) => {
    if (!Number.isSafeInteger(size) || size < 1) throw new Error('Cỡ đoạn phải là số nguyên dương.');
    const step = Math.min(size, 6), ranges = [];
    for (let from = 0; from < z.targets.length; from += step) ranges.push([from, Math.min(from + step, z.targets.length)]);
    return ranges;
  };

  // What is about to be opened, from the list only: number · ✔ (in the owner's list) or ? (unknown name) · name · time · preview line.
  // Nothing is opened, so nobody sees «đã xem». keep() takes the numbers that may be opened and returns how many chats will be read.
  const listKey = () => z.targets.map(c => `${c.id || ''}|${c.name}|${c.time}`).join('\n');
  z.preview = () => { z.shown = listKey(); return z.targets.map((c, i) => `${i} · ${c.sure ? '✔' : '?'} · ${c.name} · ${c.time} · ${(c.preview || '').slice(0, 80)}`); };
  z.keep = (idx = []) => {
    if (z.shown !== listKey()) throw new Error('LOOK FIRST: call __zalo.preview(), ask the owner about the ? ones, then keep() the numbers of that same list');
    const want = new Set([].concat(idx).map(Number));
    z.targets = z.targets.filter((c, i) => want.has(i)); z.read = []; z.kept = true;
    return z.targets.length;
  };

  z.runChunk = async (from, to, n = 15) => {
    if (!z.kept) throw new Error('NOT CONFIRMED: nothing was opened. Look at __zalo.preview(), ask the owner about the unclear ones, then __zalo.keep([numbers to open])');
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
    // group into that member's private history file. Group headers show «N thành viên».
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
          if (it.querySelector('.voice-message')) type = 'voice';
          else if (it.querySelector('[class*="sticker"]')) type = 'sticker';
          else if (it.querySelector('video, [class*="video"]')) type = 'video';
          else if (it.querySelector('[class*="file-message"], [class*="file"]')) type = 'file';
          else if (it.querySelector('img.zimg-el, img[class*="img-msg"], [class*="image"], [class*="photo"]')) type = 'image';
          else if (it.querySelector('[class*="link"]')) type = 'link';
          else if (/thu hồi/i.test(raw)) type = 'recalled';
          else if (it.querySelector('[class*="call"]')) type = 'call';
          else type = 'other';
          content = type === 'voice' ? voiceContent(it.querySelector('.voice-message')) : raw.split(/\s*\n\s*|\s+(?=\/-|:[-()>o])/).map(s => s.trim())
            .filter(s => s && s.length > 1 && !NOISE.has(s) && !/^([01]?\d|2[0-3]):[0-5]\d$/.test(s) && !/^\d+$/.test(s)
              && s !== sender && !/^Đã (nhận|gửi|xem)$/.test(s))
            .join(' ').slice(0, 500);
        }
        const quote = it.querySelector('.message-quote-fragment__title');
        tin.push({
          id: mtc ? mtc.id.replace('mtc-', '') : '', ts: ms ? new Date(ms).toISOString() : '', ngay_hien: date,
          ben: me ? 'chu' : 'ho', nguoi_gui: me ? 'CHU' : sender, loai: type, noi_dung: z.mask(content),
          tra_loi: quote ? quote.innerText.trim() : '',
        });
      }
    }
    // A group has no peer uid: use its id in the conversation list (g…), so two groups with the same name never
    // share one history file.
    const oid = z.openId();
    const head = (document.querySelector('.threadChat__title') || {}).innerText || '';
    const nhom = oid.startsWith('g') || /\d+\s*thành viên/.test(head);
    const uid = nhom ? (oid.startsWith('g') ? oid : '') : (z.peerUid() || (/^\d+$/.test(oid) ? oid : ''));
    return { hoi_thoai: z.headerName(), uid, nhom, doc_luc: new Date().toISOString(), tin };
  };

  // Id of the open chat as the conversation list knows it (private chat: the peer uid; group: g…). The open row
  // carries «.conv-item.selected». When that row has scrolled out of the virtual list, fall
  // back to the chat z.open() opened last, only while the header still shows it (__zs.openExact clears it).
  z.openId = () => {
    const sel = document.querySelector('#conversationList .conv-item.selected');
    const row = sel && sel.closest('.msg-item');
    const id = row ? row.getAttribute('anim-data-id') || '' : '';
    if (id) return id;
    const lo = z.lastOpened;
    const key = lo ? norm(lo.name).slice(0, 12) : '';
    return lo && key && z.headerName().startsWith(key) ? lo.id : '';
  };

  // Ids are long digit runs, and the tool output hides some of them as card numbers. So ids
  // travel as base 36 behind a «~» (g~… for groups); save_zalo_chat.py and read_zalo_chat.py turn them back.
  z.encId = id => {
    const s = String(id || '');
    const b36 = d => { try { return '~' + BigInt(d).toString(36); } catch (_) { return d; } };
    if (/^\d+$/.test(s)) return b36(s);
    if (/^g\d+$/.test(s)) return 'g' + b36(s.slice(1));
    return s;
  };
  z.findById = enc => {
    for (const t of Object.keys(z.lists)) for (const c of z.lists[t]) if (c.id === enc || z.encId(c.id) === enc) return c;
    return null;
  };

  // Save path. The open chat goes out one page at a time as compact JSON carrying a token;
  // `save_zalo_chat.py --ma <token>` reads that tool result back from this session's transcript, so the text is
  // never pasted into a shell command. o.sau: ISO time of the last stored message (only newer ones are sent);
  // o.tu / o.so: page start and size. A page that is not the last («het»: false) does not move the saved time.
  z.exportCompact = (o = {}) => {
    const e = z.exportChat();
    if (!e) return JSON.stringify({ loi: 'NO CHAT OPEN' });
    const sauMs = o.sau ? Date.parse(o.sau) : 0;
    const all = e.tin.filter(m => !sauMs || !m.ts || Date.parse(m.ts) > sauMs);
    const tu = Math.max(0, o.tu || 0), so = Math.max(1, o.so || 80);
    const ma = o.ma || ('mk' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6));
    return JSON.stringify({
      __mk: ma, v: 1, c: e.hoi_thoai, u: z.encId(e.uid), g: e.nhom ? 1 : 0, r: e.doc_luc, o: 'CHU',
      tong: all.length, tu, het: tu + so >= all.length,
      t: all.slice(tu, tu + so).map(m => [z.encId(m.id), m.ts, m.ben === 'chu' ? 'A' : 'H',
        m.ben === 'chu' ? '' : m.nguoi_gui, m.loai, m.noi_dung, m.tra_loi]),
    });
  };
  // One call per chat: open it from the list by id, load back to the last saved message, export the first page.
  z.openAndExport = async (enc, sau = '', so = 80) => {
    const c = z.findById(enc);
    if (!c) return JSON.stringify({ loi: 'NOT IN LIST: collect again' });
    const r = await z.open(c);
    if (!r.ok) return JSON.stringify({ loi: 'OPEN FAILED ' + r.why });
    await z.loadOlder(30, sau ? Date.parse(sau) : 0);
    if (z.encId(z.openId()) !== z.encId(c.id)) return JSON.stringify({ loi: 'OPEN CHAT ID DIFFERS' });
    return z.exportCompact({ sau, so });
  };

  // Same name rule as applyList (accents kept, a list entry matches from the start of a word).
  z.hasName = (n, arr) => {
    const esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    const name = x => (typeof x === 'string' ? x : (x && x.ten) || '');
    return (arr || []).some(x => z.norm(name(x)) && new RegExp('(^|[^\\p{L}\\p{N}])' + esc(z.norm(name(x))), 'u').test(z.norm(n)));
  };
  // Latest moment a list time label can stand for, so a chat is never judged «nothing new» too early.
  z.lastActivityMs = (t, now = Date.now()) => {
    const DAY = 864e5, d0 = new Date(now); d0.setHours(0, 0, 0, 0);
    const today = d0.getTime();
    let m;
    if (!t || /giây/.test(t)) return now;
    if ((m = t.match(/(\d+)\s*phút/))) return now - +m[1] * 6e4;
    if ((m = t.match(/(\d+)\s*giờ/))) return now - +m[1] * 36e5;
    if (/Hôm qua/i.test(t)) return today;
    if ((m = t.match(/(\d+)\s*ngày/))) return today - (+m[1] - 1) * DAY;
    if ((m = t.match(/(\d+)\s*tuần/))) return now - (+m[1] - 1) * 7 * DAY;
    if ((m = t.trim().match(/^(T[2-7]|CN)$/))) {
      const wd = m[1] === 'CN' ? 0 : +m[1].slice(1) - 1;
      const back = ((new Date(now).getDay() - wd + 7) % 7) || 7;
      return today - (back - 1) * DAY;
    }
    if ((m = t.match(/(\d{1,2})\/(\d{1,2})(?:\/(\d{2,4}))?/))) {
      const y = m[3] ? (+m[3] < 100 ? 2000 + +m[3] : +m[3]) : new Date(now).getFullYear();
      return new Date(y, +m[2] - 1, +m[1]).getTime() + DAY;
    }
    return now;
  };
  // Which customer chats and groups need saving now. index: output of zalo_history_index.py
  // ([[encId, [names], last message ISO, saved ISO], …]); cfg: du-lieu-rieng/zalo/danh-sach-bo-qua.json.
  // In scope: names in luon_doc, or chats already in the store; never a khong_mo name. Reasons:
  //   chua-luu   never saved                    qua-1-ngay  new activity, last save older than one day
  //   co-tin-moi new activity, saved within a day (save it whenever the chat is open anyway)
  // A store entry with no id is matched by name only when that name is unique in the list.
  z.dueForSave = (index = [], cfg = {}, now = Date.now()) => {
    if (typeof index === 'string') index = JSON.parse(index);
    cfg = z.readRules(typeof cfg === 'string' ? cfg : { khong_mo: [], ...cfg });
    const DAY = 864e5, byId = new Map(), byName = new Map(), nameCount = new Map();
    for (const [u, names, last, saved] of index) {
      const e = { u: u || '', names: names || [], last: last || '', saved: saved || last || '' };
      if (e.u) byId.set(e.u, e);
      for (const n of e.names) { const k = z.norm(n); if (!byName.has(k)) byName.set(k, []); byName.get(k).push(e); }
    }
    const rows = [];
    for (const t of Object.keys(z.lists)) for (const c of z.lists[t]) rows.push(c);
    for (const c of rows) nameCount.set(z.norm(c.name), (nameCount.get(z.norm(c.name)) || 0) + 1);
    const out = [];
    for (const c of rows) {
      let e = byId.get(z.encId(c.id)) || null;
      if (!e) {
        const legacy = (byName.get(z.norm(c.name)) || []).filter(x => !x.u);
        if (legacy.length === 1 && nameCount.get(z.norm(c.name)) === 1) e = legacy[0];
      }
      if (z.hasName(c.name, cfg.khong_mo)) continue;
      if (!e && !z.hasName(c.name, cfg.luon_doc)) continue;
      let ly_do;
      if (!e) ly_do = 'chua-luu';
      else {
        const saved = Date.parse(e.saved) || 0;
        if (z.lastActivityMs(c.time, now) <= saved + 6e4) continue; // nothing new since the last save
        ly_do = now - saved > DAY ? 'qua-1-ngay' : 'co-tin-moi';
      }
      out.push({ id: z.encId(c.id), tab: c.tab, nhom: !!c.group, ten: c.name, gio: c.time, chua_doc: !!c.unread, ly_do, sau: e ? e.last : '' });
    }
    const rank = { 'chua-luu': 0, 'qua-1-ngay': 1, 'co-tin-moi': 2 };
    return out.sort((a, b) => rank[a.ly_do] - rank[b.ly_do]);
  };

  // One job at a time: two calls running together fight over the same chat pane and both fail. A call that hit the tool's
  // 45 s limit keeps running in the page, so wait for it instead of calling again.
  for (const k of ['collect', 'runChunk', 'openAndExport', 'voiceText']) {
    const f = z[k];
    z[k] = async (...a) => {
      if (z.busy) throw new Error('BUSY: ' + z.busy + ' is still running. Wait 20 seconds, then call again');
      z.busy = k;
      try { return await f(...a); } finally { z.busy = ''; }
    };
  }

  return 'zalo-reader ready';
})();

// ---- window.__zs: the checks around every message. Everything lives under window.__zs so it never clashes with other helpers on the page.
// Send ONE approved message:
//   __zs.mark() once everything on screen has been read  ->  the owner approves  ->  __zs.allow([approved texts])  ->  __zs.focus(name)
//   ->  await __zs.fill(text)  ->  __zs.before(name, text)  ->  press Return  ->  await __zs.after(name, text)
//   ->  __zs.linkOk(url, text) if it holds a link.
// From focus() or fill() on, Return and Zalo's «Gửi» button are locked: they work once, within 90 seconds after before() said ok,
// for the same chat and the same words, and not if somebody wrote in between.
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
  // span#mtc-<id>. Files and images have no mtc id, so fall back to div#bb_msg_id_<epoch ms>.
  zs.lastIds = (n = 3) => [...document.querySelectorAll('#messageViewScroll .chat-item')].slice(-n).map(e => {
    const me = /(^|\s)me(\s|$)/.test(e.className);
    const m = e.querySelector('[id^="mtc-"]') || e.querySelector('[id^="bb_msg_id_"]');
    return (m ? m.id : '?') + ':' + (me ? 'me' : 'them');
  });
  // mark(): call it once everything on screen has been read and the text for the owner is being written. One mark per chat.
  // changed(): what came in since then: them = new messages of the other side, owner = messages of my account that this page did not send.
  const marks = {}, sentHere = {};
  zs.changed = () => {
    const k = header(), ids = marks[k];
    if (!ids) return { them: null, owner: null };
    const items = [...document.querySelectorAll('#messageViewScroll .chat-item')].slice(-10), now = zs.lastIds(10), sent = [...(sentHere[k] || [])];
    const fresh = now.map((x, i) => ({ x, el: items[i] })).filter(r => !ids.includes(r.x));
    // Zalo gives a sent message a new id after a moment, so my own messages are known by their words.
    const byAI = el => { const w = nfc(textOf(el)); return sent.some(s => w === s || (s.length > 60 && w.startsWith(s.slice(0, 60)))); };
    return { them: fresh.filter(r => /:them$/.test(r.x)).length, owner: fresh.filter(r => /:me$/.test(r.x) && !byAI(r.el)).length };
  };
  zs.mark = () => {
    const k = header(), was = zs.changed();
    marks[k] = zs.lastIds(10); sentHere[k] = new Set();
    return { chat: k, marked: marks[k].length, owner: was.owner || 0 };
  };
  // The owner's «gửi» covers exact sentences for one chat. allow([...]) writes them down, before() lets nothing else through.
  // lead = true, for a list of questions: a short answer to what the customer just said may stand in front of a sentence, or alone.
  const allowed = {}, NOTES = ['My Documents', 'Cloud của tôi'];
  zs.allow = (list, lead = false) => {
    const k = header(), add = (Array.isArray(list) ? list : [list]).map(nfc).filter(Boolean);
    if (!k || !add.length) throw new Error('NOTHING WRITTEN DOWN: open the chat first, then pass the approved sentences');
    allowed[k] = add.map(s => ({ s, lead: !!lead })); // the list the owner has just approved, nothing older
    return { chat: k, sentences: allowed[k].length };
  };
  // The owner changed his mind, or wants to see every message from now on: nothing written down stays valid.
  zs.revoke = () => { const k = header(); delete allowed[k]; lock.pass = null; return { chat: k, sentences: 0 }; };
  const used = text => {
    const k = header(), v = nfc(text);
    if (allowed[k]) allowed[k] = allowed[k].filter(x => !(v === x.s || v.endsWith(' ' + x.s)));
  };
  // The lock on sending. From focus() or fill() on, Return in the message box and a click on Zalo's «Gửi» button go through only after
  // before() said ok: same chat, same words, nothing new in the chat, once, within 90 seconds (the app may first ask the owner to allow
  // the key press). A message the owner types himself, without focus() or fill(), is not touched.
  const lock = { armed: false, pass: null, blocked: '', press: null };
  zs.arm = () => { lock.armed = true; lock.pass = null; lock.blocked = ''; lock.press = null; };
  zs.lock = () => ({ armed: lock.armed, pass: !!lock.pass, blocked: lock.blocked });
  const stopped = () => { // '' = may go, otherwise the reason it may not
    const p = lock.pass;
    if (!p) return 'before() was not called';
    if (p.chat !== header()) return 'the chat changed after before()';
    if (p.text !== zs.inputText()) return 'the text changed after before()';
    if (Date.now() >= p.until) return 'more than 90 seconds after before()';
    const c = zs.changed();
    return c.them ? 'a new message came in after before()' : c.owner ? 'the owner wrote in this chat after before()' : '';
  };
  const stop = (e, why) => { e.preventDefault(); e.stopImmediatePropagation(); lock.blocked = why; };
  if (window.__zsKey) window.removeEventListener('keydown', window.__zsKey, true); // the file can be loaded again
  window.__zsKey = e => {
    if (e.key !== 'Enter' || e.shiftKey || e.isComposing || !lock.armed) return;
    const el = input();
    if (!el || !(document.activeElement === el || el.contains(document.activeElement)) || zs.inputText() === '') return;
    const why = stopped(); lock.pass = null;
    if (why) stop(e, why);
  };
  window.addEventListener('keydown', window.__zsKey, true);
  // One press of the mouse is up to five events: the first one decides for all of them. A click() from a script is one event.
  const SEND = '.send-msg-btn, [title^="Gửi"], [title^="Send"]', PRESS = ['pointerdown', 'mousedown', 'pointerup', 'mouseup', 'click'];
  if (window.__zsClick) for (const k of PRESS) window.removeEventListener(k, window.__zsClick, true);
  window.__zsClick = e => {
    if (!lock.armed || !e.target || !e.target.closest || !e.target.closest(SEND)) return;
    if (e.type === 'pointerdown' || !lock.press || Date.now() - lock.press.at > 3000) { lock.press = { why: stopped(), at: Date.now() }; lock.pass = null; }
    const why = lock.press.why;
    if (e.type === 'click') lock.press = null;
    if (why) stop(e, why);
  };
  for (const k of PRESS) window.addEventListener(k, window.__zsClick, true);
  const approved = text => {
    const k = header(), v = nfc(text), list = allowed[k];
    if (NOTES.some(n => sameName(k, n))) return '';
    if (!list) return 'NOT APPROVED YET FOR THIS CHAT: show the owner who gets it and the exact words, wait for «gửi», then __zs.allow([approved sentences])';
    if (list.some(x => x.s === v)) return '';
    const short = s => s.length <= 120 && !/[?\d]|https?:/i.test(s) && !/(?<!\p{L})(giảm giá|miễn phí|khuyến mãi|cam kết|đảm bảo|bảo đảm|hứa|chắc chắn)(?!\p{L})/iu.test(s), hit = list.find(x => v.endsWith(' ' + x.s)), front = hit ? v.slice(0, -hit.s.length).trim() : '';
    if (hit && (/^@[^?]{1,60}$/.test(front) || (hit.lead && short(front)))) return '';
    if (!hit && list.some(x => x.lead) && short(v)) return '';
    return 'NOT AN APPROVED SENTENCE: use the approved words exactly, with at most one short answer in front (no question, number, link or promise). Anything else: show the owner first';
  };
  // The lines now in the message box. A box that was emptied can hold bare text instead of one <div> per line.
  zs.boxRows = () => {
    const el = input(), out = [], text = s => String(s || '').normalize('NFC').replace(/\u00a0/g, ' '); let open = false;
    for (const n of el ? el.childNodes : []) {
      if (n.nodeType === 1 && /^(DIV|P)$/.test(n.tagName)) { out.push(text(n.innerText).replace(/\n+$/, '')); open = false; }
      else if (n.nodeName === 'BR') { if (!open) out.push(''); open = false; }
      else if (n.textContent) { if (open) out[out.length - 1] += text(n.textContent); else out.push(text(n.textContent)); open = true; }
    }
    return out;
  };
  // Empty the message box (cmd+a does not select text in this pane). Nothing is sent.
  zs.clear = () => {
    const el = input();
    if (!el) return { ok: false, why: 'NO MESSAGE BOX' };
    el.focus(); document.execCommand('selectAll'); document.execCommand('delete'); lock.armed = false; lock.pass = null; lock.press = null;
    return { ok: zs.inputText() === '' };
  };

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
    zs.arm(); el.focus();
    const sel = window.getSelection();
    const range = document.createRange();
    range.selectNodeContents(el);
    range.collapse(false);
    sel.removeAllRanges();
    sel.addRange(range);
    return { ok: document.activeElement === el, header: header(), placeholder: zs.placeholder() };
  };

  // The last gate before Return: right chat, right person in the message box, exact approved text, nothing new since the draft.
  zs.before = (name, text) => {
    if (!sameName(header(), name)) throw new Error('WRONG CHAT: ' + header());
    const to = zs.placeholder();
    const bare = s => nfc(s).replace(/[…. ]+$/, ''), who = /tin nhắn tới/i.test(to) ? bare(to.split(/tin nhắn tới/i).pop()) : '';
    if (who && !bare(name).startsWith(who) && !who.startsWith(bare(name))) throw new Error('THE MESSAGE BOX POINTS TO SOMEONE ELSE: ' + to);
    if (zs.partial && zs.partial[header()]) throw new Error('THE NEWEST MESSAGES MAY BE HIDDEN HERE: openSure() again; still full: false, then the owner looks on the phone');
    const c = zs.changed();
    if (c.them === null) throw new Error('NO MARK: read the last messages of this chat, then __zs.mark(). If they change the answer, show the owner the new text');
    if (c.them) throw new Error('NEW MESSAGE SINCE THE DRAFT: read it. If it changes the answer, write it again and show the owner again. Then __zs.mark()');
    if (c.owner) throw new Error('THE OWNER WROTE IN THIS CHAT SINCE THE DRAFT: do not send. Ask the owner whether to go on, then __zs.mark()');
    const no = approved(text);
    if (no) throw new Error(no);
    const v = zs.inputText();
    if (v !== nfc(text)) throw new Error('BOX TEXT DIFFERS FROM APPROVED TEXT: [' + v + ']');
    const el = input();
    if (document.activeElement !== el) el.focus();
    if (document.activeElement !== el) throw new Error('THE MESSAGE BOX IS NOT FOCUSED: do not press Return');
    zs.base = zs.lastIds(10); // after() looks for a message that is not in here
    lock.armed = true; lock.blocked = ''; lock.press = null; lock.pass = { chat: header(), text: v, until: Date.now() + 90000 };
    return { ok: true, header: header(), to, length: v.length };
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

  // After Return: my message (not one in the baseline that before() took) is among the last 10, box empty.
  zs.after = async (name, text, baseline = zs.base || []) => {
    if (lock.blocked) throw new Error('NOT SENT, the lock stopped it: ' + lock.blocked + '. Call before() again, then press Return once');
    const skip = (baseline || []).map(s => String(s).split(':')[0]).filter(Boolean);
    for (let i = 0; i < 25; i++) {
      await sleep(400);
      if (!sameName(header(), name)) throw new Error('WRONG CHAT AFTER SEND: ' + header());
      const el = mine(text, 10, skip);
      if (el && zs.inputText() === '') {
        const tm = el.querySelector('.card-send-time__sendTime');
        (sentHere[header()] = sentHere[header()] || new Set()).add(nfc(text));
        used(text); lock.armed = false; lock.pass = null; lock.press = null;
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

// ---- openSure(): the right chat, with nothing missing. fill(): a whole message, line breaks included.
(() => {
  const nf = s => (s || '').replace(/\u00a0/g, ' ').normalize('NFC');
  const flat = s => nf(s).replace(/\s+/g, ' ').trim();
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const rows = () => __zs.boxRows();
  const toEnd = () => {
    const e = document.querySelector('#richInput'); e.focus();
    const r = document.createRange(); r.selectNodeContents(e.lastElementChild || e); r.collapse(false);
    const s = getSelection(); s.removeAllRanges(); s.addRange(r);
  };
  const line1 = e => flat(nf(e.innerText).split('\n')[0]);
  const free = () => { if (window.__zalo && window.__zalo.busy) throw new Error('BUSY: ' + window.__zalo.busy + ' is still running. Wait 20 seconds, then call again'); };
  // Search results load late: wait, look, try again. Two rows with exactly this name stop everything.
  const find = async (name, part, tries = 3) => {
    let seen = [];
    for (let i = 0; i < tries; i++) {
      __zs.clearSearch(); await sleep(500); await __zs.search(part || name); await sleep(900);
      const all = [...document.querySelectorAll('#searchResultList .conv-item')]; seen = all.map(line1);
      const same = all.filter(e => line1(e) === flat(name) && !/Thành viên/.test(e.innerText));
      if (same.length > 1) { __zs.clearSearch(); throw new Error('TWO CHATS WITH THIS NAME: not opened. Ask the owner to give one of them another nickname in Zalo, then try again'); }
      if (same.length) return { hit: same[0], seen };
    }
    __zs.clearSearch();
    return { hit: null, seen };
  };
  const go = async (hit, name) => {
    if (window.__zalo) window.__zalo.lastOpened = null; // a search click opens another chat than the reader's own open()
    hit.click();
    for (let i = 0; i < 15 && flat(__zs.header()) !== flat(name); i++) await sleep(300);
    await sleep(1200); __zs.clearSearch(); await sleep(300);
    return flat(__zs.header()) === flat(name);
  };
  // Preview line of this chat in the list against the last message on screen: letters and digits only, both masked.
  // full null: the row is not in view or one side is not text, so there is nothing to compare.
  const agrees = name => {
    const rows = [...document.querySelectorAll('#conversationList .msg-item')].filter(e => { const x = e.querySelector('.conv-item-title__name'); return x && flat(x.innerText) === flat(name); });
    const body = rows.length === 1 && rows[0].querySelector('.conv-item-body__main');
    const z = window.__zalo, last = z && z.messages(1)[0];
    if (!body || !last || last.type !== 'text') return { full: null };
    const list = z.mask(flat(body.innerText).replace(/^Bạn: /, '')), key = s => nf(s).replace(/[^\p{L}\p{N}]+/gu, '').slice(0, 24);
    const a = key(list), b = key(last.content);
    if (!a || !b) return { full: null };
    return a.startsWith(b) || b.startsWith(a) ? { full: true } : { full: false, list: list.slice(0, 80), pane: last.content.slice(0, 80) };
  };
  // Open one chat by its exact name. full: false means the pane may still hide the newest messages: `list` is what the list shows,
  // `pane` is the last message on screen. Call openSure once more; still different, then the owner looks on the phone.
  __zs.openSure = async (name, part) => {
    free();
    const z = window.__zalo, t0 = Date.now(), here = () => flat(__zs.header()) === flat(name);
    if (z) z.busy = 'openSure';
    try {
      const was = here(), a = await find(name, part, was ? 1 : 3);
      let reopened = false;
      if (!a.hit && !was) throw new Error('NOT FOUND exactly «' + name + '». Zalo shows ' + a.seen.length + ' (first 5): ' + (a.seen.length ? a.seen.slice(0, 5).map(s => '«' + __zs.mask(s) + '»').join(', ') : 'nobody'));
      if (!was && !(await go(a.hit, name))) throw new Error('WRONG CHAT OPEN: ' + __zs.header());
      __zs.clearSearch();
      if (!was || agrees(name).full === false) {
        for (const note of ['My Documents', 'Cloud của tôi']) {
          if (Date.now() - t0 > 24000) break; // the tool stops waiting at 45 s
          const n = await find(note, note, 1);
          if (!n.hit) continue;
          await go(n.hit, note);
          const c = await find(name, part, 2);
          reopened = !!c.hit && await go(c.hit, name);
          break;
        }
      }
      if (!here()) throw new Error('WRONG CHAT OPEN: ' + __zs.header());
      const seen = agrees(name); (__zs.partial = __zs.partial || {})[__zs.header()] = seen.full === false;
      return { header: __zs.header(), box: __zs.inputText() === '', reopened, ...seen };
    } finally { if (z) z.busy = ''; }
  };
  // Put a whole message in the box, line breaks and blank lines included, then prove the box holds exactly that text.
  // It never sends: press Return with the computer tool, wait 3 seconds, then call __zs.after().
  __zs.fill = async (text) => {
    if (!document.querySelector('#richInput')) throw new Error('NO MESSAGE BOX');
    if (__zs.inputText() !== '') throw new Error('BOX NOT EMPTY');
    __zs.arm(); document.querySelector('#richInput').focus();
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

// ---- replies in a group.
//   openGroup(name, part)   a group row in the search results starts with its member count, so openSure() misses it
//   quote(needle, who)      hover one message that contains `needle`, click «Trả lời», return the mention Zalo put in the box
//   append(rest, whole)     add the approved text after that mention, then prove the box holds exactly `whole`
// Nothing here sends: press Return with the computer tool, wait 3 seconds, then call __zs.after(name, whole, base).
(() => {
  const nf = s => (s || '').replace(/\u00a0/g, ' ').normalize('NFC');
  const flat = s => nf(s).replace(/\s+/g, ' ').trim();
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  __zs.openGroup = async (name, part) => {
    {
      const was = flat(__zs.header()) === flat(name); let hit;
      for (let i = 0; i < (was ? 1 : 3) && !hit; i++) {
        __zs.clearSearch(); await sleep(500); await __zs.search(part || name); await sleep(900);
        const same = [...document.querySelectorAll('#searchResultList .conv-item')].filter(e => {
          const l = nf(e.innerText).split('\n').map(flat);
          return (/^\d+\+?$/.test(l[0]) && l[1] === flat(name)) || (l[0] === flat(name) && !/Thành viên/.test(e.innerText));
        });
        if (same.length > 1) { __zs.clearSearch(); throw new Error('TWO GROUPS WITH THIS NAME: ask the owner which one'); }
        hit = same[0];
      }
      if (!hit && !was) { __zs.clearSearch(); throw new Error('GROUP NOT FOUND'); }
      if (!was) { if (window.__zalo) window.__zalo.lastOpened = null; hit.click(); await sleep(3000); }
      __zs.clearSearch(); await sleep(500);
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
    __zs.arm();
    const rows = () => __zs.boxRows();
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
'zalo-tools ready';
