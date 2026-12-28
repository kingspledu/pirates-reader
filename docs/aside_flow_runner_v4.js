/**
 * Aside Browser REPL — 10-Account Google Flow Wave Runner (v4)
 * - Auto-opens logged-in Google accounts /u/0/ ~ /u/9/ and creates fresh Flow projects
 * - Enforces 6s timeout guard, 2.5~3.8s random jitter, ProseMirror safe input
 * - Monitors top generated media tile ([role="group"] img with naturalWidth >= 500)
 * - Verifies >= 100KB download + SHA-256 deduplication (0% stale/duplicate tile harvests)
 * - Auto-cooldowns tabs for 10 min on Rate Limit toast OR 2 consecutive silent stalls
 */

async function withTimeout(promise, ms, label) {
  return Promise.race([
    promise,
    new Promise((_, rej) => setTimeout(() => rej(new Error(`Timeout ${ms}ms: ${label}`)), ms))
  ]);
}

async function sha256Hex(buffer) {
  const hashBuf = await crypto.subtle.digest('SHA-256', buffer);
  return Array.from(new Uint8Array(hashBuf)).map(b => b.toString(16).padStart(2, '0')).join('');
}

async function open10FlowProjects() {
  const tabs = [];
  for (let u = 0; u < 10; u++) {
    const tab = await openTab(`https://flow.google.com/u/${u}/`, { waitUntil: 'domcontentloaded' });
    tabs.push({ u, tab });
  }
  await sleep(4500);
  for (const item of tabs) {
    try {
      await withTimeout(item.tab.evaluate(() => {
        const np = Array.from(document.querySelectorAll('button')).find(b => /New project|새 프로젝트/i.test(b.textContent || ''));
        if (np) np.click();
      }), 6000, `new_project_u${item.u}`);
    } catch {}
  }
  await sleep(4500);
  globalThis._flowTabs = tabs;
  globalThis._cooldownUntil = {};
  globalThis._silentStrikes = {};
  globalThis._seenHashes = new Set();
  return tabs;
}

async function getTopGeneratedImg(tab) {
  return await withTimeout(tab.evaluate(() => {
    const imgs = Array.from(document.querySelectorAll('[role="group"] img')).filter(i => i.naturalWidth >= 500 && i.src);
    const top = imgs[0] || null;
    const toasts = Array.from(document.querySelectorAll('[role="alert"], [data-sonner-toast]')).map(e => (e.innerText || '').trim()).join(' ');
    const hasRateLimit = /rate limit|high demand|too many|try again later|quota|생성할 수 없|한도|다시 시도|failed/i.test(toasts);
    return { src: top ? top.src : null, w: top ? top.naturalWidth : 0, h: top ? top.naturalHeight : 0, hasRateLimit };
  }), 6000, 'getTopGeneratedImg');
}

async function submitPromptSafe(tab, promptText) {
  const editor = tab.locator('.ProseMirror').first();
  await withTimeout(editor.click({ moveBeforeClick: false, waitAfter: false }), 6000, 'click_editor');
  await sleep(120);
  await tab.keyboard.press('Control+a');
  await tab.keyboard.press('Backspace');
  await tab.keyboard.insertText(promptText);
  await sleep(350);
  const genBtn = tab.locator('button[aria-label="Start generation"], button[aria-label="생성 시작"]').first();
  await withTimeout(genBtn.click({ moveBeforeClick: false, waitAfter: false }), 6000, 'click_generate');
}

async function fetchImageBuffer(tab, imgSrc) {
  const b64 = await withTimeout(tab.evaluate(async (url) => {
    const r = await fetch(url);
    const blob = await r.blob();
    return await new Promise((resolve, reject) => {
      const fr = new FileReader();
      fr.onloadend = () => resolve(fr.result.split(',')[1]);
      fr.onerror = reject;
      fr.readAsDataURL(blob);
    });
  }, imgSrc), 15000, 'fetchImageBuffer');
  return Buffer.from(b64, 'base64');
}

async function runWaveV4(sheets, indices, outDir) {
  await fs.mkdir(outDir, { recursive: true });
  const now = Date.now();
  const healthy = globalThis._flowTabs.filter(t => !(globalThis._cooldownUntil[t.u] > now));
  const active = [];
  let cursor = 0;

  for (const idx of indices) {
    const sh = sheets[idx];
    if (!sh) continue;
    const outFile = path.join(outDir, `${sh.sheet_id}.png`);
    try {
      const st = await fs.stat(outFile);
      if (st.size >= 102400) continue;
    } catch {}
    if (!healthy.length) break;
    const item = healthy[cursor % healthy.length];
    cursor++;
    try {
      const before = await getTopGeneratedImg(item.tab);
      await submitPromptSafe(item.tab, sh.prompt);
      active.push({ idx, sh, item, beforeSrc: before.src, done: false, failed: false });
    } catch {}
    await sleep(2500 + Math.floor(Math.random() * 1300));
  }

  const deadline = Date.now() + 72000;
  while (Date.now() < deadline && active.some(s => !s.done && !s.failed)) {
    await sleep(3000);
    for (const s of active) {
      if (s.done || s.failed) continue;
      try {
        const cur = await getTopGeneratedImg(s.item.tab);
        if (cur.src && cur.src !== s.beforeSrc && cur.w >= 500) {
          const buf = await fetchImageBuffer(s.item.tab, cur.src);
          const hash = await sha256Hex(buf);
          if (buf.length >= 102400 && !globalThis._seenHashes.has(hash)) {
            globalThis._seenHashes.add(hash);
            globalThis._silentStrikes[s.item.u] = 0;
            await fs.writeFile(path.join(outDir, `${s.sh.sheet_id}.png`), buf);
            s.done = true;
          }
        } else if (cur.hasRateLimit) {
          globalThis._cooldownUntil[s.item.u] = Date.now() + 600000;
          s.failed = true;
        }
      } catch {}
    }
  }

  // 2-strike silent-stall auto-cooldown
  for (const s of active.filter(x => !x.done && !x.failed)) {
    const strikes = (globalThis._silentStrikes[s.item.u] || 0) + 1;
    globalThis._silentStrikes[s.item.u] = strikes;
    if (strikes >= 2) {
      globalThis._cooldownUntil[s.item.u] = Date.now() + 600000;
    }
  }

  return {
    saved: active.filter(s => s.done).map(s => s.sh.sheet_id),
    missing: active.filter(s => !s.done).map(s => s.idx)
  };
}
