"""
reddit-saved-fetcher
Builds a self-contained HTML viewer from saved_posts.csv.
Run this after fetch.py.
"""

import csv
import json
import html
from collections import Counter

INPUT_FILE  = "saved_posts.csv"
OUTPUT_FILE = "viewer.html"


def build_viewer(posts):
    sub_counts = Counter(p["subreddit"] for p in posts)

    subs_html = (
        '<button class="sub-btn active" onclick="filterSub(null, this)">'
        f'all <span class="sub-count">{len(posts)}</span></button>\n'
    )
    for s, c in sub_counts.most_common():
        se = html.escape(s)
        subs_html += (
            f'<button class="sub-btn" onclick="filterSub(\'{se}\', this)">'
            f'{se}<span class="sub-count">{c}</span></button>\n'
        )

    posts_json = json.dumps(posts)

    template = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Saved Posts</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: 'Courier New', monospace; background: #0d0d0d; color: #e0e0e0; min-height: 100vh; }
  .sidebar { position: fixed; left: 0; top: 0; bottom: 0; width: 200px; background: #111; border-right: 1px solid #1e1e1e; overflow-y: auto; padding: 1.5rem 0; }
  .sidebar-title { font-size: 0.65rem; letter-spacing: 0.15em; text-transform: uppercase; color: #444; padding: 0 1.2rem 0.8rem; }
  .sub-btn { display: block; width: 100%; text-align: left; background: none; border: none; padding: 6px 1.2rem; font-family: 'Courier New', monospace; font-size: 0.75rem; color: #666; cursor: pointer; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; transition: color 0.1s; }
  .sub-btn:hover { color: #ccc; background: #161616; }
  .sub-btn.active { color: #ff4500; }
  .sub-count { float: right; color: #333; font-size: 0.7rem; }
  .sub-btn.active .sub-count { color: #7a2000; }
  .main { margin-left: 200px; padding: 2rem 2.5rem; }
  .topbar { display: flex; align-items: center; gap: 1rem; margin-bottom: 1.5rem; flex-wrap: wrap; }
  h1 { font-size: 0.95rem; font-weight: normal; letter-spacing: 0.15em; text-transform: uppercase; color: #ff4500; flex-shrink: 0; }
  .search { background: #1a1a1a; border: 1px solid #2a2a2a; color: #e0e0e0; padding: 8px 12px; font-family: 'Courier New', monospace; font-size: 0.8rem; outline: none; flex: 1; min-width: 200px; transition: border-color 0.15s; }
  .search:focus { border-color: #ff4500; }
  .search::placeholder { color: #444; }
  .meta { font-size: 0.72rem; color: #444; letter-spacing: 0.05em; margin-bottom: 1.2rem; }
  .meta span { color: #666; }
  .view-toggle { display: flex; gap: 6px; }
  .vtbtn { background: none; border: 1px solid #222; color: #555; padding: 5px 10px; font-family: 'Courier New', monospace; font-size: 0.7rem; cursor: pointer; letter-spacing: 0.06em; transition: all 0.1s; }
  .vtbtn.active, .vtbtn:hover { border-color: #555; color: #ccc; }
  .post-list { list-style: none; }
  .post-item { border-bottom: 1px solid #181818; padding: 10px 0; display: flex; gap: 12px; align-items: flex-start; }
  .post-thumb-sm { width: 56px; height: 56px; object-fit: cover; flex-shrink: 0; opacity: 0.85; }
  .post-text { flex: 1; min-width: 0; }
  .post-link { font-size: 0.85rem; color: #bbb; text-decoration: none; line-height: 1.45; display: block; word-break: break-word; }
  .post-link:hover { color: #ff4500; }
  .post-sub { font-size: 0.68rem; color: #444; margin-top: 3px; letter-spacing: 0.04em; cursor: pointer; }
  .post-sub:hover { color: #888; }
  .delete-btn { background: none; border: none; color: #333; font-size: 1rem; cursor: pointer; padding: 0 4px; flex-shrink: 0; line-height: 1; transition: color 0.1s; margin-top: 2px; }
  .delete-btn:hover { color: #cc3300; }
  .post-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 10px; }
  .grid-item { background: #111; border: 1px solid #1a1a1a; cursor: pointer; transition: border-color 0.1s; position: relative; }
  .grid-item:hover { border-color: #333; }
  .grid-thumb { width: 100%; aspect-ratio: 1; object-fit: cover; display: block; opacity: 0.85; }
  .grid-info { padding: 8px; }
  .grid-title { font-size: 0.72rem; color: #aaa; line-height: 1.4; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
  .grid-sub { font-size: 0.65rem; color: #444; margin-top: 4px; }
  .grid-delete { position: absolute; top: 4px; right: 4px; background: rgba(0,0,0,0.6); border: none; color: #666; font-size: 0.8rem; cursor: pointer; width: 20px; height: 20px; display: flex; align-items: center; justify-content: center; transition: color 0.1s; }
  .grid-delete:hover { color: #cc3300; }
  .btn { background: transparent; border: 1px solid #2a2a2a; color: #666; padding: 7px 14px; font-family: 'Courier New', monospace; font-size: 0.72rem; letter-spacing: 0.06em; text-transform: uppercase; cursor: pointer; transition: all 0.15s; flex-shrink: 0; }
  .btn:hover { border-color: #555; color: #ccc; }
  .btn-danger { border-color: #3a1a1a; color: #663333; }
  .btn-danger:hover { border-color: #cc3300; color: #ff4500; }
  #export-area { background: #111; border: 1px solid #222; padding: 12px; font-size: 0.72rem; color: #555; white-space: pre-wrap; word-break: break-all; max-height: 180px; overflow-y: auto; margin-top: 1rem; display: none; line-height: 1.7; }
  .pagination { display: flex; align-items: center; gap: 12px; margin-top: 1.5rem; font-size: 0.75rem; color: #444; }
  .page-btn { background: none; border: 1px solid #222; color: #666; padding: 5px 12px; font-family: 'Courier New', monospace; font-size: 0.72rem; cursor: pointer; transition: all 0.1s; }
  .page-btn:hover:not(:disabled) { border-color: #555; color: #ccc; }
  .page-btn:disabled { opacity: 0.3; cursor: not-allowed; }
</style>
</head>
<body>
<div class="sidebar">
  <div class="sidebar-title">subreddits</div>
  {{SUBS}}
</div>
<div class="main">
  <div class="topbar">
    <h1>saved posts</h1>
    <input class="search" type="text" placeholder="search titles..." oninput="onSearch(this.value)" id="search-box" />
    <div class="view-toggle">
      <button class="vtbtn active" id="vt-list" onclick="setView('list')">list</button>
      <button class="vtbtn" id="vt-grid" onclick="setView('grid')">grid</button>
    </div>
    <button class="btn" onclick="copyLinks()">copy links</button>
    <button class="btn" onclick="toggleExport()">export</button>
    <button class="btn btn-danger" onclick="undoDelete()" id="undo-btn" style="display:none">undo</button>
  </div>
  <div class="meta">showing <span id="showing-count"></span> of {{TOTAL}} &middot; <span id="deleted-count">0</span> hidden</div>
  <div id="post-container"></div>
  <div class="pagination">
    <button class="page-btn" id="prev-btn" onclick="changePage(-1)">prev</button>
    <span id="page-label"></span>
    <button class="page-btn" id="next-btn" onclick="changePage(1)">next</button>
  </div>
  <textarea id="export-area" readonly></textarea>
</div>
<script>
const POSTS = {{POSTS}};
const PER_PAGE = 100;
const STORAGE_KEY = 'reddit_saved_hidden';
function loadHidden() { try { return new Set(JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]')); } catch(e) { return new Set(); } }
function saveHidden() { localStorage.setItem(STORAGE_KEY, JSON.stringify([...hidden])); }
let hidden = loadHidden(), lastDeleted = null, filtered = [], currentSub = null, currentSearch = '', page = 0, viewMode = 'list';
function getVisible() { return POSTS.filter((p, i) => !hidden.has(i)); }
function applyFilters() {
  filtered = getVisible().filter(p => (!currentSub || p.subreddit === currentSub) && (!currentSearch || p.title.toLowerCase().includes(currentSearch)));
  page = 0; render();
}
function deletePost(i) { lastDeleted = i; hidden.add(i); saveHidden(); document.getElementById('undo-btn').style.display=''; document.getElementById('deleted-count').textContent=hidden.size; applyFilters(); }
function undoDelete() { if (lastDeleted!==null) { hidden.delete(lastDeleted); lastDeleted=null; saveHidden(); document.getElementById('deleted-count').textContent=hidden.size; if(!hidden.size) document.getElementById('undo-btn').style.display='none'; applyFilters(); } }
function render() {
  const container = document.getElementById('post-container');
  const slice = filtered.slice(page*PER_PAGE, (page+1)*PER_PAGE);
  if (viewMode==='list') {
    container.innerHTML = '<ul class="post-list">' + slice.map(p => {
      const gi=POSTS.indexOf(p);
      return `<li class="post-item">${p.thumb?`<img class="post-thumb-sm" src="${esc(p.thumb)}" loading="lazy" onerror="this.remove()">`:''}<div class="post-text"><a class="post-link" href="${esc(p.url)}" target="_blank">${esc(p.title)}</a><div class="post-sub" onclick="filterSub('${esc(p.subreddit)}',null)">r/${esc(p.subreddit)}</div></div><button class="delete-btn" onclick="deletePost(${gi})">&times;</button></li>`;
    }).join('') + '</ul>';
  } else {
    container.innerHTML = '<div class="post-grid">' + slice.map(p => {
      const gi=POSTS.indexOf(p);
      return `<div class="grid-item">${p.thumb?`<img class="grid-thumb" src="${esc(p.thumb)}" loading="lazy" onerror="this.remove()" onclick="window.open('${esc(p.url)}','_blank')">`:''}<button class="grid-delete" onclick="deletePost(${gi})">&times;</button><div class="grid-info" onclick="window.open('${esc(p.url)}','_blank')"><div class="grid-title">${esc(p.title)}</div><div class="grid-sub">r/${esc(p.subreddit)}</div></div></div>`;
    }).join('') + '</div>';
  }
  document.getElementById('showing-count').textContent=filtered.length;
  const tp=Math.ceil(filtered.length/PER_PAGE)||1;
  document.getElementById('page-label').textContent=`page ${page+1} / ${tp}`;
  document.getElementById('prev-btn').disabled=page===0;
  document.getElementById('next-btn').disabled=page>=tp-1;
  document.getElementById('deleted-count').textContent=hidden.size;
  if(hidden.size>0) document.getElementById('undo-btn').style.display='';
}
function setView(m) { viewMode=m; document.getElementById('vt-list').classList.toggle('active',m==='list'); document.getElementById('vt-grid').classList.toggle('active',m==='grid'); render(); }
function filterSub(sub, el) {
  currentSub=sub;
  document.querySelectorAll('.sub-btn').forEach(b=>b.classList.remove('active'));
  if(el) el.classList.add('active');
  else document.querySelectorAll('.sub-btn').forEach(b=>{ if(b.getAttribute('onclick')&&b.getAttribute('onclick').includes(`'${sub}'`)) b.classList.add('active'); });
  document.getElementById('search-box').value=''; currentSearch=''; applyFilters();
}
function onSearch(val) { currentSearch=val.toLowerCase(); applyFilters(); }
function changePage(dir) { page+=dir; render(); window.scrollTo(0,0); }
function copyLinks() { navigator.clipboard.writeText(filtered.map(p=>p.url).join('\\n')).catch(()=>{}); }
function toggleExport() { const a=document.getElementById('export-area'); a.style.display=a.style.display==='block'?'none':'block'; a.value=filtered.map(p=>p.url).join('\\n'); }
function esc(s) { return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;'); }
applyFilters();
</script>
</body>
</html>"""

    return (template
        .replace("{{SUBS}}", subs_html)
        .replace("{{TOTAL}}", str(len(posts)))
        .replace("{{POSTS}}", posts_json))


def main():
    print(f"Reading {INPUT_FILE}...")
    posts = []
    with open(INPUT_FILE, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            thumb = row.get("thumbnail", "").replace("&amp;", "&")
            posts.append({
                "title":     row["title"],
                "url":       row["url"],
                "subreddit": row["subreddit"],
                "thumb":     thumb if thumb.startswith("http") else "",
            })

    print(f"Building viewer for {len(posts)} posts...")
    html_out = build_viewer(posts)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(html_out)

    print(f"Done — open {OUTPUT_FILE} in your browser")


if __name__ == "__main__":
    main()
