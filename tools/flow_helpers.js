// Helpers for driving Google Flow (flow.google.com, Vietnamese UI) from Claude in Chrome. Paste the whole file into the
// Flow project tab with the javascript tool once per page load, then call the functions. Learned 2026-11-27:
//  - Submitting a prompt needs a REAL key press: after __ready(...), focus the box and press End then Return with the
//    computer tool (a JS click on "Bắt đầu tạo" is ignored).
//  - Settings (Hình ảnh/Video, 9:16, model, 720p, x1) are clicked in the settings popup ("Điều kiện kích hoạt cài đặt");
//    Flow remembers them per project.
//  - Generated pictures appear in the ingredient picker under the short English title Flow gives them.
//  - Downloads: the row's "Tải xuống" button gives a 1K picture / the clip; for 2K pictures use the viewer's
//    "Tải nội dung nghe nhìn xuống" menu → "2K". Files land in ~/Downloads named after the title.
//  - Never click "Nâng cấp" (upgrade) or anything that buys credits.

window.__sleep = (ms) => new Promise((r) => setTimeout(r, ms));
window.__box = () => [...document.querySelectorAll('[role=textbox]')].find((b) => b.getBoundingClientRect().width > 0);
window.__chips = () => { let p = __box(); for (let i = 0; i < 6; i++) p = p.parentElement; return p.querySelectorAll('flow-ingredient-chip').length; };
window.__btn = (label) => [...document.querySelectorAll('button')].find((b) => b.getAttribute('aria-label') === label && b.getBoundingClientRect().width > 0);
window.__byText = (t) => [...document.querySelectorAll('button')].find((b) => b.textContent.trim() === t && b.getBoundingClientRect().width > 0);
window.__setText = (t) => { const b = __box(); b.focus(); document.execCommand('selectAll'); document.execCommand('insertText', false, t); return b.innerText.length; };
window.__clear = async () => {
  let p = __box(); for (let i = 0; i < 6; i++) p = p.parentElement;
  for (const c of [...p.querySelectorAll('flow-ingredient-chip button')]) { c.click(); await __sleep(300); }
  const b = __box(); b.focus(); document.execCommand('selectAll'); document.execCommand('delete');
  return [__chips(), __box().innerText.trim().length];
};

// Upload a local file as an ingredient. Serve the folder first: `python3 tools/serve_refs.py public/jobs/<slug>/assets`.
window.__upload = async (url, name) => {
  if (!window.__patched) {
    const orig = HTMLInputElement.prototype.click;
    HTMLInputElement.prototype.click = function () { if (this.type === 'file') { if (!this.isConnected) document.body.appendChild(this); window.__captured = this; return; } return orig.call(this); };
    window.__patched = true;
  }
  window.__captured = null;
  __btn('Thêm thành phần vào ô nhập câu lệnh').click(); await __sleep(1200);
  [...document.querySelectorAll('button')].find((b) => b.getBoundingClientRect().width > 0 && b.innerText.includes('Tải nội dung nghe nhìn')).click();
  await __sleep(1000);
  const inp = window.__captured || [...document.querySelectorAll('input[type=file]')].pop();
  const blob = await (await fetch(url)).blob();
  const dt = new DataTransfer(); dt.items.add(new File([blob], name, { type: blob.type || 'image/jpeg' }));
  inp.files = dt.files; inp.dispatchEvent(new Event('change', { bubbles: true }));
  await __sleep(6000);
  return 'uploaded ' + name;
};

// Add an ingredient (an uploaded file by its file name, or a generated picture by its Flow title) to the prompt.
window.__addRef = async (title) => {
  const before = __chips();
  __btn('Thêm thành phần vào ô nhập câu lệnh').click(); await __sleep(1300);
  const s = [...document.querySelectorAll('input')].find((i) => (i.placeholder || '').startsWith('Tìm kiếm') && i.getBoundingClientRect().width > 0);
  Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(s, title);
  s.dispatchEvent(new Event('input', { bubbles: true })); await __sleep(1500);
  const c = [...document.querySelectorAll('button')].filter((b) => b.getBoundingClientRect().width > 0 && b.innerText.trim().split('\n')[0].trim().startsWith(title));
  if (!c.length) return 'not found: ' + title;
  c[0].click(); await __sleep(700);
  if (__chips() === before) { const add = __byText('Thêm vào câu lệnh'); if (add) { add.click(); await __sleep(900); } }
  return __chips() === before + 1 ? 'ok' : 'chips ' + __chips();
};

// Picture prompt with references: refs = titles in order ("the first reference", "the second reference", ...).
window.__ready = async (refs, prompt) => {
  if (__chips() || __box().innerText.trim().length) await __clear();
  for (const r of refs) { const x = await __addRef(r); if (x !== 'ok') return 'REF FAIL ' + r + ': ' + x; }
  __setText(prompt); __box().focus();
  return 'READY (' + refs.length + ' refs) - now press End, Return';
};

// Video clip from a start frame (settings: Video, "Khung hình", 9:16, Omni 1.2 Flash, 720p, 8 s, x1 = 24 credits).
window.__startFrame = async (titlePrefix) => {
  const s = __byText('Bắt đầu'); if (s) { s.click(); await __sleep(1500); }
  const it = [...document.querySelectorAll('button')].filter((b) => b.getBoundingClientRect().width > 0 && b.innerText.trim().startsWith(titlePrefix));
  if (it.length !== 1) return 'frames found: ' + it.length;
  it[0].click(); await __sleep(800);
  const add = __byText('Thêm vào câu lệnh'); if (!add) return 'no add button';
  add.click(); await __sleep(1000); return 'ok';
};
window.__speak = (line, action, who = 'young woman') => `The ${who} looks straight into the camera and says in Vietnamese, in a bright, warm, natural voice with a northern Vietnamese accent, clearly and at a relaxed pace: "${line}" ${action} Casual handheld smartphone feel with very slight camera movement, natural daylight. Only the presenter's voice; no background music, no subtitles, no text on screen.`;
// who = how the presenter is described, e.g. 'young woman', 'young man' (match plan.json's presenter).
window.__clip = async (frameTitle, line, action, who = 'young woman') => {
  const r = await __startFrame(frameTitle); if (r !== 'ok') return 'FRAME FAIL ' + r;
  __setText(__speak(line, action, who)); __box().focus(); return 'READY clip - now press End, Return';
};

// Download the newest take of each clip, in order, from the project page (one call instead of four). lines = a
// distinctive part of each clip's spoken line, clip 1 first. Rows are <flow-batch-info>, newest at the top; each has
// its own "Tải xuống" button. Then: tools/take_download.py <slug> --newest clip1.mp4 clip2.mp4 clip3.mp4 clip4.mp4
window.__downloadClips = async (lines) => {
  const rows = [...document.querySelectorAll('flow-batch-info')].filter((r) => r.getBoundingClientRect().width > 0 && /Omni|giây/.test(r.innerText));
  const out = [];
  for (const [i, line] of lines.entries()) {
    const r = rows.find((x) => x.innerText.includes(line));
    const b = r && [...r.querySelectorAll('button')].find((x) => x.getAttribute('aria-label') === 'Tải xuống');
    if (!b) { out.push(`clip${i + 1}: NOT FOUND`); continue; }
    b.click(); out.push(`clip${i + 1}: downloading`);
    await __sleep(6000); // one at a time, so they finish in order
  }
  return out.join('; ');
};

// Still generating? (percent badges on screen) and any error text.
window.__progress = () => [
  [...document.querySelectorAll('*')].filter((e) => e.children.length === 0 && /^\d+%$/.test(e.textContent.trim()) && e.getBoundingClientRect().width > 0).map((e) => e.textContent.trim()),
  [...document.querySelectorAll('*')].filter((e) => e.children.length === 0 && /không thành công|lỗi|failed|không có đủ tín dụng/i.test(e.textContent) && e.textContent.length < 160).map((e) => e.textContent.trim()).slice(0, 3),
];
'flow helpers loaded';
