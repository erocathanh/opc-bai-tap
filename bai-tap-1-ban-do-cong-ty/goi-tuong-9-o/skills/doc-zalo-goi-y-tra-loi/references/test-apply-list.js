// test-apply-list.js — offline check of __zalo.applyList: no browser, no Zalo, synthetic names only.
//   node test-apply-list.js                 -> cases against mau-danh-sach-bo-qua.json + collision probes
//   node test-apply-list.js --check <file>  -> only check that a real skip list parses and has the expected shape
// Exit 0 when everything matches, 1 otherwise.
const fs = require('fs');
const path = require('path');

const here = __dirname;
globalThis.window = globalThis;
globalThis.document = {};
eval(fs.readFileSync(path.join(here, 'zalo-reader.js'), 'utf8'));
const z = globalThis.__zalo;

if (process.argv[2] === '--check') {
  const cfg = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
  const name = x => (typeof x === 'string' ? x : (x && x.ten) || '');
  let bad = 0;
  for (const key of ['luon_doc', 'khong_mo', 'chi_xem_dong_dau', 'tu_khoa_mo']) {
    const arr = cfg[key];
    if (!Array.isArray(arr)) { console.log(`HỎNG: thiếu mảng ${key}`); bad++; continue; }
    const empty = arr.filter(x => !name(x).trim()).length;
    if (empty) { console.log(`HỎNG: ${key} có ${empty} mục rỗng`); bad++; }
    console.log(`${key}: ${arr.length} mục`);
  }
  process.exit(bad ? 1 : 0);
}

const cfg = JSON.parse(fs.readFileSync(path.join(here, 'mau-danh-sach-bo-qua.json'), 'utf8'));
const where = (c, conf) => {
  z.targets = [c];
  const r = z.applyList(conf);
  return r.bo_qua ? 'bo_qua' : r.chi_xem.length ? 'chi_xem' : 'mo';
};

const club = 'Câu lạc bộ mẫu';
// [name, preview, expected, why]
const cases = [
  ['Trợ lý ghi chú mẫu', 'đã lưu tệp', 'bo_qua', 'bot ghi chú nội bộ'],
  ['My Documents', 'ghi chú', 'bo_qua', 'ghi chú riêng'],
  ['Nhóm gia đình mẫu'.normalize('NFD'), 'ảnh', 'bo_qua', 'tên dạng tách dấu (NFD) vẫn khớp'],
  ['Sàn thương mại mẫu', 'đơn hàng đã giao', 'bo_qua', 'tài khoản bán hàng'],
  ['MB Bank', 'biến động số dư', 'bo_qua', 'ngân hàng, chữ «Bank» đứng riêng'],
  ['Vietcombank', 'biến động số dư', 'mo', '«bank» dính liền chữ trước: không khớp, mở như tên lạ (biết trước, vô hại)'],
  ['Nhóm sinh hoạt thể thao mẫu', 'lịch tập cuối tuần', 'bo_qua', 'nhóm ngoài công việc'],
  [club, 'chào buổi sáng cả nhà', 'chi_xem', 'nhóm cộng đồng, không có từ khoá'],
  [club, 'Cho em hỏi báo giá thiết kế', 'mo', 'có từ khoá'],
  [club, 'chia sẻ của anh giám đốc', 'chi_xem', '«giám» không phải «giá»'],
  [club, 'cơ hội hợp tác', 'chi_xem', '«hội» không phải «hỏi»'],
  [club, 'giá bao nhiêu ạ', 'mo', '«giá» trọn chữ'],
  ['QUAN TÂM DỊCH VỤ', 'em muốn tư vấn', 'mo', 'luôn đọc, khớp đầu chữ'],
  ['DU AN - Khách hàng A', 'em gửi mặt bằng', 'mo', 'luôn đọc'],
  [club + ' Acme', 'chào cả nhà', 'chi_xem', '«da» trong chữ «Acme» không khớp mục luôn đọc «DA»'],
  ['Người lạ mới', 'cho em hỏi', 'mo', 'tên lạ luôn mở'],
  ['DA 02 - Căn hộ mẫu', 'tiến độ tuần này', 'mo', 'luôn đọc'],
];
// Probes with their own list: entries that collide once accents are stripped.
const probe = { khong_mo: ['Thông báo'], chi_xem_dong_dau: [club], tu_khoa_mo: ['hỏi', 'giá'] };
const probes = [
  ['Thông Bảo', 'chào bạn', 'mo', 'tên người «Thông Bảo» không được khớp mục «Thông báo»'],
  [club, 'cơ hội gặp mặt', 'chi_xem', '«hội» không phải «hỏi»'],
  [club, 'anh giám đốc chia sẻ', 'chi_xem', '«giám» không phải «giá»'],
  [club, 'cho em hỏi giá', 'mo', 'đúng từ khoá'],
];

let fail = 0;
const run = (list, conf, label) => list.forEach(([name, preview, want, why], i) => {
  const got = where({ name, preview, tab: 'Ưu tiên', group: true, time: '' }, conf);
  const ok = got === want;
  if (!ok) fail++;
  console.log(`${ok ? 'ĐÚNG' : 'SAI '} ${label}${i + 1} ${want.padEnd(7)} ${ok ? '' : '(ra ' + got + ') '}· ${why}`);
});
run(cases, cfg, 'ca');
run(probes, probe, 'dò');
// The list may arrive as the text of the file. A broken one must leave nothing to open, and khong_mo wins over luon_doc.
const strict = [
  ['{"khong_mo":[]}', 'mở 1', 'chữ của tệp đúng khuôn'], ['{"khong_mo":', 'dừng 0', 'tệp hỏng giữa chừng'], ['[]', 'dừng 0', 'không phải khuôn danh sách'],
  [{ khong_mo: 'Khách A' }, 'dừng 0', 'khong_mo không phải mảng'], [{}, 'dừng 0', 'thiếu mục khong_mo'], [{ khong_mo: [{ ten: 1 }] }, 'dừng 0', 'tên không phải chữ'],
  [{ khong_mo: [], tu_khoa_mo: [1] }, 'dừng 0', 'từ khoá không phải chữ'], [{ luon_doc: ['Khách A'], khong_mo: ['Khách A'] }, 'mở 0', 'tên nằm ở cả hai danh sách'],
];
strict.forEach(([conf, want, why], i) => {
  z.targets = [{ name: 'Khách A', preview: 'cho em hỏi giá' }];
  let got;
  try { z.applyList(conf); got = 'mở ' + z.targets.length; } catch (e) { got = 'dừng ' + z.targets.length; }
  if (got !== want) fail++;
  console.log(`${got === want ? 'ĐÚNG' : 'SAI '} chữ${i + 1} ${want.padEnd(7)} ${got === want ? '' : '(ra ' + got + ') '}· ${why}`);
});
console.log(fail ? `${fail} ca sai` : `0 ca sai trên ${cases.length + probes.length + strict.length}`);
process.exit(fail ? 1 : 0);
