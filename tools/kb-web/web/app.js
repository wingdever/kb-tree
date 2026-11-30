const state = { tree: null, view: "tree", current: null };

const $ = (id) => document.getElementById(id);

async function api(url) {
  const res = await fetch(url);
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || res.statusText);
  return data;
}

function escapeHtml(text) {
  return String(text)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function safeUrl(url) {
  const raw = url.replaceAll("&amp;", "&").trim();
  if (/^(https?:|#|\/|\.\/|\.\.\/)/i.test(raw)) return raw;
  return "#";
}

function inline(text) {
  let s = escapeHtml(text);
  const codes = [];
  s = s.replace(/`([^`]+)`/g, (_, code) => {
    codes.push(`<code>${code}</code>`);
    return `\u0000CODE${codes.length - 1}\u0000`;
  });
  s = s.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  s = s.replace(/\[([^\]]+)\]\(([^)]+)\)/g, (_, label, url) =>
    `<a href="${safeUrl(url)}" target="_blank" rel="noreferrer">${label}</a>`);
  s = s.replace(/\u0000CODE(\d+)\u0000/g, (_, i) => codes[Number(i)]);
  return s;
}

function mdToHtml(md) {
  const lines = String(md || "").split(/\r?\n/);
  const out = [];
  let para = [];
  let list = null;
  let inCode = false;
  let code = [];

  const flushPara = () => {
    if (para.length) {
      out.push(`<p>${inline(para.join(" "))}</p>`);
      para = [];
    }
  };
  const flushList = () => {
    if (list) {
      out.push(`<${list.tag}>${list.items.map((x) => `<li>${inline(x)}</li>`).join("")}</${list.tag}>`);
      list = null;
    }
  };

  for (const line of lines) {
    if (line.startsWith("```") || line.startsWith("~~~")) {
      flushPara(); flushList();
      if (!inCode) {
        inCode = true;
        code = [];
      } else {
        inCode = false;
        out.push(`<pre><code>${escapeHtml(code.join("\n"))}</code></pre>`);
      }
      continue;
    }
    if (inCode) {
      code.push(line);
      continue;
    }
    if (!line.trim()) {
      flushPara(); flushList();
      continue;
    }
    const h = line.match(/^(#{1,6})\s+(.*)$/);
    if (h) {
      flushPara(); flushList();
      const level = h[1].length;
      const slug = h[2].replace(/[^\w\u4e00-\u9fff-]+/g, "-").replace(/^-+|-+$/g, "");
      out.push(`<h${level} id="${escapeHtml(slug)}">${inline(h[2])}</h${level}>`);
      continue;
    }
    if (/^>\s?/.test(line)) {
      flushPara(); flushList();
      out.push(`<blockquote>${inline(line.replace(/^>\s?/, ""))}</blockquote>`);
      continue;
    }
    const item = line.match(/^\s*[-*]\s+(.*)$/);
    if (item) {
      flushPara();
      if (!list || list.tag !== "ul") {
        flushList();
        list = { tag: "ul", items: [] };
      }
      list.items.push(item[1]);
      continue;
    }
    const num = line.match(/^\s*\d+\.\s+(.*)$/);
    if (num) {
      flushPara();
      if (!list || list.tag !== "ol") {
        flushList();
        list = { tag: "ol", items: [] };
      }
      list.items.push(num[1]);
      continue;
    }
    flushList();
    para.push(line.trim());
  }
  flushPara(); flushList();
  if (inCode) out.push(`<pre><code>${escapeHtml(code.join("\n"))}</code></pre>`);
  return out.join("\n");
}

function renderStats(data) {
  $("stats").textContent = `${data.nodes} 节点 · ${data.questions} 问题 · ${data.edges} 边`;
}

function setView(view) {
  state.view = view;
  document.querySelectorAll(".tabs button").forEach((b) => {
    b.classList.toggle("active", b.dataset.view === view);
  });
  if (view === "tree") renderTree();
  if (view === "list") renderList();
  if (view === "orphans") renderOrphans();
  if (view === "broken") renderBroken();
}

function treeEl(node, depth) {
  const hasChildren = node.children && node.children.length;
  const label = node.node ? node.node.title : node.name;
  const link = node.node
    ? `<a class="side-item node" href="#${encodeURIComponent(node.node.path)}" data-path="${escapeHtml(node.node.path)}">${escapeHtml(label)}</a>`
    : `<span class="side-item">${escapeHtml(label)}</span>`;

  if (!hasChildren) {
    const wrap = document.createElement("div");
    wrap.innerHTML = link;
    return wrap;
  }

  const details = document.createElement("details");
  details.className = "tree";
  details.open = depth < 2;
  const summary = document.createElement("summary");
  summary.innerHTML = escapeHtml(node.name);
  details.append(summary);
  if (node.node) {
    const wrap = document.createElement("div");
    wrap.innerHTML = link;
    details.append(wrap);
  }
  const children = document.createElement("div");
  for (const child of node.children) children.append(treeEl(child, depth + 1));
  details.append(children);
  return details;
}

async function renderTree() {
  if (!state.tree) state.tree = await api("/api/tree");
  const side = $("side");
  side.innerHTML = "";
  for (const child of state.tree.children) side.append(treeEl(child, 0));
  bindSideLinks();
}

function bindSideLinks() {
  document.querySelectorAll(".side-item.node").forEach((a) => {
    a.addEventListener("click", (e) => {
      e.preventDefault();
      e.stopPropagation();
      openNode(a.dataset.path);
    });
  });
}

async function renderList() {
  const data = await api("/api/list");
  const side = $("side");
  side.innerHTML = `<div class="side-item">${data.count} 个节点</div>`;
  for (const item of data.items) {
    const a = document.createElement("a");
    a.className = "side-item node";
    a.href = `#${encodeURIComponent(item.path)}`;
    a.dataset.path = item.path;
    a.textContent = item.title || item.path;
    side.append(a);
  }
  bindSideLinks();
}

async function renderOrphans() {
  const data = await api("/api/orphans");
  const side = $("side");
  side.innerHTML = `<div class="side-item">${data.count} 个零入边节点</div>`;
  for (const item of data.items) {
    const a = document.createElement("a");
    a.className = "side-item node";
    a.href = `#${encodeURIComponent(item.path)}`;
    a.dataset.path = item.path;
    a.textContent = item.title || item.path;
    side.append(a);
  }
  bindSideLinks();
}

async function renderBroken() {
  const data = await api("/api/broken");
  const side = $("side");
  side.innerHTML = `<div class="side-item">${data.count} 条未解析链接</div>`;
  for (const item of data.items) {
    const a = document.createElement("a");
    a.className = "side-item node";
    a.href = `#${encodeURIComponent(item.source)}`;
    a.dataset.path = item.source;
    a.textContent = `${item.term} → ${item.target} (${item.status})`;
    side.append(a);
  }
  bindSideLinks();
}

async function doSearch() {
  const q = $("search").value.trim();
  if (!q) {
    setView("tree");
    return;
  }
  const data = await api(`/api/search?q=${encodeURIComponent(q)}&limit=30`);
  const side = $("side");
  side.innerHTML = `<div class="side-item">${data.results.length} 个结果</div>`;
  for (const item of data.results) {
    const a = document.createElement("a");
    a.className = "side-item node";
    a.href = `#${encodeURIComponent(item.path)}`;
    a.dataset.path = item.path;
    a.innerHTML = `<span class="kind">${escapeHtml(item.matched_section || "正文")}</span>${escapeHtml(item.title)}<br><span class="kind">${escapeHtml(item.snippet || "")}</span>`;
    side.append(a);
  }
  bindSideLinks();
}

function kv(label, value) {
  if (value === undefined || value === null || value === "") return "";
  return `<div class="kv"><b>${escapeHtml(label)}</b><span>${escapeHtml(value)}</span></div>`;
}

function renderMeta(data, section) {
  const fm = data.front_matter || {};
  const links = data.links || [];
  const backlinks = data.backlinks || [];
  const questions = data.questions || [];
  const obj = data.object || {};
  const lists = data.lists || [];
  const unresolved = data.unresolved_links || [];

  $("meta").innerHTML = [
    `<h3>元数据</h3>`,
    kv("路径", data.path),
    ...Object.entries(fm).map(([k, v]) => kv(k, v)),
    `<h3>章节</h3>`,
    ...(data.sections || []).map((s) => kv(`H${s.level}`, `${s.heading} · L${s.line}`)),
    `<h3>问题夹具</h3>`,
    questions.length ? questions.map((q) => `<div class="kv"><b>${escapeHtml(q.section || "")}</b><span>${escapeHtml(q.q)}</span></div>`).join("") : `<div>无</div>`,
    `<h3>出链 / 反链</h3>`,
    `<div>出链 ${links.length} · 反链 ${backlinks.length}</div>`,
    ...links.map((e) => `<div class="kv"><b>${escapeHtml(e.term)}</b><span>${escapeHtml(e.target)}</span></div>`),
    ...(unresolved.length ? unresolved.map((e) => `<div class="kv"><b>${e.status}</b><span>${escapeHtml(e.target)}</span></div>`) : []),
    `<h3>对象坐标</h3>`,
    Object.keys(obj).length ? Object.entries(obj).map(([k, v]) => kv(k, v)).join("") : `<div>无</div>`,
    `<h3>清单</h3>`,
    lists.length ? lists.map((x) => `<div class="kv"><b>${escapeHtml(x.path)}</b><span>${x.rows} 行 · ${escapeHtml((x.groups || []).join(" / "))}</span></div>`).join("") : `<div>无</div>`,
    `<h3>来源</h3>`,
    (data.sources || []).length ? data.sources.map((u) => `<div class="kv"><a href="${safeUrl(u)}" target="_blank" rel="noreferrer">${escapeHtml(u)}</a></div>`).join("") : `<div>无</div>`,
  ].join("");
  if (section) $("meta").prepend(document.createTextNode(""));
}

async function openNode(path) {
  if (!path) return;
  state.current = path;
  $("crumb").textContent = path;
  try {
    const data = await api(`/api/node?path=${encodeURIComponent(path)}`);
    $("content").innerHTML = mdToHtml(data.body);
    renderMeta(data);
    document.querySelectorAll(".side-item.current").forEach((x) => x.classList.remove("current"));
    document.querySelectorAll(`.side-item[data-path="${CSS.escape(path)}"]`).forEach((x) => x.classList.add("current"));
    if (location.hash !== `#${encodeURIComponent(path)}`) {
      history.replaceState(null, "", `#${encodeURIComponent(path)}`);
    }
  } catch (err) {
    $("content").innerHTML = `<p class="empty">加载失败：${escapeHtml(err.message)}</p>`;
  }
}

function init() {
  api("/api/stats").then(renderStats).catch(() => {});
  document.querySelectorAll(".tabs button").forEach((b) => {
    b.addEventListener("click", () => setView(b.dataset.view));
  });
  let timer = null;
  $("search").addEventListener("input", () => {
    clearTimeout(timer);
    timer = setTimeout(doSearch, 220);
  });

  const params = new URLSearchParams(location.search);
  const q = params.get("q") || "";
  const view = params.get("view") || "tree";
  if (q) {
    $("search").value = q;
    doSearch();
  } else {
    setView(view);
  }

  const hashPath = decodeURIComponent(location.hash.slice(1));
  if (hashPath) openNode(hashPath);
}

window.addEventListener("hashchange", () => {
  const path = decodeURIComponent(location.hash.slice(1));
  if (path && path !== state.current) openNode(path);
});

init();
