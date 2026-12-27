// Gmail + Outlook web: checks the open email automatically (can be turned off) or with a button.
// With automatic checks off, nothing is sent until the button is clicked.
(() => {
  if (window.top !== window || document.getElementById("spamfinder-host")) return;
  const { CSS, LOGO, el, state, result, buildEmail } = globalThis.SFRender;
  const isGmail = location.hostname === "mail.google.com";
  const MAX_HTML = 150000;

  // ------------------------------------------------------------------ read the open email
  const visible = (n) => n && n.offsetParent !== null && n.getClientRects().length > 0;
  const lastVisible = (sel) => [...document.querySelectorAll(sel)].filter(visible).pop() || null;

  // Outlook "Safe Links" wrap every link; check where it really goes.
  function realHref(href) {
    try {
      const u = new URL(href, location.href);
      if (/safelinks\.protection\.outlook\.com$/i.test(u.hostname) && u.searchParams.get("url")) {
        return u.searchParams.get("url");
      }
      if (u.hostname === "www.google.com" && u.pathname === "/url" && u.searchParams.get("q")) {
        return u.searchParams.get("q");
      }
      return u.href;
    } catch {
      return "";
    }
  }

  // A copy of the body with only text and links kept (no images, styles or scripts).
  function bodyHtml(body) {
    const parts = [];
    const walk = (node) => {
      for (const child of node.childNodes) {
        if (child.nodeType === Node.TEXT_NODE) {
          parts.push(child.textContent.replace(/[<>&]/g, (c) => ({ "<": "&lt;", ">": "&gt;", "&": "&amp;" }[c])));
        } else if (child.nodeType === Node.ELEMENT_NODE) {
          const tag = child.tagName;
          if (["SCRIPT", "STYLE", "IMG", "SVG", "NOSCRIPT"].includes(tag)) continue;
          if (tag === "A" && child.getAttribute("href")) {
            const href = realHref(child.getAttribute("data-saferedirecturl") ? child.href : child.getAttribute("href"));
            parts.push(`<a href="${href.replace(/"/g, "%22")}">`);
            walk(child);
            parts.push("</a>");
          } else {
            walk(child);
            if (["P", "DIV", "BR", "LI", "TR", "TD", "TH", "H1", "H2", "H3"].includes(tag)) parts.push("<br>\n");
          }
        }
        if (parts.length > 20000) return;
      }
    };
    walk(body);
    return parts.join("").slice(0, MAX_HTML);
  }

  function readGmail() {
    const body = lastVisible("div.a3s");
    if (!body) return null;
    const msg = body.closest("div.adn, div.gs") || document;
    const from = msg.querySelector("span.gD[email]") || lastVisible("span.gD[email]");
    const subject = lastVisible("h2.hP");
    return {
      fromName: from ? from.getAttribute("name") || from.textContent : "",
      fromAddr: from ? from.getAttribute("email") : "",
      subject: subject ? subject.textContent : "",
      body,
      files: gmailFiles(body.closest("div.adn") || body.parentElement),
    };
  }

  // Attachment names only. Gmail marks each one as download_url="type:name:address".
  function gmailFiles(msg) {
    const names = [...msg.querySelectorAll("[download_url]")].map((n) => {
      const name = (n.getAttribute("download_url") || "").split(":")[1] || "file";
      try { return decodeURIComponent(name); } catch { return name; }
    });
    return [...new Set(names)];
  }

  function readOutlook() {
    const body = lastVisible('[aria-label="Message body"], [role="document"][aria-label*="Message"], div.allowTextSelection');
    if (!body) return null;
    const pane = body.closest('[role="main"], [data-app-section="ReadingPane"]') || document;
    const subject = pane.querySelector('[role="heading"][aria-level="2"], [role="heading"]');
    let fromName = "", fromAddr = "";
    const sender = [...pane.querySelectorAll("[title*='@'], [aria-label*='@']")].find(visible);
    if (sender) {
      const raw = sender.getAttribute("title") || sender.getAttribute("aria-label") || "";
      const m = raw.match(/[\w.+-]+@[\w-]+(\.[\w-]+)+/);
      fromAddr = m ? m[0] : "";
      fromName = (sender.textContent || "").replace(fromAddr, "").replace(/[<>]/g, "").trim();
    }
    return { fromName, fromAddr, subject: subject ? subject.textContent : "", body };
  }

  // Build a small email (headers + HTML) so SpamFinder can also check the sender and disguised links.
  function currentMessage() {
    const sel = String(window.getSelection() || "").trim();
    if (sel.length > 20) return { text: sel, what: "the text you selected" };
    return emailMessage();
  }

  function emailMessage() {
    const mail = isGmail ? readGmail() : readOutlook();
    if (!mail) return null;
    const clean = (s) => String(s || "").replace(/[\r\n]+/g, " ").trim();
    const headers = [];
    if (mail.fromAddr) headers.push(`From: ${clean(mail.fromName) ? `"${clean(mail.fromName).replace(/"/g, "")}" ` : ""}<${clean(mail.fromAddr)}>`);
    headers.push(`Subject: ${clean(mail.subject) || "(no subject)"}`);
    return { text: buildEmail(headers, bodyHtml(mail.body), mail.files), what: "this email" };
  }

  // ------------------------------------------------------------------ UI (closed shadow root)
  const host = document.createElement("div");
  host.id = "spamfinder-host";
  host.style.cssText = "position:fixed;right:20px;bottom:20px;z-index:2147483646;";
  const root = host.attachShadow({ mode: "closed" });
  const style = document.createElement("style");
  style.textContent = CSS + `
    .fab { display:inline-flex; align-items:center; gap:8px; padding:9px 14px 9px 9px; border-radius:999px; cursor:pointer;
      border:1px solid rgba(255,122,46,.45); background:#0b0b0d; color:#ffd2b3; font: 500 13px/1 Inter,"Segoe UI",system-ui,sans-serif;
      box-shadow: 0 10px 30px -10px rgba(255,106,31,.7), 0 2px 8px rgba(0,0,0,.4); transition: transform .2s, box-shadow .3s; }
    .fab:hover { transform: translateY(-1px); box-shadow: 0 14px 40px -10px rgba(255,106,31,.9), 0 2px 8px rgba(0,0,0,.4); }
    .fab .sf-logo { width:22px; height:22px; border-radius:999px; }
    .fab .sf-logo svg { width:12px; height:12px; }
    .fab.danger { border-color:#ff6159; background:#3a0f0d; color:#ffb4ae; }
    .fab.spam { border-color:rgba(255,97,89,.6); color:#ffb4ae; }
    .fab.caution { border-color:rgba(245,177,76,.6); color:#f8d39a; }
    .fab.safe { border-color:rgba(62,207,142,.6); color:#9de8c4; }
    .auto { position:relative; margin-top:12px; }
    .wrap { display:flex; flex-direction:column; align-items:flex-end; gap:10px; }
    .panel { width:360px; max-height:min(620px, calc(100vh - 100px)); overflow:auto; padding:16px; border-radius:16px;
      background: radial-gradient(360px 180px at 50% -40px, rgba(255,106,31,.16), transparent 70%), #050506;
      border:1px solid rgba(255,255,255,.12); box-shadow: 0 30px 80px -20px rgba(0,0,0,.8), 0 0 0 1px rgba(0,0,0,.4); }
    .panel[hidden] { display:none; }
    .x { margin-left:auto; appearance:none; border:0; background:none; color:#a1a1aa; font-size:20px; line-height:1; cursor:pointer;
      width:28px; height:28px; border-radius:8px; }
    .x:hover { color:#fff; background: rgba(255,255,255,.06); }
    .body { margin-top:12px; }
    .note { margin-top:12px; }
    .hide { margin-left:6px; appearance:none; border:0; background:none; color:#6b6b75; cursor:pointer; font-size:12px; text-decoration:underline; }
  `;
  const wrap = el("div", "sf wrap");
  const panel = el("section", "panel");
  panel.hidden = true;
  panel.setAttribute("role", "dialog");
  panel.setAttribute("aria-label", "SpamFinder result");
  const head = el("div", "sf-head");
  const logo = el("span", "sf-logo");
  logo.innerHTML = LOGO; // constant markup
  const close = el("button", "x", "×");
  close.type = "button";
  close.setAttribute("aria-label", "Close SpamFinder");
  head.append(logo, el("span", "sf-title", "SpamFinder"), close);
  const body = el("div", "body");
  const note = el("p", "note sf-small sf-muted", "Sent only to SpamFinder to check, and not stored. A second opinion, not a guarantee.");
  const hide = el("button", "hide", "Hide button on this page");
  hide.type = "button";
  note.append(hide);
  body.setAttribute("aria-live", "polite");
  const autoRow = el("label", "sf-toggle auto");
  const autoBox = el("input");
  autoBox.type = "checkbox";
  const autoText = el("span");
  autoText.append(el("b", "", "Check emails automatically"), el("small", "", "Each email you open is sent to SpamFinder to be checked."));
  autoRow.append(autoBox, el("span", "sf-switch"), autoText);
  panel.append(head, body, autoRow, note);

  const fab = el("button", "fab");
  fab.type = "button";
  fab.setAttribute("aria-label", "Check this email with SpamFinder");
  const fabLogo = el("span", "sf-logo");
  fabLogo.innerHTML = LOGO;
  const fabText = el("span", "", "Check this email");
  fab.append(fabLogo, fabText);
  wrap.append(panel, fab);
  root.append(style, wrap);
  document.documentElement.append(host);

  // ------------------------------------------------------------------ checking
  const alive = () => Boolean(chrome.runtime && chrome.runtime.id); // false once the extension is reloaded
  const answers = new Map(); // email -> result, kept in memory only, so going back to an email doesn't send it again
  let auto = false; // set from the saved setting below; on unless the person turned it off
  let current = null; // the email on screen
  let page = 0; // changes with the email, so an old answer is never shown for a new one
  let busy = false;

  function setFab(r) {
    const tone = r ? (r.promo && r.level === "spam" ? "caution" : r.level) : "";
    fab.className = `fab ${tone}`;
    // "Looks safe · Tickets & travel", but a warning keeps its number: "Likely a scam · 98%".
    const kind = r && r.category && !["scam", "spam", "suspicious"].includes(r.category.id) ? r.category.label : "";
    fabText.textContent = r ? `${r.level_label} · ${kind || `${r.risk}%`}` : "Check this email";
    fab.setAttribute("aria-label", r ? `SpamFinder: ${r.level_label}${kind ? `, ${kind}` : ""}, ${r.risk}% risk. Open or close the details` : "Check this email with SpamFinder");
  }

  function reset() {
    page += 1;
    busy = false;
    panel.hidden = true;
    body.replaceChildren();
    setFab(null);
  }

  function showAnswer(r) {
    body.replaceChildren(result(r));
    setFab(r);
  }

  async function check(msg, key) {
    busy = true;
    const mine = page;
    const show = (node) => { if (mine === page) body.replaceChildren(node); };
    body.replaceChildren(state("working", `Checking ${msg.what}…`));
    const slow = setTimeout(() => show(
      state("working", "Waking up the checker. The first check after a quiet spell can take up to a minute.")), 6000);
    try {
      const res = await chrome.runtime.sendMessage({ type: "analyze", text: msg.text });
      if (res && res.ok) {
        if (key) {
          answers.set(key, res.result);
          if (answers.size > 50) answers.delete(answers.keys().next().value);
        }
        if (mine === page) {
          body.replaceChildren(result(res.result));
          setFab(key ? res.result : null);
        }
      } else {
        show(state("error", (res && res.error) || "Something went wrong."));
      }
    } catch {
      show(state("error", "SpamFinder was updated. Reload this page and try again."));
    } finally {
      clearTimeout(slow);
      if (mine === page) busy = false;
    }
  }

  // The button: check now, or open and close the answer that is already there.
  function clicked() {
    const selected = String(window.getSelection() || "").trim().length > 20;
    if (!selected && !panel.hidden && !busy) {
      panel.hidden = true;
      return;
    }
    panel.hidden = false;
    close.focus();
    if (busy) return;
    if (!selected && current && answers.has(current)) {
      showAnswer(answers.get(current));
      return;
    }
    const msg = currentMessage();
    if (!msg) {
      body.replaceChildren(state("error", "Open an email first, or select the text you want to check."));
      return;
    }
    check(msg, selected ? null : current);
  }

  // ------------------------------------------------------------------ automatic checks
  // Which email is open, and how much of it has loaded so far.
  function openEmail() {
    const mail = isGmail ? readGmail() : readOutlook();
    const text = mail ? (mail.body.textContent || "").trim() : "";
    if (!text) return null;
    const id = mail.body.closest("[data-legacy-message-id], [data-message-id]");
    const key = id ? id.getAttribute("data-legacy-message-id") || id.getAttribute("data-message-id")
      : [mail.fromAddr, mail.subject, text.slice(0, 300)].join("|");
    return { key, loaded: `${key}|${mail.fromAddr}|${text.length}|${(mail.files || []).length}` };
  }

  // Emails the person wrote themselves are never checked automatically.
  const ownMail = () => /[#/](sent|drafts?|scheduled|outbox|sentitems)([/?]|$)/i.test(location.pathname + location.hash);

  let lastLoaded = "";
  let gone = 0;
  let handled = null; // the email already checked (or closed), so it isn't opened again and again
  function tick() {
    if (!alive()) { clearInterval(timer); return; }
    if (document.hidden) return;
    const mail = openEmail();
    if (!mail) {
      gone += 1;
      lastLoaded = "";
      if (gone === 2 && current) { current = null; handled = null; reset(); }
      return;
    }
    gone = 0;
    if (mail.key !== current) { current = mail.key; handled = null; reset(); }
    const ready = mail.loaded === lastLoaded; // unchanged since the last look: finished loading
    lastLoaded = mail.loaded;
    if (!ready || !auto || busy || handled === current || ownMail()) return;
    handled = current;
    panel.hidden = false; // the keyboard focus stays in the mail app
    if (answers.has(current)) showAnswer(answers.get(current));
    else check(emailMessage(), current);
  }
  const timer = setInterval(tick, 600);

  chrome.storage.sync.get({ autoCheck: true }).then((s) => { auto = autoBox.checked = s.autoCheck !== false; });
  chrome.storage.onChanged.addListener((changes, area) => {
    if (area !== "sync") return;
    if (changes.autoCheck) auto = autoBox.checked = changes.autoCheck.newValue !== false;
    if (changes.onlineCheck) answers.clear(); // the answers would now be different
  });
  autoBox.addEventListener("change", () => {
    auto = autoBox.checked;
    chrome.storage.sync.set({ autoCheck: auto });
  });

  fab.addEventListener("click", clicked);
  close.addEventListener("click", () => { panel.hidden = true; fab.focus(); });
  hide.addEventListener("click", () => { clearInterval(timer); host.remove(); });
  root.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !panel.hidden) { panel.hidden = true; fab.focus(); }
  });
})();
