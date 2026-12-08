// Helpers for driving Google Flow (flow.google.com) through its agent panel from Claude in Chrome.
// Paste the whole file into the Flow project tab with the javascript tool once per page load, then call the functions.
// Every helper returns a short string or array and never throws. Keep each javascript call under ~40 s.
//
// How Flow works now (checked 2026-12-07 on an English-UI account):
//  - Pictures and clips are made by chatting with Flow's agent (right panel, box "What do you want to create?").
//    Agent settings (gear in the panel) → Image defaults: Nano Banana 2.1, 9:16, x2; Video defaults: Veo 3.1 - Lite,
//    9:16, x1; "Confirm before generating" = Always. Pictures cost 0 credits and start without asking.
//  - For a clip, ask the agent for Veo 3.1 - Lite, 9:16, 8 s, the start (and end) frame, and the prompt "exactly, word
//    for word", and to show prompt, frames, model, length and cost before generating. Check its playback, reply "Yes,
//    generate it exactly as shown.", then a permission card "Would you like me to kick off … costing N credits?" with
//    Approve / Always approve in project / Reject appears in its newest reply: use __approve(limit), never "Always".
//  - Submitting the agent box needs a REAL Return key press (computer tool) after __say(...).
//  - Uploads: Flow's own Upload button opens a native picker scripts can't reach. Instead __uploadBox() adds a file
//    input; Claude in Chrome's file_upload puts the files in it; __dropUploads() drops them on the media grid. They show
//    under "Uploads", titled with their file name.
//  - Attach pictures to an agent message as chips with __addRef(title) (asset picker: uploads by file name, generated
//    media by Flow's title), in the order the message names them ("the first attached image", …). The agent can't
//    refer to files by name otherwise.
//  - Downloads: a clip's viewer → "Download media" → 720p "Original size". Files land in ~/Downloads named
//    "<Title with underscores>_<id>.mp4".
//  - Never click "Always approve in project", an upgrade or anything that buys credits.

window.__sleep = (ms) => new Promise((r) => setTimeout(r, ms));
window.__visible = (e) => !!e && e.getBoundingClientRect().width > 0;
window.__NOT_TITLES = ['Favorite', 'Reuse prompt', 'More options'];

// The agent box: put text in it (then press Return with the computer tool).
window.__agentBox = () => [...document.querySelectorAll('flow-creative-agent-prompt-box [role=textbox]')].find(__visible);
window.__say = (text) => {
  const b = __agentBox(); if (!b) return 'NO AGENT BOX (open the agent panel)';
  b.focus(); document.execCommand('selectAll'); document.execCommand('insertText', false, text);
  return 'READY ' + b.innerText.length + ' chars - now press Return';
};

// Is the agent still working? The newest reply as text (icons stripped).
window.__busy = () => __visible(document.querySelector('flow-stop-icon-button'));
window.__lastBubble = () => [...document.querySelectorAll('flow-chat-bubble')].pop();
window.__last = () => {
  const b = __lastBubble(); if (!b) return '';
  return b.innerText.replace(/\n(thumb_up|thumb_down|content_copy|flag|check|close|arrow_forward_ios)\b/g, '').slice(-1500);
};
// Wait (≤ 35 s per call) until the agent stops working; returns its newest reply.
window.__waitAgent = async () => { const t0 = Date.now(); while (Date.now() - t0 < 35000 && __busy()) await __sleep(3000); return (__busy() ? 'STILL WORKING - call again\n' : '') + __last(); };

// Credits named in a cost request ("costing 1,000 credits" → 1000), or null when none is stated.
window.__credits = (text) => { const m = String(text).match(/(\d[\d,]*)\s+credits?\b/i); return m ? +m[1].replace(/,/g, '') : null; };
// The cost request in the agent's newest reply, if any: {credits, text}.
window.__permission = () => {
  const p = __lastBubble()?.querySelector('flow-permission-message'); if (!p) return null;
  return { credits: __credits(p.innerText), text: p.innerText.split('\n')[0].slice(0, 160) };
};
// Approve the newest cost request only if it states a cost and it is ≤ maxCredits (credits left in the job's budget).
window.__approve = (maxCredits) => {
  if (typeof maxCredits !== 'number' || !Number.isFinite(maxCredits)) return 'NO LIMIT GIVEN - do not approve';
  const p = __lastBubble()?.querySelector('flow-permission-message'); if (!p) return 'NO REQUEST in the newest reply';
  const cost = __credits(p.innerText); if (cost === null || Number.isNaN(cost)) return 'NO COST SHOWN - do not approve';
  if (cost > maxCredits) return 'OVER LIMIT: ' + cost + ' credits > ' + maxCredits + ' left';
  const row = [...p.querySelectorAll('[role=radio]')].find((r) => r.querySelector('.option-label')?.innerText.trim() === 'Approve');
  if (!row) return 'NO APPROVE OPTION';
  row.click(); return 'APPROVED ' + cost + ' credits';
};
// Reject the newest cost request (e.g. over the limit, or the playback didn't match).
window.__reject = () => {
  const p = __lastBubble()?.querySelector('flow-permission-message'); if (!p) return 'NO REQUEST';
  const row = [...p.querySelectorAll('[role=radio]')].find((r) => r.querySelector('.option-label')?.innerText.trim() === 'Reject');
  if (!row) return 'NO REJECT OPTION'; row.click(); return 'REJECTED';
};

// Clips still rendering on the grid: ["45% <prompt start>", …]. Empty = all done.
window.__progress = () => [...document.querySelectorAll('flow-pending-tile')].filter((t) => __visible(t) && !t.classList.contains('fading-out')).map((t) => {
  const p = [...t.querySelectorAll('*')].find((e) => e.children.length === 0 && /^\d+%$/.test(e.textContent.trim()));
  return (p ? p.textContent.trim() : '...') + ' ' + t.innerText.replace(/\d+%/, '').trim().slice(0, 50);
});
// Errors Flow shows (failed generation, not enough credits, unusual activity).
window.__errors = () => [...document.querySelectorAll('*')].filter((e) => e.children.length === 0 && /failed|not enough credits|unusual activity|try again later|something went wrong/i.test(e.textContent) && e.textContent.length < 200 && __visible(e)).map((e) => e.textContent.trim()).slice(0, 3);

// Titles of the video tiles on the grid, newest first (open "Videos" in the left list first).
window.__tileTitle = (t) => [...t.querySelectorAll('[aria-label]')].map((a) => a.getAttribute('aria-label')).find((l) => !__NOT_TITLES.includes(l)) || '';
window.__videos = () => [...document.querySelectorAll('flow-video-tile')].filter(__visible).map(__tileTitle);
// Download one clip by its title at 720p (original size). Then: rv.py take <slug> "<title>" clipN.mp4
window.__download = async (title) => {
  const tile = [...document.querySelectorAll('flow-video-tile')].find((t) => __tileTitle(t) === title);
  if (!tile) return 'NOT FOUND: ' + title + ' (open Videos; titles: ' + __videos().join(' | ') + ')';
  (tile.querySelector('img') || tile).click(); await __sleep(2500);
  const dl = [...document.querySelectorAll('button')].find((b) => b.getAttribute('aria-label') === 'Download media' && __visible(b));
  if (!dl) return 'NO DOWNLOAD BUTTON';
  dl.click(); await __sleep(1200);
  const opt = [...document.querySelectorAll('button, [role=menuitem]')].find((b) => __visible(b) && /^720p/.test(b.innerText.trim()));
  if (!opt) return 'NO 720p OPTION';
  opt.click(); await __sleep(4000);
  history.back(); await __sleep(2000);
  return 'downloading 720p: ' + title;
};

// Uploads: 1) __uploadBox(); 2) file_upload (Claude in Chrome) to the input labelled "rv upload input" with absolute
// paths of the job's lock photos; 3) __dropUploads().
window.__uploadBox = () => {
  let inp = document.getElementById('rv-upload');
  if (!inp) {
    inp = document.createElement('input'); inp.type = 'file'; inp.multiple = true; inp.id = 'rv-upload';
    inp.setAttribute('aria-label', 'rv upload input'); inp.style.cssText = 'position:fixed;left:8px;bottom:40px;z-index:99999';
    document.body.appendChild(inp);
  }
  return 'input ready: file_upload to the input labelled "rv upload input", then call __dropUploads()';
};
window.__dropUploads = async () => {
  const inp = document.getElementById('rv-upload'); if (!inp || !inp.files.length) return 'NO FILES in the rv upload input';
  const dt = new DataTransfer(); for (const f of inp.files) dt.items.add(f);
  const target = document.querySelector('cdk-virtual-scroll-viewport') || document.querySelector('mat-sidenav-content');
  if (!target) return 'NO MEDIA GRID';
  const r = target.getBoundingClientRect();
  const at = { bubbles: true, cancelable: true, dataTransfer: dt, clientX: r.left + r.width / 2, clientY: r.top + r.height / 2 };
  for (const t of ['dragenter', 'dragover', 'drop']) { target.dispatchEvent(new DragEvent(t, at)); await __sleep(300); }
  const names = [...inp.files].map((f) => f.name); inp.value = ''; await __sleep(5000);
  return 'dropped ' + names.join(', ') + ' (check the Uploads list)';
};

// Attach pictures to the next agent message, in order. title = an upload's file name or a generated picture's title.
window.__refs = () => [...document.querySelectorAll('flow-creative-agent-prompt-box img')].filter((i) => i.alt === 'Ingredient image').length;
window.__addRef = async (title) => {
  const before = __refs();
  const search = () => [...document.querySelectorAll('input')].find((i) => i.placeholder === 'Search assets' && __visible(i));
  if (!search()) { [...document.querySelectorAll('flow-creative-agent-prompt-box button')].find((x) => x.getAttribute('aria-label') === 'Add ingredients to the prompt box')?.click(); await __sleep(1500); }
  const s = search(); if (!s) return 'NO PICKER';
  Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(s, title);
  s.dispatchEvent(new Event('input', { bubbles: true })); await __sleep(1500);
  const rows = [...document.querySelectorAll('button, [role=option], [role=button], li')].filter((r) => __visible(r) && r.innerText.split('\n')[0].trim() === title);
  if (rows.length !== 1) return 'matches for "' + title + '": ' + rows.length;
  rows[0].click(); await __sleep(900);
  if (__refs() === before) { const add = [...document.querySelectorAll('button')].find((b) => __visible(b) && b.innerText.trim() === 'Add to prompt'); if (add) { add.click(); await __sleep(900); } }
  document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
  return __refs() === before + 1 ? 'ok (' + __refs() + ' attached)' : 'attached ' + __refs();
};
// Remove every attached picture from the agent box.
window.__clearRefs = async () => {
  const x = [...document.querySelectorAll('flow-creative-agent-prompt-box button')].filter((b) => __visible(b) && /^(close|cancel)$/.test(b.innerText.trim()));
  for (const b of x.reverse()) { b.click(); await __sleep(300); if (!__refs()) break; }
  return 'attached ' + __refs();
};
'flow helpers loaded';
