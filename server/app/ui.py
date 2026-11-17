from __future__ import annotations


CSS = r"""
:root {
  color-scheme: dark;
  --bg: #0a0f18;
  --panel: #101826;
  --panel-2: #0c1420;
  --border: #223044;
  --text: #e7eef8;
  --muted: #8b9bb0;
  --brand: #06b6d4;
  --brand-hover: #22d3ee;
  --green: #22c55e;
  --amber: #f59e0b;
  --red: #ef4444;
  --slate: #64748b;
  --radius: 14px;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font-family: "Microsoft YaHei", "Segoe UI", system-ui, sans-serif;
}
button, input, select, textarea { font-family: inherit; }
.app { display: grid; grid-template-columns: 230px minmax(0, 1fr); min-height: 100vh; }
.sidebar {
  position: sticky;
  top: 0;
  height: 100vh;
  padding: 22px 14px;
  background: #0d1420;
  border-right: 1px solid var(--border);
}
.brand { display: flex; align-items: center; gap: 10px; margin-bottom: 28px; }
.brand-mark {
  width: 38px; height: 38px; border-radius: 11px;
  background: linear-gradient(135deg, #06b6d4, #2563eb);
  display: grid; place-items: center; font-weight: 800; color: #031018;
}
.brand-title { font-size: 15px; line-height: 1.25; }
.brand-sub { color: var(--muted); font-size: 11px; }
.nav { display: grid; gap: 7px; }
.nav-link {
  display: flex; align-items: center; gap: 10px;
  padding: 11px 12px; border-radius: 10px; color: #b7c3d3; text-decoration: none;
  border: 1px solid transparent; font-size: 14px;
}
.nav-link:hover { background: #121d2c; color: var(--text); }
.nav-link.active { background: rgba(6,182,212,.12); color: var(--brand-hover); border-color: rgba(6,182,212,.22); }
.main { min-width: 0; padding: 24px 28px 60px; }
.topbar { display: flex; align-items: center; justify-content: space-between; margin-bottom: 22px; }
.title { margin: 0; font-size: 26px; }
.subtitle { margin: 6px 0 0; color: var(--muted); font-size: 13px; }
.health {
  display: inline-flex; align-items: center; gap: 8px;
  padding: 8px 12px; border-radius: 999px;
  background: var(--panel); border: 1px solid var(--border); color: #c9d3e0;
}
.health-dot { width: 9px; height: 9px; border-radius: 50%; background: var(--amber); }
.health-dot.ok { background: var(--green); }
.cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 14px; margin-bottom: 20px; }
.card {
  background: linear-gradient(180deg, #111a28, #0d1420);
  border: 1px solid var(--border); border-radius: var(--radius); padding: 16px;
}
.card-value { font-size: 27px; font-weight: 750; letter-spacing: -.02em; }
.card-label { color: var(--muted); font-size: 13px; margin-top: 5px; }
.card.accent { border-color: rgba(6,182,212,.28); }
.panel {
  background: var(--panel); border: 1px solid var(--border); border-radius: var(--radius);
  padding: 18px; margin-bottom: 18px;
}
.panel h2 { margin: 0 0 14px; font-size: 17px; }
.panel h3 { margin: 18px 0 8px; font-size: 14px; }
.split { display: grid; grid-template-columns: minmax(330px, 410px) minmax(0, 1fr); gap: 18px; align-items: start; }
.list-panel { max-height: calc(100vh - 170px); overflow: auto; position: sticky; top: 18px; }
table { width: 100%; border-collapse: collapse; }
th, td { text-align: left; padding: 10px 8px; border-bottom: 1px solid var(--border); font-size: 12.5px; vertical-align: middle; }
th { color: var(--muted); font-weight: 500; background: #0d1521; }
tr.row { cursor: pointer; }
tr.row:hover { background: #121f30; }
tr.row.selected { background: rgba(6,182,212,.10); }
.badge {
  display: inline-flex; align-items: center; gap: 4px;
  padding: 4px 9px; border-radius: 999px; font-size: 11px; white-space: nowrap;
  background: rgba(100,116,139,.15); color: #cbd5e1; border: 1px solid transparent;
}
.badge-completed, .badge-normal { background: rgba(34,197,94,.13); color: #4ade80; }
.badge-fault, .badge-failed, .badge-critical { background: rgba(239,68,68,.13); color: #f87171; }
.badge-breakage, .badge-broken, .badge-explosion, .badge-flashover, .badge-suspected_defect { background: rgba(239,68,68,.15); color: #fca5a5; border-color: rgba(239,68,68,.25); }
.badge-pending, .badge-processing, .badge-assigned, .badge-repairing, .badge-high { background: rgba(245,158,11,.13); color: #fbbf24; }
.badge-uncertain, .badge-none, .badge-low { background: rgba(100,116,139,.15); color: #b6c2d1; }
.badge-medium { background: rgba(6,182,212,.13); color: #67e8f9; }
.badge-primary { background: rgba(34,197,94,.12); color: #4ade80; }
.badge-rescue, .badge-defect_model { background: rgba(168,85,247,.13); color: #d8b4fe; }
.grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.image-box { background: #080d13; border: 1px solid var(--border); border-radius: 12px; padding: 10px; }
.image-box img { width: 100%; display: block; border-radius: 8px; background: #05080c; }
.image-label { color: var(--muted); font-size: 12px; margin: 0 0 8px; }
.form-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.field { display: flex; flex-direction: column; gap: 6px; }
.field label { color: var(--muted); font-size: 12px; }
input, select, textarea {
  width: 100%; background: #0a111b; color: var(--text);
  border: 1px solid #2b3a4d; border-radius: 9px; padding: 10px 11px; outline: none;
}
input:focus, select:focus, textarea:focus { border-color: var(--brand); }
button {
  border: 0; border-radius: 9px; padding: 10px 15px; cursor: pointer;
  background: var(--brand); color: #031018; font-weight: 700;
}
button:hover { background: var(--brand-hover); }
button.ghost { background: #172231; color: #dbe4ee; }
button.success { background: var(--green); color: #04120a; }
button.warn { background: var(--amber); color: #2b1a02; }
button.danger { background: var(--red); color: #fff; }
.btn-link {
  display: inline-flex; align-items: center; justify-content: center;
  border-radius: 9px; padding: 10px 15px; background: var(--brand);
  color: #031018; font-weight: 700; text-decoration: none;
}
.btn-link:hover { background: var(--brand-hover); }
.actions { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 16px; }
.dropzone {
  border: 1px dashed #35506b; border-radius: 12px; padding: 30px;
  text-align: center; color: var(--muted); cursor: pointer; transition: .15s ease;
}
.dropzone:hover, .dropzone.drag { border-color: var(--brand); background: rgba(6,182,212,.05); }
.result-panel { min-height: 240px; display: flex; flex-direction: column; gap: 14px; }
.result-loading { display: flex; align-items: center; justify-content: center; min-height: 220px; color: var(--muted); }
.result-title { display: flex; align-items: center; justify-content: space-between; gap: 10px; }
.result-title h3 { margin: 0; }
.result-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.metric-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(120px, 1fr)); gap: 10px; }
.metric { background: #0c1420; border: 1px solid var(--border); border-radius: 10px; padding: 11px; }
.metric b { display: block; font-size: 18px; }
.metric span { color: var(--muted); font-size: 11px; }
.notice { border-radius: 10px; padding: 12px 14px; line-height: 1.5; }
.notice.warn { background: rgba(245,158,11,.12); border: 1px solid rgba(245,158,11,.28); color: #fcd34d; }
.notice.ok { background: rgba(34,197,94,.12); border: 1px solid rgba(34,197,94,.25); color: #86efac; }
.hidden-panel {
  margin-top: 12px; padding: 12px; border: 1px dashed #35506b;
  border-radius: 10px; background: rgba(100,116,139,.07); color: #cbd5e1;
}
.hidden-panel h4 { margin: 0 0 8px; font-size: 13px; }
.small { padding: 6px 10px; font-size: 12px; }
.image-overlay-wrap { position: relative; display: block; }
.image-overlay-wrap > img { display: block; width: 100%; }
.low-overlay { position: absolute; inset: 0; pointer-events: none; }
.low-box {
  position: absolute;
  border: 2px solid #f43f5e;
  background: rgba(244, 63, 94, 0.08);
  box-shadow: 0 0 0 1px rgba(244, 63, 94, 0.35);
  pointer-events: none;
}
.row.low-row-active {
  background: rgba(244, 63, 94, 0.14);
  box-shadow: inset 3px 0 0 #f43f5e;
}
pre {
  white-space: pre-wrap; overflow-wrap: anywhere; max-height: 280px; overflow: auto;
  background: #080d13; border: 1px solid var(--border); border-radius: 10px; padding: 13px;
  color: #b8c5d5; font-size: 12px;
}
.toolbar { display: flex; flex-wrap: wrap; gap: 12px; align-items: end; }
.toolbar .field { min-width: 160px; }
.muted { color: var(--muted); }
.empty { padding: 26px; text-align: center; color: var(--muted); }
@media (max-width: 900px) {
  .app { grid-template-columns: 1fr; }
  .sidebar { position: static; height: auto; border-right: 0; border-bottom: 1px solid var(--border); }
  .split, .grid-2, .form-grid { grid-template-columns: 1fr; }
  .list-panel { position: static; max-height: none; }
}
"""


COMMON_JS = r"""
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const STATUS_TEXT = {
  pending: '待处理', processing: '处理中', completed: '已完成', failed: '失败',
  none: '无', normal: '正常', fault: '异常', uncertain: '无法判断',
  assigned: '已接单', repairing: '维修中',
  low: '低', medium: '中', high: '高', critical: '紧急',
  normal: '正常', breakage: '破损', broken: '破损', explosion: '自爆',
  flashover: '闪络', suspected_defect: '疑似缺陷', unknown: '未知', defect: '缺陷',
  primary: '主模型', rescue: '兜底检测', defect_model: '缺陷模型',
};
function badge(value) {
  const key = String(value || 'none');
  return `<span class="badge badge-${key}">${esc(STATUS_TEXT[key] || key)}</span>`;
}
function hiddenButton(recordId, containerId, count) {
  if (!count) return '';
  return `
    <button type="button" class="ghost small" onclick="loadHidden(${recordId}, '${containerId}')">
      低置信度 ${count}
    </button>
    <div id="${containerId}" class="hidden-panel" style="display:none"></div>`;
}
function isVisibleDet(d) {
  const condition = d.condition || 'normal';
  const threshold = (condition === 'normal' || condition === 'unknown') ? 0.80 : 0.65;
  return (d.confidence || 0) >= threshold;
}
async function loadHidden(recordId, containerId) {
  const data = await api(`/api/records/${recordId}?include_low=true`);
  const low = (data.detections || []).filter((d) => !isVisibleDet(d));
  const rec = data.record || {};
  const imgW = rec.width || 1;
  const imgH = rec.height || 1;
  const box = document.getElementById(containerId);
  if (!box) return;
  box.style.display = 'block';
  box.innerHTML = `
    <h4>低置信度检测框（默认隐藏）</h4>
    <table>
      <thead><tr><th>状况</th><th>来源</th><th>置信度</th><th>操作</th></tr></thead>
      <tbody>${low.map((d) => `<tr class="row" onclick="toggleLowBoxMain(${recordId}, ${d.x1}, ${d.y1}, ${d.x2}, ${d.y2}, '${containerId}', ${imgW}, ${imgH}, this)"><td>${badge(d.condition)}</td><td>${badge(d.source)}</td><td>${d.confidence.toFixed(3)}</td><td>点击显示/隐藏</td></tr>`).join('') || '<tr><td colspan="4">没有隐藏的检测框。</td></tr>'}</tbody>
    </table>`;
}
function toggleLowBoxMain(recordId, x1, y1, x2, y2, containerId, imgW, imgH, row) {
  const wrap = document.getElementById('mainWrap-' + containerId);
  if (!wrap) return;
  let layer = wrap.querySelector('.low-overlay');
  if (!layer) {
    layer = document.createElement('div');
    layer.className = 'low-overlay';
    wrap.appendChild(layer);
  }
  const boxId = `lowbox-${recordId}-${Math.round(x1)}-${Math.round(y1)}-${Math.round(x2)}-${Math.round(y2)}`;
  const existing = document.getElementById(boxId);
  if (existing) {
    existing.remove();
    if (row) row.classList.remove('low-row-active');
    return;
  }
  const box = document.createElement('div');
  box.id = boxId;
  box.className = 'low-box';
  box.style.left = `${Math.max(0, x1 / imgW) * 100}%`;
  box.style.top = `${Math.max(0, y1 / imgH) * 100}%`;
  box.style.width = `${Math.max(0, (x2 - x1) / imgW) * 100}%`;
  box.style.height = `${Math.max(0, (y2 - y1) / imgH) * 100}%`;
  layer.appendChild(box);
  if (row) row.classList.add('low-row-active');
}
window.toggleLowBoxMain = toggleLowBoxMain;
window.loadHidden = loadHidden;
function fmtTime(value) {
  if (!value) return '-';
  const d = new Date(value);
  return d.toLocaleString('zh-CN', { hour12: false });
}
async function api(url, options = {}) {
  const response = await fetch(url, options);
  if (!response.ok) {
    let detail = response.statusText;
    try { detail = (await response.json()).detail || detail; } catch (_) {}
    throw new Error(detail);
  }
  return response.json();
}
function initNav(active) {
  document.querySelectorAll('[data-nav]').forEach((link) => {
    if (link.getAttribute('data-nav') === active) link.classList.add('active');
  });
}
function setHealth() {
  fetch('/health').then((r) => r.json()).then((data) => {
    const text = document.getElementById('healthText');
    const dot = document.getElementById('healthDot');
    if (text) text.textContent = '服务正常 · ' + data.service;
    if (dot) dot.classList.add('ok');
  }).catch(() => {
    const text = document.getElementById('healthText');
    const dot = document.getElementById('healthDot');
    if (text) text.textContent = '服务连接失败';
    if (dot) dot.classList.remove('ok');
  });
}
"""


PAGE_TEMPLATE = r"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>__TITLE__</title>
  <style>__CSS__</style>
</head>
<body>
  <div class="app">
    <aside class="sidebar">
      <div class="brand">
        <div class="brand-mark">Y</div>
        <div>
          <div class="brand-title">绝缘子智能巡检</div>
          <div class="brand-sub">YOLO Inspection Platform</div>
        </div>
      </div>
      <nav class="nav">
        <a class="nav-link" href="/" data-nav="upload">检测与追踪</a>
        <a class="nav-link" href="/review" data-nav="review">人工审核</a>
        <a class="nav-link" href="/repair" data-nav="repair">维修工单</a>
      </nav>
    </aside>
    <main class="main">
      <div class="topbar">
        <div>
          <h1 class="title">__TITLE__</h1>
          <p class="subtitle">__SUBTITLE__</p>
        </div>
        <div class="health"><span class="health-dot" id="healthDot"></span><span id="healthText">正在连接服务...</span></div>
      </div>
      __CONTENT__
    </main>
  </div>
  <script>
    window.__ACTIVE__ = "__ACTIVE__";
  </script>
  <script>__COMMON_JS__</script>
  <script>__SCRIPT__</script>
</body>
</html>
"""


UPLOAD_CONTENT = r"""
<section class="cards">
  <div class="card accent"><div class="card-value" id="total">0</div><div class="card-label">检测记录</div></div>
  <div class="card"><div class="card-value" id="needsReview">0</div><div class="card-label">待审核</div></div>
  <div class="card"><div class="card-value" id="confirmedFault">0</div><div class="card-label">确认异常</div></div>
  <div class="card"><div class="card-value" id="pendingRepair">0</div><div class="card-label">待维修</div></div>
  <div class="card"><div class="card-value" id="completedRepair">0</div><div class="card-label">维修完成</div></div>
</section>

<section class="panel">
  <h2>上传图片或 ZIP</h2>
  <form id="uploadForm">
    <div class="grid-2">
      <div>
        <div class="dropzone" id="dropzone">点击选择或拖拽图片/ZIP 到此处</div>
        <input id="fileInput" type="file" accept=".jpg,.jpeg,.png,.bmp,.webp,.zip" hidden />
      </div>
      <div>
        <div id="resultPanel" class="result-panel">
          <div class="result-loading">上传图片后，这里会直接显示中文可视化检测结果。</div>
        </div>
      </div>
    </div>
    <div class="actions">
      <button type="submit">上传并检测</button>
      <button type="button" class="ghost" onclick="refreshAll()">刷新</button>
      <a class="btn-link" href="/demo">打开完整追踪</a>
    </div>
  </form>
</section>

<section class="panel">
  <h2>最近检测记录</h2>
  <table>
    <thead><tr><th>编号</th><th>文件名</th><th>检测状态</th><th>检测数</th><th>问题</th><th>审核</th><th>维修</th></tr></thead>
    <tbody id="recordsBody"><tr><td colspan="7">加载中...</td></tr></tbody>
  </table>
</section>
"""


UPLOAD_SCRIPT = r"""
function initUpload() {
  initNav('8000');
  setHealth();
  const dz = $('dropzone');
  dz.addEventListener('click', () => $('fileInput').click());
  dz.addEventListener('dragover', (e) => { e.preventDefault(); dz.classList.add('drag'); });
  dz.addEventListener('dragleave', () => dz.classList.remove('drag'));
  dz.addEventListener('drop', (e) => { e.preventDefault(); dz.classList.remove('drag'); if (e.dataTransfer.files[0]) $('fileInput').files = e.dataTransfer.files; });
  $('fileInput').addEventListener('change', () => { if ($('fileInput').files[0]) dz.textContent = $('fileInput').files[0].name; });
}
async function loadSummary() {
  const s = await api('/api/summary');
  $('total').textContent = s.total_records;
  $('needsReview').textContent = s.needs_review;
  $('confirmedFault').textContent = s.confirmed_fault;
  $('pendingRepair').textContent = s.pending_repair;
  $('completedRepair').textContent = s.completed_repair;
}
async function loadRecords() {
  const page = await api('/api/records?page=1&size=10');
  $('recordsBody').innerHTML = page.items.map((r) => `
    <tr>
      <td>${esc(r.record_code)}</td>
      <td>${esc(r.original_filename)}</td>
      <td>${badge(r.detection_status)}</td>
      <td>${r.detection_count}</td>
      <td>${r.alert_required ? badge('fault') : badge('normal')}</td>
      <td>${badge(r.review_status)}</td>
      <td>${badge(r.repair_status)}</td>
    </tr>`).join('') || '<tr><td colspan="7" class="empty">暂无记录</td></tr>';
}
function refreshAll() { loadSummary(); loadRecords(); }
$('uploadForm').addEventListener('submit', async (event) => {
  event.preventDefault();
  const file = $('fileInput').files[0];
  if (!file) {
    $('resultPanel').innerHTML = '<div class="notice warn">请先选择要上传的图片或 ZIP 文件。</div>';
    return;
  }
  const form = new FormData();
  form.append('file', file);
  const url = file.name.toLowerCase().endsWith('.zip') ? '/api/uploads/zip' : '/api/uploads/image';
  $('resultPanel').innerHTML = '<div class="result-loading">正在上传并检测，请稍候...</div>';
  try {
    const data = await api(url, { method: 'POST', body: form });
    if (data.record) {
      await watchRecord(data.record.id);
    } else if (data.batch) {
      await watchBatch(data.batch.id);
    } else {
      $('resultPanel').innerHTML = '<div class="notice warn">服务器返回了未知结果。</div>';
    }
    await loadSummary();
    await loadRecords();
  } catch (err) {
    $('resultPanel').innerHTML = `<div class="notice warn">上传或检测失败：${esc(err.message)}</div>`;
  }
});

async function watchRecord(id) {
  for (let i = 0; i < 60; i++) {
    const data = await api('/api/records/' + id);
    if (data.record.detection_status === 'completed' || data.record.detection_status === 'failed') {
      renderRecord(data);
      return;
    }
    $('resultPanel').innerHTML = '<div class="result-loading">正在检测，请稍候...</div>';
    await new Promise((resolve) => setTimeout(resolve, 1000));
  }
  $('resultPanel').innerHTML = '<div class="notice warn">检测时间过长，请稍后在记录列表中查看。</div>';
}

function renderRecord(data) {
  const r = data.record;
  const detections = data.detections || [];
  const abnormal = r.alert_required;
  const hiddenCount = data.hidden_detection_count || 0;
  $('resultPanel').innerHTML = `
    <div class="result-title">
      <h3>${esc(r.original_filename)}</h3>
      <div>${badge(r.detection_status)} ${abnormal ? badge('fault') : badge('normal')}</div>
    </div>
    <div class="metric-grid">
      <div class="metric"><b>${r.detection_count}</b><span>检出绝缘子</span></div>
      <div class="metric"><b>${r.elapsed_ms ? r.elapsed_ms.toFixed(1) + ' ms' : '-'}</b><span>推理耗时</span></div>
      <div class="metric"><b>${r.width} × ${r.height}</b><span>图像尺寸</span></div>
    </div>
    <div class="notice ${abnormal ? 'warn' : 'ok'}">
      ${abnormal ? '系统发现疑似问题，请进入人工审核确认。' : '未发现明显异常，可进入演示追踪查看完整参数。'}
    </div>
    <div class="result-grid">
      <div class="image-box"><p class="image-label">原图</p><img src="${r.original_url}" /></div>
      <div class="image-box"><p class="image-label">检测标注图</p><div class="image-overlay-wrap" id="mainWrap-uploadHiddenPanel"><img src="${r.annotated_url}" /></div></div>
    </div>
    <table>
      <thead><tr><th>绝缘子状况</th><th>来源</th><th>置信度</th></tr></thead>
      <tbody>${detections.map((d) => `<tr><td>${badge(d.condition)}</td><td>${badge(d.source)}</td><td>${d.confidence.toFixed(3)}</td></tr>`).join('')}</tbody>
    </table>
    <div class="actions">
      ${abnormal ? '<a class="btn-link" href="/review">进入人工审核</a>' : ''}
      <a class="btn-link" href="/demo">打开完整追踪</a>
      ${hiddenButton(r.id, 'uploadHiddenPanel', hiddenCount)}
    </div>`;
}

async function watchBatch(id) {
  for (let i = 0; i < 120; i++) {
    const batch = await api('/api/uploads/batches/' + id);
    const done = batch.completed_images + batch.failed_images;
    $('resultPanel').innerHTML = `
      <div class="result-title"><h3>ZIP 批量检测</h3>${badge(batch.status)}</div>
      <div class="metric-grid">
        <div class="metric"><b>${batch.total_images}</b><span>图片总数</span></div>
        <div class="metric"><b>${done}</b><span>已处理</span></div>
        <div class="metric"><b>${batch.failed_images}</b><span>失败</span></div>
      </div>`;
    if (batch.status === 'completed' || batch.status === 'failed') {
      $('resultPanel').innerHTML += '<div class="actions"><a class="btn-link" href="/demo">打开完整追踪</a></div>';
      return;
    }
    await new Promise((resolve) => setTimeout(resolve, 1500));
  }
}
initUpload();
refreshAll();
setInterval(refreshAll, 4000);
"""


REVIEW_CONTENT = r"""
<div class="split">
  <section class="panel list-panel">
    <h2>待审核记录</h2>
    <table>
      <thead><tr><th>编号</th><th>检测数</th></tr></thead>
      <tbody id="pendingBody"><tr><td colspan="2" class="empty">加载中...</td></tr></tbody>
    </table>
  </section>
  <section class="panel" id="detailPanel">
    <p class="muted">点击左侧记录查看原图、标注图和检测框。</p>
  </section>
</div>
"""


REVIEW_SCRIPT = r"""
let currentRecord = null;
async function loadPending() {
  const page = await api('/api/records?review_status=pending&size=200');
  $('pendingBody').innerHTML = page.items.map((item) => `
    <tr class="row" onclick="selectRecord(${item.id})">
      <td>${esc(item.record_code)}</td>
      <td>${item.detection_count}</td>
    </tr>`).join('') || '<tr><td colspan="2" class="empty">暂无待审核记录</td></tr>';
}
async function selectRecord(id) {
  const data = await api('/api/records/' + id);
  currentRecord = data.record;
  $('detailPanel').innerHTML = `
    <h2>${esc(currentRecord.original_filename)}</h2>
    <div class="grid-2">
      <div class="image-box"><p class="image-label">原图</p><img src="${currentRecord.original_url}" /></div>
      <div class="image-box"><p class="image-label">YOLO 标注图</p><div class="image-overlay-wrap" id="mainWrap-reviewHiddenPanel"><img src="${currentRecord.annotated_url}" /></div></div>
    </div>
    <h3>检测结果</h3>
    <table>
      <thead><tr><th>状况</th><th>来源</th><th>置信度</th></tr></thead>
      <tbody>${data.detections.map((d) => `<tr><td>${badge(d.condition)}</td><td>${badge(d.source)}</td><td>${d.confidence.toFixed(3)}</td></tr>`).join('')}</tbody>
    </table>
    <h3>审核意见</h3>
    <div class="form-grid">
      <div class="field"><label>审核人</label><input id="reviewer" placeholder="审核人姓名" /></div>
      <div class="field"><label>优先级</label><select id="priority"><option value="low">低</option><option value="medium" selected>中</option><option value="high">高</option><option value="critical">紧急</option></select></div>
      <div class="field"><label>维修负责人</label><input id="assignee" placeholder="可选" /></div>
      <div class="field"><label>审核备注</label><textarea id="note" rows="3"></textarea></div>
    </div>
    <div class="actions">
      <button class="success" onclick="submitReview('normal')">确认正常</button>
      <button class="warn" onclick="submitReview('fault')">确认异常并生成工单</button>
      <button class="ghost" onclick="submitReview('uncertain')">无法判断</button>
    </div>
    ${hiddenButton(currentRecord.id, 'reviewHiddenPanel', data.hidden_detection_count || 0)}`;
  document.querySelectorAll('.row').forEach((row) => row.classList.remove('selected'));
  event.target.closest('.row').classList.add('selected');
}
async function submitReview(decision) {
  if (!currentRecord) return;
  const body = { decision, note: $('note').value, reviewed_by: $('reviewer').value, priority: $('priority').value, assignee: $('assignee').value };
  await api('/api/records/' + currentRecord.id + '/review', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body) });
  currentRecord = null;
  $('detailPanel').innerHTML = '<p class="muted">审核已提交。</p>';
  loadPending();
}
window.selectRecord = selectRecord;
window.submitReview = submitReview;
initNav('8001');
setHealth();
loadPending();
setInterval(loadPending, 4000);
"""


REPAIR_CONTENT = r"""
<div class="split">
  <section class="panel list-panel">
    <h2>维修工单</h2>
    <table>
      <thead><tr><th>工单编号</th><th>优先级</th><th>状态</th></tr></thead>
      <tbody id="orderBody"><tr><td colspan="3" class="empty">加载中...</td></tr></tbody>
    </table>
  </section>
  <section class="panel" id="detailPanel">
    <p class="muted">点击左侧工单查看详情。</p>
  </section>
</div>
"""


REPAIR_SCRIPT = r"""
let currentOrder = null;
async function loadOrders() {
  const orders = await api('/api/repair-orders?size=200');
  $('orderBody').innerHTML = orders.map((o) => `
    <tr class="row" onclick="selectOrder(${o.id})">
      <td>${esc(o.order_code)}</td>
      <td>${badge(o.priority)}</td>
      <td>${badge(o.status)}</td>
    </tr>`).join('') || '<tr><td colspan="3" class="empty">暂无工单</td></tr>';
}
async function selectOrder(id) {
  const order = await api('/api/repair-orders/' + id);
  const data = await api('/api/records/' + order.record_id);
  const record = data.record;
  currentOrder = order;
  $('detailPanel').innerHTML = `
    <h2>${esc(order.order_code)}</h2>
    <p>${badge(order.status)} ${badge(order.priority)}</p>
    <p class="muted">${esc(order.description)}</p>
    <div class="grid-2">
      <div class="image-box"><p class="image-label">原图</p><img src="${record.original_url}" /></div>
      <div class="image-box"><p class="image-label">标注图</p><img src="${record.annotated_url}" /></div>
    </div>
    <h3>更新工单</h3>
    <div class="form-grid">
      <div class="field"><label>状态</label><select id="status"><option value="pending">待接单</option><option value="assigned">已接单</option><option value="repairing">维修中</option><option value="completed">已完成</option></select></div>
      <div class="field"><label>优先级</label><select id="priority"><option value="low">低</option><option value="medium">中</option><option value="high">高</option><option value="critical">紧急</option></select></div>
      <div class="field"><label>负责人</label><input id="assignee" value="${esc(order.assignee || '')}" /></div>
      <div class="field"><label>维修备注</label><textarea id="note" rows="3">${esc(order.repair_note || '')}</textarea></div>
    </div>
    <div class="actions">
      <button onclick="saveOrder()">保存</button>
      <button class="success" onclick="completeOrder()">标记维修完成</button>
    </div>`;
}
async function saveOrder() {
  if (!currentOrder) return;
  await api('/api/repair-orders/' + currentOrder.id, { method: 'PATCH', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({status: $('status').value, priority: $('priority').value, assignee: $('assignee').value, repair_note: $('note').value}) });
  loadOrders();
}
async function completeOrder() {
  if (!currentOrder) return;
  await api('/api/repair-orders/' + currentOrder.id + '/complete', { method: 'POST' });
  $('detailPanel').innerHTML = '<p class="muted">维修已完成。</p>';
  loadOrders();
}
window.selectOrder = selectOrder;
window.saveOrder = saveOrder;
window.completeOrder = completeOrder;
initNav('8002');
setHealth();
loadOrders();
setInterval(loadOrders, 4000);
"""


DEMO_CONTENT = r"""
<section class="cards">
  <div class="card accent"><div class="card-value" id="total">0</div><div class="card-label">检测记录</div></div>
  <div class="card"><div class="card-value" id="needs">0</div><div class="card-label">待审核</div></div>
  <div class="card"><div class="card-value" id="fault">0</div><div class="card-label">确认异常</div></div>
  <div class="card"><div class="card-value" id="repair">0</div><div class="card-label">待维修</div></div>
  <div class="card"><div class="card-value" id="done">0</div><div class="card-label">维修完成</div></div>
</section>

<section class="panel">
  <div class="toolbar">
    <div class="field"><label>审核状态</label><select id="reviewFilter"><option value="">全部</option><option value="pending">待审核</option><option value="normal">正常</option><option value="fault">异常</option><option value="uncertain">无法判断</option></select></div>
    <div class="field"><label>维修状态</label><select id="repairFilter"><option value="">全部</option><option value="pending">待接单</option><option value="assigned">已接单</option><option value="repairing">维修中</option><option value="completed">已完成</option></select></div>
    <a class="btn-link" href="/api/export/records.csv">导出 CSV</a>
  </div>
</section>

<div class="split">
  <section class="panel list-panel">
    <h2>检测记录</h2>
    <table>
      <thead><tr><th>编号</th><th>文件名</th><th>检测</th><th>问题</th><th>审核</th><th>维修</th></tr></thead>
      <tbody id="recordBody"><tr><td colspan="6" class="empty">加载中...</td></tr></tbody>
    </table>
  </section>
  <section class="panel" id="detailPanel"><p class="muted">点击左侧记录查看完整参数。</p></section>
</div>
"""


DEMO_SCRIPT = r"""
async function loadSummary() {
  const s = await api('/api/summary');
  $('total').textContent = s.total_records;
  $('needs').textContent = s.needs_review;
  $('fault').textContent = s.confirmed_fault;
  $('repair').textContent = s.pending_repair;
  $('done').textContent = s.completed_repair;
}
async function loadRecords() {
  const params = new URLSearchParams({size: '200'});
  if ($('reviewFilter').value) params.set('review_status', $('reviewFilter').value);
  if ($('repairFilter').value) params.set('repair_status', $('repairFilter').value);
  const page = await api('/api/records?' + params);
  $('recordBody').innerHTML = page.items.map((item) => `
    <tr class="row" onclick="showRecord(${item.id})">
      <td>${esc(item.record_code)}</td>
      <td>${esc(item.original_filename)}</td>
      <td>${badge(item.detection_status)}</td>
      <td>${item.alert_required ? badge('fault') : badge('normal')}</td>
      <td>${badge(item.review_status)}</td>
      <td>${badge(item.repair_status)}</td>
    </tr>`).join('') || '<tr><td colspan="6" class="empty">暂无记录</td></tr>';
}
async function showRecord(id) {
  const data = await api('/api/records/' + id);
  const r = data.record;
  $('detailPanel').innerHTML = `
    <h2>${esc(r.original_filename)}</h2>
    <p>${badge(r.detection_status)} ${badge(r.review_status)} ${badge(r.repair_status)}</p>
    <div class="grid-2">
      <div class="image-box"><p class="image-label">原图</p><img src="${r.original_url}" /></div>
      <div class="image-box"><p class="image-label">标注图</p><div class="image-overlay-wrap" id="mainWrap-demoHiddenPanel"><img src="${r.annotated_url}" /></div></div>
    </div>
    <h3>检测参数</h3>
    <table>
      <tr><td>图像尺寸</td><td>${r.width} × ${r.height}</td></tr>
      <tr><td>文件大小</td><td>${(r.file_size / 1024).toFixed(1)} KB</td></tr>
      <tr><td>模型</td><td>${esc(r.model_name)}</td></tr>
      <tr><td>检测数量</td><td>${r.detection_count}</td></tr>
      <tr><td>推理耗时</td><td>${r.elapsed_ms ? r.elapsed_ms.toFixed(1) + ' ms' : '-'}</td></tr>
      <tr><td>审核人</td><td>${esc(r.reviewed_by || '-')}</td></tr>
      <tr><td>审核备注</td><td>${esc(r.review_note || '-')}</td></tr>
    </table>
    <h3>检测框</h3>
    <table><thead><tr><th>状况</th><th>来源</th><th>置信度</th></tr></thead>
    <tbody>${data.detections.map((d) => `<tr><td>${badge(d.condition)}</td><td>${badge(d.source)}</td><td>${d.confidence.toFixed(3)}</td></tr>`).join('')}</tbody></table>
    ${hiddenButton(r.id, 'demoHiddenPanel', data.hidden_detection_count || 0)}`;
}
$('reviewFilter').addEventListener('change', loadRecords);
$('repairFilter').addEventListener('change', loadRecords);
window.showRecord = showRecord;
initNav('8003');
setHealth();
loadSummary();
loadRecords();
setInterval(() => { loadSummary(); loadRecords(); }, 5000);
"""


def get_page_html(mode: str) -> str:
    pages = {
        "upload": ("绝缘子智能巡检 · 上传检测", "上传图片或 ZIP，执行 YOLO 检测并查看最近记录", UPLOAD_CONTENT, UPLOAD_SCRIPT),
        "review": ("绝缘子智能巡检 · 人工审核", "查看待审核图片，确认异常并生成维修工单", REVIEW_CONTENT, REVIEW_SCRIPT),
        "repair": ("绝缘子智能巡检 · 维修工单", "跟踪维修状态、负责人和完成情况", REPAIR_CONTENT, REPAIR_SCRIPT),
        "demo": ("绝缘子智能巡检 · 演示追踪", "查看检测参数、审核与维修全流程", DEMO_CONTENT, DEMO_SCRIPT),
    }
    title, subtitle, content, script = pages.get(mode, pages["upload"])
    return (
        PAGE_TEMPLATE
        .replace("__TITLE__", title)
        .replace("__SUBTITLE__", subtitle)
        .replace("__CSS__", CSS)
        .replace("__CONTENT__", content)
        .replace("__COMMON_JS__", COMMON_JS)
        .replace("__SCRIPT__", script)
        .replace("__ACTIVE__", mode)
    )

