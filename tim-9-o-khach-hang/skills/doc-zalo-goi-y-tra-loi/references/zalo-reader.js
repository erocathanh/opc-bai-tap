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
