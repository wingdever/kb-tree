const state = { tree: null, view: "tree", current: null, graph: null, overview: null, group: "gtrees", layoutBeforeGraph: null, mdSource: false, currentNode: null, editing: false, editDraft: "" };

const $ = (id) => document.getElementById(id);

async function api(url) {
  const res = await fetch(url);
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || res.statusText);
  return data;
}

async function apiPost(url, payload) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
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

function codeBlockHtml(lang, text) {
  if (lang === "mermaid") {
    return `<div class="mermaid-block"><div class="mermaid-diagram"></div><details class="mermaid-source"><summary>Mermaid 源码</summary><pre>${escapeHtml(text)}</pre></details></div>`;
  }
  return `<pre><code>${escapeHtml(text)}</code></pre>`;
}

function isTableSep(line) {
  const s = String(line || "").trim();
  if (!s.includes("-")) return false;
  const cells = s.replace(/^\|/, "").replace(/\|$/, "").split("|");
  return cells.length > 0 && cells.every((c) => /^:?-{1,}:?$/.test(c.trim()));
}

function splitRow(line) {
  return String(line).trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map((c) => c.trim());
}

function mdToHtml(md) {
  const lines = String(md || "").split(/\r?\n/);
  const out = [];
  let para = [];
  let list = null;
  let inCode = false;
  let code = [];
  let codeLang = "";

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

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    if (line.startsWith("```") || line.startsWith("~~~")) {
      flushPara(); flushList();
      if (!inCode) {
        inCode = true;
        code = [];
        codeLang = line.replace(/^[`~]+/, "").trim().toLowerCase();
      } else {
        inCode = false;
        out.push(codeBlockHtml(codeLang, code.join("\n")));
        codeLang = "";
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
    if (line.includes("|") && isTableSep(lines[i + 1])) {
      flushPara(); flushList();
      const headers = splitRow(line);
      const aligns = splitRow(lines[i + 1]).map((c) =>
        c.startsWith(":") && c.endsWith(":") ? "center" : c.endsWith(":") ? "right" : "left");
      const rows = [];
      i += 2;
      while (i < lines.length && lines[i].includes("|") && lines[i].trim()) {
        rows.push(splitRow(lines[i]));
        i++;
      }
      i--;
      const head = headers.map((h, j) => `<th style="text-align:${aligns[j] || "left"}">${inline(h)}</th>`).join("");
      const body = rows.map((r) => `<tr>${headers.map((_, j) => `<td style="text-align:${aligns[j] || "left"}">${inline(r[j] || "")}</td>`).join("")}</tr>`).join("");
      out.push(`<table><thead><tr>${head}</tr></thead><tbody>${body}</tbody></table>`);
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
  if (inCode) out.push(codeBlockHtml(codeLang, code.join("\n")));
  return out.join("\n");
}

let mermaidSeq = 0;
function renderMermaidBlocks() {
  if (state.mdSource) return;
  document.querySelectorAll("#content .mermaid-block:not([data-rendered])").forEach((block) => {
    block.dataset.rendered = "1";
    const holder = block.querySelector(".mermaid-diagram");
    const source = block.querySelector("pre").textContent;
    if (!window.mermaid) {
      holder.textContent = "Mermaid 未加载，展开下方查看源码";
      block.querySelector("details").open = true;
      return;
    }
    const id = `kb-mermaid-${++mermaidSeq}`;
    Promise.resolve(window.mermaid.render(id, source))
      .then(({ svg, bindFunctions }) => {
        holder.innerHTML = svg;
        if (bindFunctions) bindFunctions(holder);
      })
      .catch((err) => {
        holder.textContent = `Mermaid 渲染失败：${err && err.message ? err.message : err}`;
        block.querySelector("details").open = true;
      });
  });
}

function renderContent() {
  const data = state.currentNode;
  if (!data || state.editing) return;
  $("content").innerHTML = state.mdSource
    ? `<pre class="md-source">${escapeHtml(data.body)}</pre>`
    : mdToHtml(data.body);
  $("md-toggle").textContent = state.mdSource ? "查看渲染" : "查看原文";
  $("md-toggle").setAttribute("aria-pressed", String(state.mdSource));
  renderMermaidBlocks();
}

function setEditing(on) {
  state.editing = on;
  $("reader").classList.toggle("editing", on);
  $("editor").hidden = !on;
  $("md-toggle").hidden = on;
  $("edit-btn").hidden = on;
  $("cancel-btn").hidden = !on;
  $("save-btn").hidden = !on;
  if (!on) $("edit-status").textContent = "";
}

function beginEdit() {
  if (!state.currentNode) return;
  state.editDraft = state.currentNode.body;
  $("editor").value = state.editDraft;
  setEditing(true);
  $("editor").focus();
}

function endEdit() {
  if (hasUnsavedEdit() && !confirm("放弃未保存的修改？")) return;
  setEditing(false);
  renderContent();
}

function hasUnsavedEdit() {
  return state.editing && $("editor").value !== state.editDraft;
}

async function saveEdit() {
  const data = state.currentNode;
  if (!data) return;
  $("save-btn").disabled = true;
  $("edit-status").textContent = "保存中…";
  try {
    await apiPost("/api/node", { path: data.path, body: $("editor").value });
    state.editDraft = $("editor").value;
    state.editing = false;
    setEditing(false);
    await openNode(data.path);
    $("edit-status").textContent = "已保存";
    setTimeout(() => {
      if ($("edit-status").textContent === "已保存") $("edit-status").textContent = "";
    }, 2500);
  } catch (err) {
    $("edit-status").textContent = `保存失败：${err.message}`;
  } finally {
    $("save-btn").disabled = false;
  }
}

function renderStats(data) {
  $("stats").textContent = `${data.nodes} 节点 · ${data.questions} 问题 · ${data.edges} 边`;
}

function setView(view) {
  const prev = state.view;
  state.view = view;
  document.querySelectorAll(".activity-btn").forEach((b) => {
    const active = b.dataset.view === view;
    b.classList.toggle("active", active);
    if (active) b.setAttribute("aria-current", "page");
    else b.removeAttribute("aria-current");
  });
  const isGraph = view === "graph";
  const isOverview = view === "overview";
  const isAsk = view === "ask";
  const isCanvas = isGraph || isOverview;
  if (isCanvas && prev !== "graph" && prev !== "overview") {
    state.layoutBeforeGraph = {
      sidebar: $("sidebar").classList.contains("collapsed"),
      meta: $("meta").classList.contains("collapsed"),
    };
    setSidebarState(true, true);
  } else if (!isCanvas && (prev === "graph" || prev === "overview") && state.layoutBeforeGraph) {
    setSidebarState(state.layoutBeforeGraph.sidebar, state.layoutBeforeGraph.meta);
    state.layoutBeforeGraph = null;
  }
  $("group-bar").hidden = !isCanvas;
  $("crumb").hidden = isCanvas || isAsk;
  $("graph-head").hidden = !isGraph;
  $("reader").hidden = isCanvas || isAsk;
  $("graph").hidden = !isGraph;
  $("overview").hidden = !isOverview;
  $("ask").hidden = !isAsk;
  if (isAsk) $("crumb").textContent = "知识库问答";
  if (view === "tree") renderTree();
  if (view === "list") renderList();
  if (view === "orphans") renderOrphans();
  if (view === "broken") renderBroken();
  if (isOverview) renderOverview();
  if (isGraph) renderGraph();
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

// ---- 图谱 ----
const TREE_STYLE = {
  "gtrees/formal-structure": { stroke: "#d97706", fills: ["#fff7ed", "#ffedd5", "#fefaf5"] },
  "gtrees/physical-world": { stroke: "#0284c7", fills: ["#eff8ff", "#dbeafe", "#f6fbff"] },
  "gtrees/biological-world": { stroke: "#059669", fills: ["#ecfdf5", "#d1fae5", "#f4fdf8"] },
  "gtrees/agentive-perceptual-systems": { stroke: "#7c3aed", fills: ["#f5f3ff", "#ede9fe", "#faf8ff"] },
  "gtrees/human-society": { stroke: "#4f46e5", fills: ["#eef2ff", "#e0e7ff", "#f8faff"] },
  "gtrees/engineered-artifacts": { stroke: "#1f6feb", fills: ["#eaf2ff", "#dce9ff", "#f4f8ff"] },
  "gtrees/humanities-artifacts": { stroke: "#db2777", fills: ["#fdf2f8", "#fce7f3", "#fff7fb"] },
};
const ROW_H = 42, NODE_W = 220, NODE_H = 30, COL_GAP = 320;

// 图谱入口：页面加载后从各树根节点随机选一个，本次会话内保持不变
let entryPromise = null;
function graphEntryPath() {
  if (!entryPromise) {
    entryPromise = api("/api/hierarchy")
      .then((data) => {
        const roots = (data.roots || []).map((r) => r.path).filter(Boolean);
        if (!roots.length) throw new Error("没有可用的根节点");
        return roots[Math.floor(Math.random() * roots.length)];
      })
      .catch((err) => {
        entryPromise = null;
        throw err;
      });
  }
  return entryPromise;
}

const graphDom = {
  svg: null, layer: null, linkLayer: null, boxLayer: null, nodeLayer: null,
  nodes: new Map(), links: new Map(), boxes: new Map(), domIds: new Map(),
};

function nodeStyle(s) {
  const st = TREE_STYLE[s.tree] || { stroke: "#94a3b8", fills: ["#f1f5f9", "#e2e8f0", "#f8fafc"] };
  const seg = (s.path || "").split("/")[2] || "";
  let h = 0;
  for (const c of seg) h = (h * 31 + c.charCodeAt(0)) % 997;
  return { stroke: st.stroke, fill: st.fills[h % st.fills.length] };
}

function shortLabel(text) {
  const s = String(text || "");
  return s.length > 16 ? s.slice(0, 15) + "…" : s;
}

function levelOfPath(path) {
  return String(path || "").split("/").length - 1;
}

function childLayout(kids, startX, centerY, parentPath, group, level) {
  const n = kids.length;
  const base = { parentPath, childPaths: [], group, level };
  if (!n) return { items: [], height: ROW_H, box: null };
  if (n <= 12) {
    const items = kids.map((k, i) => ({
      ...base, s: k, x: startX,
      y: centerY + (i - (n - 1) / 2) * ROW_H,
      type: "child",
    }));
    return { items, height: n * ROW_H, box: null };
  }
  const cols = Math.ceil(Math.sqrt(n));
  const rows = Math.ceil(n / cols);
  const boxKey = `box:${parentPath}`;
  const items = kids.map((k, i) => {
    const row = Math.floor(i / cols), col = i % cols;
    return {
      ...base, s: k,
      x: startX + col * (NODE_W + 28),
      y: centerY + (row - (rows - 1) / 2) * ROW_H,
      type: "child",
      matrix: { row, col, rows, cols, key: boxKey },
    };
  });
  const xs = items.map((i) => i.x), ys = items.map((i) => i.y);
  const box = {
    key: boxKey,
    x: Math.min(...xs) - 14,
    y: Math.min(...ys) - 14,
    w: Math.max(...items.map((i) => i.x + NODE_W)) - Math.min(...xs) + 28,
    h: Math.max(...items.map((i) => i.y + NODE_H)) - Math.min(...ys) + 28,
  };
  return { items, height: rows * ROW_H, box };
}

function graphLayout(data) {
  const nodes = [];
  const links = [];
  const boxes = [];
  const midX = 40 + COL_GAP;
  const rightX = 40 + COL_GAP * 2;
  const addChildren = (parentPath, layout, centerY) => {
    for (const item of layout.items) nodes.push({ ...item, y: centerY + item.y });
    if (layout.box) {
      boxes.push({ ...layout.box, y: layout.box.y + centerY });
      links.push({ from: parentPath, box: boxes.length - 1, strong: true });
    } else {
      for (const item of layout.items) links.push({ from: parentPath, to: item.s.path });
    }
  };
  if (data.mode === "roots") {
    let y = 28;
    const rootItems = state.group === "tables" ? (data.tables || [])
      : state.group === "specs" ? (data.specs || [])
        : state.group === "strees" ? (data.strees || []) : (data.roots || []);
    for (const root of rootItems) {
      const kids = root.children || [];
      const level = levelOfPath(root.path);
      const layout = childLayout(kids, midX, 0, root.path, `root:${root.path}`, level + 1);
      const groupH = Math.max(ROW_H, layout.height);
      const rootY = y + groupH / 2 - NODE_H / 2;
      nodes.push({
        s: root, x: 40, y: rootY, type: "root",
        parentPath: null, childPaths: kids.map((k) => k.path),
        group: "roots", level,
      });
      addChildren(root.path, layout, rootY + NODE_H / 2);
      y += groupH + 28;
    }
  } else {
    const focusPath = data.focus.path;
    const level = levelOfPath(focusPath);
    const parentPath = data.parent ? data.parent.path : null;
    const grand = parentPath ? parentPath.split("/").slice(0, -1).join("/") : null;
    const childPaths = (data.children || []).map((c) => c.path);
    const midX = parentPath ? 40 + COL_GAP : 40;
    const rightX = midX + COL_GAP;
    const byOrder = (a, b) => (a.order ?? 10) - (b.order ?? 10) || a.path.localeCompare(b.path);
    const inGroup = (s) => (
      state.group === "tables" ? s.path.startsWith("tables/")
        : state.group === "specs" ? s.path.startsWith("specs/")
          : state.group === "strees" ? s.path.startsWith("strees/")
            : s.path.startsWith("gtrees/")
    );
    const middle = [...(data.siblings || []).filter(inGroup), data.focus].sort(byOrder);
    if (!childPaths.length && data.parent) {
      const leafX = data.grandparent ? 40 + COL_GAP * 2 : 40 + COL_GAP;
      const parentX = data.grandparent ? 40 + COL_GAP : 40;
      const leafNodes = middle.map((s, i) => ({
        s, x: leafX, y: 28 + i * ROW_H,
        type: s.path === focusPath ? "focus" : "sibling",
        parentPath, childPaths: [], group: "leaf", level: levelOfPath(s.path),
      }));
      nodes.push(...leafNodes);
      const leafY = leafNodes.find((n) => n.type === "focus").y;
      const parentPeers = [...(data.uncles || []).filter(inGroup), data.parent].sort(byOrder);
      const parentIndex = parentPeers.findIndex((s) => s.path === parentPath);
      parentPeers.forEach((s, i) => {
        if (s.path === parentPath) {
          nodes.push({
            s, x: parentX, y: leafY, type: "parent",
            parentPath: grand, childPaths: leafNodes.map((n) => n.s.path),
            group: "parent", level: levelOfPath(parentPath),
          });
          for (const n of leafNodes) links.push({ from: parentPath, to: n.s.path });
        } else {
          nodes.push({
            s, x: parentX, y: leafY + (i - parentIndex) * ROW_H, type: "uncle",
            parentPath: grand, childPaths: [], group: "parent", level: levelOfPath(s.path),
          });
        }
      });
      if (data.grandparent) {
        const grandPeers = [...(data.great_uncles || []).filter(inGroup), data.grandparent].sort(byOrder);
        const grandIndex = grandPeers.findIndex((s) => s.path === data.grandparent.path);
        grandPeers.forEach((s, i) => {
          nodes.push({
            s, x: 40, y: leafY + (i - grandIndex) * ROW_H,
            type: s.path === data.grandparent.path ? "root" : "uncle",
            parentPath: null, childPaths: [], group: "grandparent", level: levelOfPath(s.path),
          });
        });
        links.push({ from: data.grandparent.path, to: parentPath });
      }
      return { nodes, links, boxes };
    }
    const midNodes = middle.map((s, i) => ({
      s, x: midX, y: 28 + i * ROW_H,
      type: s.path === focusPath ? "focus" : "sibling",
      parentPath, childPaths: s.path === focusPath ? childPaths : [],
      group: "middle", level: levelOfPath(s.path),
    }));
    nodes.push(...midNodes);
    const focusNode = midNodes.find((n) => n.type === "focus");
    const focusY = focusNode ? focusNode.y : 28;
    if (data.parent) {
      nodes.push({
        s: data.parent, x: 40, y: focusY, type: "parent",
        parentPath: grand, childPaths: midNodes.map((n) => n.s.path),
        group: "left", level: levelOfPath(parentPath),
      });
      for (const n of midNodes) links.push({ from: parentPath, to: n.s.path });
    }
    const leftPeers = [...(data.uncles || []).filter(inGroup), data.parent]
      .filter(Boolean)
      .sort((a, b) => (a.order ?? 10) - (b.order ?? 10) || a.path.localeCompare(b.path));
    const parentIndex = leftPeers.findIndex((s) => s.path === parentPath);
    leftPeers.forEach((s, i) => {
      if (s.path === parentPath) return;
      nodes.push({
        s, x: 40, y: focusY + (i - parentIndex) * ROW_H, type: "uncle",
        parentPath: grand, childPaths: [], group: "left", level: levelOfPath(s.path),
      });
    });
    const kidPaths = data.children || [];
    const thirdPath = focusPath;
    const rendered = new Set(nodes.map((n) => n.s.path));
    const layout = childLayout(
      kidPaths, rightX, focusY + NODE_H / 2, thirdPath, "children", level + 1,
    );
    for (const item of layout.items) nodes.push(item);
    if (rendered.has(thirdPath)) {
      if (layout.box) {
        boxes.push(layout.box);
        links.push({ from: thirdPath, box: boxes.length - 1, strong: true });
      } else {
        for (const item of layout.items) links.push({ from: thirdPath, to: item.s.path });
      }
    }
    if (!data.parent && data.expanded && (data.grandchildren || []).length) {
      const grandLayout = childLayout(
        data.grandchildren, rightX + COL_GAP, focusY + NODE_H / 2,
        data.expanded, "grandchildren", level + 2,
      );
      for (const item of grandLayout.items) nodes.push(item);
      if (grandLayout.box) {
        boxes.push(grandLayout.box);
        links.push({ from: data.expanded, box: boxes.length - 1, strong: true });
      } else {
        for (const item of grandLayout.items) links.push({ from: data.expanded, to: item.s.path });
      }
    }
  }
  return { nodes, links, boxes };
}

function motionReduced() {
  return !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
}

function animateTransform(el, target) {
  if (el.dataset.kbTarget === target) return;
  const current = getComputedStyle(el).transform;
  el.getAnimations().forEach((a) => a.cancel());
  el.dataset.kbTarget = target;
  el.style.transform = target;
  if (!motionReduced() && current && current !== "none") {
    el.animate([{ transform: current }, { transform: target }], {
      duration: 200, easing: "ease-out",
    });
  }
}

function fadeIn(el) {
  if (motionReduced()) return;
  el.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 200, easing: "ease-out" });
}

function fadeOut(el, done) {
  el.getAnimations().forEach((a) => a.cancel());
  if (motionReduced()) { done(); return; }
  const anim = el.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 200, easing: "ease-out" });
  anim.onfinish = done;
  anim.oncancel = done;
}

function applyGraphTransform() {
  const layer = graphDom.layer;
  if (!layer || !state.graph) return;
  const t = state.graph.transform;
  const target = `translate(${t.x}px, ${t.y}px) scale(${t.k})`;
  layer.getAnimations().forEach((a) => a.cancel());
  layer.dataset.kbTarget = target;
  layer.style.transform = target;
}

function ensureGraphSkeleton(canvas) {
  if (graphDom.svg && graphDom.svg.parentElement === canvas) return;
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("class", "graph-svg");
  const layer = document.createElementNS(ns, "g");
  layer.setAttribute("class", "graph-layer");
  const linkLayer = document.createElementNS(ns, "g");
  linkLayer.setAttribute("class", "graph-links");
  const boxLayer = document.createElementNS(ns, "g");
  boxLayer.setAttribute("class", "graph-boxes");
  const nodeLayer = document.createElementNS(ns, "g");
  layer.append(linkLayer, boxLayer, nodeLayer);
  svg.append(layer);
  canvas.replaceChildren(svg);
  graphDom.svg = svg;
  graphDom.layer = layer;
  graphDom.linkLayer = linkLayer;
  graphDom.boxLayer = boxLayer;
  graphDom.nodeLayer = nodeLayer;
  graphDom.nodes.clear();
  graphDom.links.clear();
  graphDom.boxes.clear();
}

function drawGraph() {
  const g = state.graph;
  if (!g || !g.data) return;
  const canvas = $("graph-canvas");
  const { nodes, links, boxes } = graphLayout(g.data);
  const byPath = new Map(nodes.map((n) => [n.s.path, n]));
  g.layout = { nodes, links, boxes };
  g.nodeByPath = byPath;
  for (const n of nodes) {
    if (!graphDom.domIds.has(n.s.path)) graphDom.domIds.set(n.s.path, `gn-${graphDom.domIds.size}`);
    n.domId = graphDom.domIds.get(n.s.path);
  }
  ensureGraphSkeleton(canvas);
  const ns = "http://www.w3.org/2000/svg";

  const keepBoxes = new Set();
  for (const box of boxes) {
    const key = box.key || `box:${box.x}:${box.y}`;
    keepBoxes.add(key);
    let el = graphDom.boxes.get(key);
    if (!el) {
      el = document.createElementNS(ns, "rect");
      el.setAttribute("rx", 12);
      graphDom.boxLayer.append(el);
      graphDom.boxes.set(key, el);
      fadeIn(el);
    }
    el.setAttribute("x", box.x); el.setAttribute("y", box.y);
    el.setAttribute("width", box.w); el.setAttribute("height", box.h);
  }
  for (const [key, el] of graphDom.boxes) {
    if (!keepBoxes.has(key)) {
      fadeOut(el, () => el.remove());
      graphDom.boxes.delete(key);
    }
  }

  const linkKeyFor = (link) => (link.box !== undefined
    ? `${link.from}->box:${(boxes[link.box] && boxes[link.box].key) || link.box}`
    : `${link.from}->${link.to}`);
  const keepLinks = new Set();
  for (const link of links) {
    const a = byPath.get(link.from);
    if (!a) continue;
    let x2, y2;
    if (link.box !== undefined) {
      const box = boxes[link.box];
      x2 = box.x; y2 = box.y + box.h / 2;
    } else {
      const b = byPath.get(link.to);
      if (!b) continue;
      x2 = b.x; y2 = b.y + NODE_H / 2;
    }
    const key = linkKeyFor(link);
    keepLinks.add(key);
    const x1 = a.x + NODE_W, y1 = a.y + NODE_H / 2;
    let entry = graphDom.links.get(key);
    if (!entry) {
      const el = document.createElementNS(ns, "line");
      el.setAttribute("x1", x1); el.setAttribute("y1", y1);
      el.setAttribute("x2", x2); el.setAttribute("y2", y2);
      el.setAttribute("class", link.strong ? "graph-link-strong" : "");
      graphDom.linkLayer.append(el);
      entry = { el, x1, y1, x2, y2 };
      graphDom.links.set(key, entry);
      fadeIn(el);
      continue;
    }
    const dx = entry.x1 - x1, dy = entry.y1 - y1;
    entry.x1 = x1; entry.y1 = y1; entry.x2 = x2; entry.y2 = y2;
    entry.el.setAttribute("x1", x1); entry.el.setAttribute("y1", y1);
    entry.el.setAttribute("x2", x2); entry.el.setAttribute("y2", y2);
    entry.el.setAttribute("class", link.strong ? "graph-link-strong" : "");
    if (dx || dy) {
      entry.el.getAnimations().forEach((a) => a.cancel());
      entry.el.style.transform = `translate(${dx}px, ${dy}px)`;
      entry.el.animate(
        [{ transform: `translate(${dx}px, ${dy}px)` }, { transform: "translate(0px, 0px)" }],
        { duration: 200, easing: "ease-out" },
      );
      entry.el.style.transform = "translate(0px, 0px)";
    }
  }
  for (const [key, entry] of graphDom.links) {
    if (!keepLinks.has(key)) {
      fadeOut(entry.el, () => entry.el.remove());
      graphDom.links.delete(key);
    }
  }

  const keepNodes = new Set(nodes.map((n) => n.s.path));
  for (const n of nodes) {
    let entry = graphDom.nodes.get(n.s.path);
    if (!entry) {
      const grp = document.createElementNS(ns, "g");
      const tip = document.createElementNS(ns, "title");
      const rect = document.createElementNS(ns, "rect");
      rect.setAttribute("width", NODE_W); rect.setAttribute("height", NODE_H);
      rect.setAttribute("rx", 6);
      const text = document.createElementNS(ns, "text");
      text.setAttribute("x", 10); text.setAttribute("y", NODE_H / 2 + 4);
      grp.append(tip, rect, text);
      grp.setAttribute("id", n.domId);
      graphDom.nodeLayer.append(grp);
      entry = { el: grp, tip, rect, text };
      graphDom.nodes.set(n.s.path, entry);
      fadeIn(grp);
    }
    const st = nodeStyle(n.s);
    entry.el.setAttribute("class", `graph-node ${n.type}`);
    entry.el.setAttribute("role", "treeitem");
    entry.el.setAttribute("aria-level", String(n.level || levelOfPath(n.s.path)));
    entry.el.setAttribute("aria-selected", "false");
    const parentText = n.parentPath ? `，父节点：${n.parentPath}` : "";
    entry.el.setAttribute("aria-label", `${n.s.title || n.s.path.split("/").pop()}，${n.s.path}${parentText}，${(n.childPaths || []).length} 个子节点`);
    entry.el._summary = n.s;
    entry.el._node = n;
    entry.tip.textContent = n.s.path;
    entry.rect.setAttribute("fill", st.fill);
    entry.rect.setAttribute("stroke", st.stroke);
    entry.text.textContent = shortLabel(n.s.title || n.s.path.split("/").pop());
    animateTransform(entry.el, `translate(${n.x}px, ${n.y}px)`);
  }
  for (const [path, entry] of graphDom.nodes) {
    if (!keepNodes.has(path)) {
      fadeOut(entry.el, () => entry.el.remove());
      graphDom.nodes.delete(path);
    }
  }

  const minX = Math.min(0, ...nodes.map((n) => n.x), ...boxes.map((b) => b.x));
  const minY = Math.min(0, ...nodes.map((n) => n.y), ...boxes.map((b) => b.y));
  const maxX = Math.max(1, ...nodes.map((n) => n.x + NODE_W), ...boxes.map((b) => b.x + b.w));
  const maxY = Math.max(1, ...nodes.map((n) => n.y + NODE_H), ...boxes.map((b) => b.y + b.h));
  const w = maxX - minX, h = maxY - minY;
  const cw = canvas.clientWidth || 960, ch = canvas.clientHeight || 600;
  const pad = 24;
  const k = Math.max(0.1, Math.min(1, (cw - pad * 2) / w, (ch - pad * 2) / h));
  const tx = (cw - w * k) / 2 - minX * k;
  const ty = (ch - h * k) / 2 - minY * k;
  g.transform = { x: tx, y: ty, k };
  const target = `translate(${tx}px, ${ty}px) scale(${k})`;
  if (graphDom.layer.dataset.kbTarget !== target) {
    const current = getComputedStyle(graphDom.layer).transform;
    graphDom.layer.getAnimations().forEach((a) => a.cancel());
    graphDom.layer.dataset.kbTarget = target;
    graphDom.layer.style.transform = target;
    if (!motionReduced() && current && current !== "none") {
      graphDom.layer.animate([{ transform: current }, { transform: target }], {
        duration: 200, easing: "ease-out",
      });
    }
  }
  $("graph-title").textContent = g.focus || "四棵树 · 根视图";
  const active = g.keyboardFocus && g.nodeByPath.get(g.keyboardFocus);
  if (active) canvas.setAttribute("aria-activedescendant", active.domId);
  else canvas.removeAttribute("aria-activedescendant");
}

function renderGraphSide() {
  const g = state.graph;
  const side = $("side");
  if (!g || !g.data) return;
  const sel = g.selected;
  document.querySelectorAll(".graph-node").forEach((n) => {
    const on = !!sel && !!n._summary && n._summary.path === sel.path;
    n.classList.toggle("selected", on);
    n.setAttribute("aria-selected", String(on));
  });
  const focus = g.data.focus;
  const declared = g.data.declared_children || [];
  const focusNode = focus && g.nodeByPath ? g.nodeByPath.get(focus.path) : null;
  const childPaths = focusNode ? (focusNode.childPaths || []) : [];
  const summaries = new Map();
  const addSummary = (s) => { if (s && s.path) summaries.set(s.path, s); };
  if (g.data.mode === "roots") {
    for (const r of g.data.roots || []) {
      addSummary(r);
      for (const c of r.children || []) addSummary(c);
    }
  } else {
    addSummary(g.data.focus);
    addSummary(g.data.parent);
    for (const key of ["siblings", "uncles", "children", "grandchildren"]) {
      for (const s of g.data[key] || []) addSummary(s);
    }
  }
  const items = declared.length
    ? declared.map((d) => ({ path: d.path, label: d.title || d.name, built: !!d.built }))
    : childPaths.map((p) => {
        const s = summaries.get(p);
        return { path: p, label: s ? (s.title || p.split("/").pop()) : p.split("/").pop(), built: true };
      });
  const childrenHtml = items.length
    ? `<ul class="graph-children">${items.map((it) => (
        it.built
          ? `<li><button type="button" class="graph-child" data-path="${escapeHtml(it.path)}" title="${escapeHtml(it.path)}">${escapeHtml(it.label)}</button></li>`
          : `<li><span class="graph-child pending" title="尚未建立：${escapeHtml(it.path)}">${escapeHtml(it.label)}</span></li>`
      )).join("")}</ul>`
    : `<div class="graph-side-empty">无子知识点</div>`;
  const section = focus
    ? `<div class="graph-side-section"><div class="graph-side-heading">子知识点</div>${childrenHtml}</div>`
    : "";
  const body = sel
    ? [
        `<div class="graph-summary-title">${escapeHtml(sel.title || sel.path)}</div>`,
        kv("路径", sel.path),
        kv("描述", sel.description),
        kv("所属树", sel.tree),
        kv("场景", (sel.scenarios || []).join(" / ") || "无"),
        `<div class="graph-side-hint">单击节点换焦点，双击进入正文</div>`,
      ].join("")
    : `<div class="graph-side-hint">${g.focus ? "悬浮看摘要 · 单击换焦点 · 双击进正文" : "四棵树根视图 · 悬浮看摘要，单击进入局部图，双击进正文"}</div>`;
  side.innerHTML = body + section;
}

async function loadGraph(focus, expand) {
  let url = focus ? `/api/hierarchy?path=${encodeURIComponent(focus)}` : "/api/hierarchy";
  if (expand) url += `&expand=${encodeURIComponent(expand)}`;
  try {
    const data = await api(url);
    state.graph = { data, focus, selected: null, transform: { x: 0, y: 0, k: 1 } };
    if (state.view === "graph") {
      drawGraph();
      initKeyboardFocus();
      renderGraphSide();
    }
  } catch (err) {
    $("graph-canvas").textContent = `加载失败：${err.message}`;
  }
}

function setGroup(group, rerender = true) {
  state.group = group;
  document.querySelectorAll(".group-filter").forEach((b) => b.classList.toggle("active", b.dataset.group === group));
  if (!rerender) return;
  if (state.view === "overview") renderOverview();
  if (state.view === "graph" && state.graph && state.graph.data) drawGraph();
}

function switchFocus(path) {
  const nextGroup = path.startsWith("tables/") ? "tables"
    : path.startsWith("specs/") ? "specs"
      : path.startsWith("strees/") ? "strees" : "gtrees";
  if (nextGroup !== state.group) setGroup(nextGroup, false);
  const oldFocus = state.graph && state.graph.focus;
  const expand = oldFocus && oldFocus !== path ? oldFocus : null;
  return loadGraph(path, expand);
}

function overviewLayout(tree, group = "gtrees") {
  const ROW_H = 22, COL_GAP = 220, NODE_W = 180, NODE_H = 20, PAD = 16;
  const nodes = [], links = [];
  let row = 0;
  const roots = (tree.children || []).filter((c) =>
    group === "tables" ? c.path.startsWith("tables/")
      : group === "specs" ? c.path.startsWith("specs/")
        : group === "strees" ? c.path.startsWith("strees/")
          : c.path.startsWith("gtrees/")
  );
  const source = { ...tree, children: roots };
  const visit = (t, depth) => {
    const kids = (t.children || []).filter((c) => c.node);
    if (!kids.length) {
      const item = { t, depth, y: row * ROW_H, span: ROW_H, first: row, last: row, leaf: true };
      nodes.push(item);
      row += 1;
      return item;
    }
    const childItems = kids.map((c) => visit(c, depth + 1));
    const first = childItems[0].first;
    const last = childItems[childItems.length - 1].last;
    const item = {
      t, depth, y: first * ROW_H, span: (last - first + 1) * ROW_H,
      first, last, leaf: false,
    };
    nodes.push(item);
    for (const c of childItems) links.push({ from: item, to: c });
    return item;
  };
  visit(source, 0);
  const depths = nodes.filter((n) => n.t.node).map((n) => n.depth);
  const baseDepth = depths.length ? Math.min(...depths) : 0;
  const maxDepth = depths.length ? Math.max(...depths) : 0;
  return { nodes, links, rowCount: row, baseDepth, maxDepth, ROW_H, COL_GAP, NODE_W, NODE_H, PAD };
}

function renderOverview() {
  const canvas = $("overview-canvas");
  if (!canvas) return;
  const draw = (tree) => {
    const L = overviewLayout(tree, state.group);
    const width = (L.maxDepth - L.baseDepth) * L.COL_GAP + L.NODE_W + L.PAD * 2;
    const height = L.rowCount * L.ROW_H + L.PAD * 2;
    const yOf = (item) => item.y + item.span / 2 - L.NODE_H / 2;
    const xOf = (item) => (item.depth - L.baseDepth) * L.COL_GAP + L.PAD;
    const parts = [];
    for (const link of L.links) {
      if (!link.from.t.node || !link.to.t.node) continue;
      const x1 = xOf(link.from) + L.NODE_W, y1 = yOf(link.from) + L.NODE_H / 2;
      const x2 = xOf(link.to), y2 = yOf(link.to) + L.NODE_H / 2;
      const xm = (x1 + x2) / 2;
      parts.push(`<polyline class="ov-link" points="${x1},${y1} ${xm},${y1} ${xm},${y2} ${x2},${y2}" />`);
    }
    for (const item of L.nodes) {
      if (!item.t.node || item.leaf) continue;
      const st = nodeStyle(item.t.node);
      parts.push(`<rect class="ov-band" x="${xOf(item) - 6}" y="${item.y + 2}" width="${L.NODE_W + 12}" height="${Math.max(1, item.span - 4)}" rx="6" fill="${st.fill}" stroke="${st.stroke}" stroke-opacity="0.35" />`);
    }
    for (const item of L.nodes) {
      if (!item.t.node) continue;
      const st = nodeStyle(item.t.node);
      const label = shortLabel(item.t.node.title || item.t.name);
      const path = item.t.node.path;
      parts.push(`<g class="ov-node-group" data-path="${escapeHtml(path)}" tabindex="0" role="button" aria-label="打开正文：${escapeHtml(item.t.node.title || path)}，${escapeHtml(path)}"><title>${escapeHtml(item.t.node.title || path)} · ${escapeHtml(path)}</title><rect class="ov-node" x="${xOf(item)}" y="${yOf(item)}" width="${L.NODE_W}" height="${L.NODE_H}" rx="4" fill="${st.fill}" stroke="${st.stroke}" /><text class="ov-label" x="${xOf(item) + 8}" y="${yOf(item) + L.NODE_H / 2 + 4}">${escapeHtml(label)}</text></g>`);
    }
    canvas.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="img" aria-label="全树概览">${parts.join("")}</svg>`;
  };
  if (state.overview) { draw(state.overview); return; }
  api("/api/tree")
    .then((tree) => { state.overview = tree; if (state.view === "overview") draw(tree); })
    .catch((err) => { canvas.textContent = `加载失败：${err.message}`; });
}

async function renderGraph() {
  if (!state.graph || !state.graph.data) {
    try {
      await loadGraph(await graphEntryPath());
    } catch (err) {
      $("graph-canvas").textContent = `加载失败：${err.message}`;
    }
  } else {
    drawGraph();
    initKeyboardFocus();
    renderGraphSide();
  }
}

let graphDrag = null;
let graphSuppressClick = false;

function onGraphDown(e) {
  if (e.button !== 0 || !state.graph) return;
  graphSuppressClick = false;
  graphDrag = { x: e.clientX, y: e.clientY, moved: false, tx: state.graph.transform.x, ty: state.graph.transform.y };
}

function onGraphMove(e) {
  if (!graphDrag || !state.graph) return;
  const dx = e.clientX - graphDrag.x, dy = e.clientY - graphDrag.y;
  if (Math.abs(dx) + Math.abs(dy) > 4) graphDrag.moved = true;
  if (graphDrag.moved) {
    state.graph.transform.x = graphDrag.tx + dx;
    state.graph.transform.y = graphDrag.ty + dy;
    applyGraphTransform();
  }
}

function onGraphUp() {
  if (graphDrag && graphDrag.moved) graphSuppressClick = true;
  graphDrag = null;
}

function onGraphClick(e) {
  if (graphSuppressClick) { graphSuppressClick = false; return; }
  const node = e.target.closest(".graph-node");
  if (!node || !node._summary || !state.graph) return;
  switchFocus(node._summary.path);
}

function onGraphDblClick(e) {
  const node = e.target.closest(".graph-node");
  if (!node || !node._summary || !state.graph) return;
  e.preventDefault();
  const path = node._summary.path;
  setView("tree");
  openNode(path);
}

function onGraphOver(e) {
  const node = e.target.closest(".graph-node");
  if (!node || !node._summary || !state.graph) return;
  if (state.graph.selected && state.graph.selected.path === node._summary.path) return;
  setKeyboardFocus(node._summary.path);
}

function onGraphOut(e) {
  if (!state.graph) return;
  const next = e.relatedTarget && e.relatedTarget.closest && e.relatedTarget.closest(".graph-node");
  if (next) return;
  if (document.activeElement === $("graph-canvas") && state.graph.keyboardFocus) {
    setKeyboardFocus(state.graph.keyboardFocus);
  } else {
    clearKeyboardFocus();
  }
}

function onGraphWheel(e) {
  if (!state.graph) return;
  e.preventDefault();
  const svg = $("graph-canvas").querySelector("svg");
  if (!svg) return;
  const rect = svg.getBoundingClientRect();
  const mx = e.clientX - rect.left, my = e.clientY - rect.top;
  const t = state.graph.transform;
  const k = Math.max(0.3, Math.min(3, t.k * (e.deltaY < 0 ? 1.1 : 1 / 1.1)));
  t.x = mx - (mx - t.x) * (k / t.k);
  t.y = my - (my - t.y) * (k / t.k);
  t.k = k;
  applyGraphTransform();
}

function currentFocusNode() {
  if (!state.graph || !state.graph.keyboardFocus || !state.graph.nodeByPath) return null;
  return state.graph.nodeByPath.get(state.graph.keyboardFocus) || null;
}

function setKeyboardFocus(path) {
  const g = state.graph;
  if (!g || !g.nodeByPath || !g.nodeByPath.has(path)) return;
  const node = g.nodeByPath.get(path);
  g.selected = node.s;
  g.keyboardFocus = path;
  renderGraphSide();
  $("graph-canvas").setAttribute("aria-activedescendant", node.domId);
}

function clearKeyboardFocus() {
  if (!state.graph) return;
  state.graph.selected = null;
  state.graph.keyboardFocus = null;
  $("graph-canvas").removeAttribute("aria-activedescendant");
  renderGraphSide();
}

function cyclePeers(peers, cur, delta, key) {
  if (!peers.length || !cur) return;
  const sorted = [...peers].sort((a, b) => key(a) - key(b));
  const idx = sorted.findIndex((n) => n.s.path === cur.s.path);
  if (idx < 0) return;
  const next = sorted[(idx + delta + sorted.length) % sorted.length];
  setKeyboardFocus(next.s.path);
}

function moveVertical(delta) {
  const cur = currentFocusNode();
  if (!cur || !state.graph.layout) return;
  if (cur.matrix) {
    const peers = state.graph.layout.nodes.filter(
      (n) => n.matrix && n.matrix.key === cur.matrix.key && n.matrix.col === cur.matrix.col
    );
    cyclePeers(peers, cur, delta, (n) => n.y);
  } else {
    const peers = state.graph.layout.nodes.filter((n) => n.group === cur.group);
    cyclePeers(peers, cur, delta, (n) => n.y);
  }
}

function moveMatrixHorizontal(delta) {
  const cur = currentFocusNode();
  if (!cur || !cur.matrix || !state.graph.layout) return;
  const peers = state.graph.layout.nodes.filter(
    (n) => n.matrix && n.matrix.key === cur.matrix.key && n.matrix.row === cur.matrix.row
  );
  cyclePeers(peers, cur, delta, (n) => n.x);
}

function moveToParent() {
  const cur = currentFocusNode();
  if (!cur || !cur.parentPath) return;
  if (state.graph.nodeByPath.has(cur.parentPath)) setKeyboardFocus(cur.parentPath);
}

function moveToChild() {
  const cur = currentFocusNode();
  if (!cur) return;
  if (cur.matrix) { moveMatrixHorizontal(1); return; }
  if (cur.childPaths && cur.childPaths.length) {
    let target = cur.childPaths[0];
    const focus = state.graph.data && state.graph.data.focus;
    if (focus && levelOfPath(target) === levelOfPath(focus.path)) target = focus.path;
    if (state.graph.nodeByPath.has(target)) setKeyboardFocus(target);
  }
}

async function activateFocus() {
  const cur = currentFocusNode();
  if (!cur) return;
  const path = cur.s.path;
  await switchFocus(path);
  if (state.graph.nodeByPath.has(path)) setKeyboardFocus(path);
}

function openFocusNode() {
  const cur = currentFocusNode();
  if (!cur) return;
  setView("tree");
  openNode(cur.s.path);
}

async function backToEntrance() {
  try {
    const path = await graphEntryPath();
    await loadGraph(path);
    if (state.graph.nodeByPath.has(path)) setKeyboardFocus(path);
  } catch (err) {
    $("graph-canvas").textContent = `加载失败：${err.message}`;
  }
}

function initKeyboardFocus() {
  if (!state.graph || !state.graph.nodeByPath) return;
  const focusPath = state.graph.focus;
  if (focusPath && state.graph.nodeByPath.has(focusPath)) {
    setKeyboardFocus(focusPath);
  } else {
    const first = state.graph.layout && state.graph.layout.nodes.find((n) => n.type === "root");
    if (first) setKeyboardFocus(first.s.path);
  }
  if (state.graph.keyboardFocus) $("graph-canvas").focus({ preventScroll: true });
}

function onGraphKeyDown(e) {
  if (state.view !== "graph" || !state.graph || !state.graph.data) return;
  const keys = ["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", "Backspace", "Escape", "Enter", " "];
  if (!keys.includes(e.key)) return;
  e.preventDefault();
  if (e.key === "ArrowUp") moveVertical(-1);
  else if (e.key === "ArrowDown") moveVertical(1);
  else if (e.key === "ArrowLeft") {
    const cur = currentFocusNode();
    if (cur && cur.matrix) moveMatrixHorizontal(-1);
    else moveToParent();
  } else if (e.key === "ArrowRight") moveToChild();
  else if (e.key === "Backspace") moveToParent();
  else if (e.key === "Escape") moveToParent();
  else if (e.key === "Enter") activateFocus();
  else if (e.key === " ") openFocusNode();
}

function onGraphBlur() {
  if (!state.graph || state.view !== "graph") return;
  clearKeyboardFocus();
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
  if (path !== state.current && hasUnsavedEdit() && !confirm("正文有未保存的修改，确定放弃并离开吗？")) return;
  state.current = path;
  $("crumb").textContent = path;
  try {
    const data = await api(`/api/node?path=${encodeURIComponent(path)}`);
    state.currentNode = data;
    renderContent();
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

function renderAskAnswer(data) {
  const points = Array.isArray(data.usedPoints) ? data.usedPoints : [];
  const followUps = Array.isArray(data.followUps) ? data.followUps : [];
  $("ask-result").hidden = false;
  $("ask-meta").textContent = `runId: ${data.runId}`;
  $("ask-answer").textContent = String(data.answer || "");
  $("ask-points").innerHTML = points
    .map((p) => `<button type="button" class="point-link" data-path="${escapeHtml(p)}">${escapeHtml(p)}</button>`)
    .join("");
  $("ask-points-block").hidden = points.length === 0;
  $("ask-followups").innerHTML = followUps
    .map((f) => `<button type="button" class="followup-btn" data-q="${escapeHtml(f)}">${escapeHtml(f)}</button>`)
    .join("");
  $("ask-followups-block").hidden = followUps.length === 0;
  $("ask-trace-body").textContent = "加载中…";
}

async function loadAskTrace(runId) {
  const body = $("ask-trace-body");
  body.textContent = "";
  if (runId == null) return;
  try {
    const data = await api(`/api/kb-answer/run?runId=${encodeURIComponent(runId)}`);
    body.innerHTML = (data.nodes || []).map((step) => {
      const io = ["input", "output"]
        .filter((key) => step[key] != null)
        .map((key) => `<pre>${key}: ${escapeHtml(JSON.stringify(step[key], null, 2))}</pre>`)
        .join("");
      return `<div class="ask-step"><span class="ask-badge">${escapeHtml(step.status)}</span>` +
        `${step.seq}. ${escapeHtml(step.nodeId)} (${escapeHtml(step.nodeType)})` +
        (step.error ? `<div class="ask-error">${escapeHtml(step.error)}</div>` : "") +
        `<details><summary>输入输出</summary>${io}</details></div>`;
    }).join("") || `<div class="ask-status">无节点记录</div>`;
  } catch (err) {
    body.textContent = `运作流程加载失败：${err.message}`;
  }
}

async function askQuestion(q) {
  const button = $("ask-submit");
  button.disabled = true;
  $("ask-status").textContent = "检索与回答中…";
  $("ask-error").hidden = true;
  try {
    const data = await apiPost("/api/kb-answer", { q });
    renderAskAnswer(data);
    loadAskTrace(data.runId);
  } catch (err) {
    $("ask-error").textContent = err.message;
    $("ask-error").hidden = false;
  } finally {
    button.disabled = false;
    $("ask-status").textContent = "";
  }
}

function syncCollapseButtons() {
  const leftCollapsed = $("sidebar").classList.contains("collapsed");
  const rightCollapsed = $("meta").classList.contains("collapsed");
  $("leftCollapse").textContent = leftCollapsed ? "»" : "«";
  $("rightCollapse").textContent = rightCollapsed ? "«" : "»";
  $("leftCollapse").setAttribute("aria-expanded", String(!leftCollapsed));
  $("rightCollapse").setAttribute("aria-expanded", String(!rightCollapsed));
}

function setSidebarState(left, right) {
  $("sidebar").classList.toggle("collapsed", left);
  $("meta").classList.toggle("collapsed", right);
  syncCollapseButtons();
}

function bindCollapse() {
  $("leftCollapse").addEventListener("click", () => {
    $("sidebar").classList.toggle("collapsed");
    syncCollapseButtons();
  });
  $("rightCollapse").addEventListener("click", () => {
    $("meta").classList.toggle("collapsed");
    syncCollapseButtons();
  });
  syncCollapseButtons();
}

function init() {
  api("/api/stats").then(renderStats).catch(() => {});
  document.querySelectorAll(".activity-btn").forEach((b) => {
    b.addEventListener("click", () => setView(b.dataset.view));
  });
  bindCollapse();
  $("md-toggle").addEventListener("click", () => {
    state.mdSource = !state.mdSource;
    renderContent();
  });
  $("edit-btn").addEventListener("click", beginEdit);
  $("cancel-btn").addEventListener("click", endEdit);
  $("save-btn").addEventListener("click", saveEdit);
  $("ask-form").addEventListener("submit", (e) => {
    e.preventDefault();
    const q = $("ask-q").value.trim();
    if (q) askQuestion(q);
  });
  $("ask-points").addEventListener("click", (e) => {
    const btn = e.target.closest("[data-path]");
    if (!btn) return;
    setView("tree");
    openNode(btn.dataset.path);
  });
  $("ask-followups").addEventListener("click", (e) => {
    const btn = e.target.closest("[data-q]");
    if (!btn) return;
    $("ask-q").value = btn.dataset.q;
    askQuestion(btn.dataset.q);
  });
  $("editor").addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "s") {
      e.preventDefault();
      saveEdit();
    }
  });
  if (window.ResizeObserver) {
    new ResizeObserver(() => {
      if (state.view === "graph" && state.graph && state.graph.data) drawGraph();
    }).observe($("graph-canvas"));
  }
  const canvas = $("graph-canvas");
  canvas.addEventListener("mousedown", onGraphDown);
  canvas.addEventListener("wheel", onGraphWheel, { passive: false });
  canvas.addEventListener("click", onGraphClick);
  canvas.addEventListener("dblclick", onGraphDblClick);
  canvas.addEventListener("mouseover", onGraphOver);
  canvas.addEventListener("mouseout", onGraphOut);
  canvas.addEventListener("keydown", onGraphKeyDown);
  canvas.addEventListener("blur", onGraphBlur);
  window.addEventListener("mousemove", onGraphMove);
  window.addEventListener("mouseup", onGraphUp);
  $("graph-home").addEventListener("click", () => backToEntrance());
  document.querySelectorAll(".group-filter").forEach((b) => {
    b.addEventListener("click", () => setGroup(b.dataset.group));
  });
  $("side").addEventListener("click", (e) => {
    const btn = e.target.closest(".graph-child");
    if (!btn) return;
    const path = btn.dataset.path;
    if (!path) return;
    switchFocus(path).then(() => {
      if (state.graph.nodeByPath.has(path)) setKeyboardFocus(path);
    });
  });
  const overviewJump = (el) => {
    const path = el && el.dataset && el.dataset.path;
    if (!path) return;
    setView("tree");
    openNode(path);
  };
  $("overview-canvas").addEventListener("click", (e) => overviewJump(e.target.closest("[data-path]")));
  $("overview-canvas").addEventListener("keydown", (e) => {
    if (e.key !== "Enter" && e.key !== " ") return;
    e.preventDefault();
    overviewJump(e.target.closest("[data-path]"));
  });
  let timer = null;
  $("search").addEventListener("input", () => {
    clearTimeout(timer);
    timer = setTimeout(doSearch, 220);
  });

  const params = new URLSearchParams(location.search);
  const q = params.get("q") || "";
  const view = params.get("view") || "overview";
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

let codeVersion = null;
async function watchCode() {
  try {
    const data = await api("/api/version");
    if (codeVersion === null) codeVersion = data.version;
    else if (data.version !== codeVersion) location.reload();
  } catch (_) {
    // 服务重启期间的短暂失败，忽略
  }
}
setInterval(watchCode, 1200);
init();
