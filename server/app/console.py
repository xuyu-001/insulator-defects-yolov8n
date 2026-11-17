from __future__ import annotations


CONSOLE_HTML = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>绝缘子智能巡检服务端</title>
  <style>
    :root { color-scheme: dark; }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      background: #0b1119;
      color: #e6edf3;
      font-family: "Microsoft YaHei", "Segoe UI", sans-serif;
    }
    .wrap { max-width: 1080px; margin: 0 auto; padding: 28px 22px 60px; }
    h1 { margin: 0 0 8px; font-size: 28px; }
    .muted { color: #8b98a9; margin: 0 0 22px; }
    .status { display: inline-flex; align-items: center; gap: 8px; padding: 7px 12px; border-radius: 999px; background: #13202f; }
    .dot { width: 9px; height: 9px; border-radius: 50%; background: #f3b23b; }
    .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; margin: 22px 0; }
    .card { background: #111b28; border: 1px solid #22303f; border-radius: 12px; padding: 16px; }
    .card b { display: block; font-size: 24px; margin-bottom: 5px; }
    .card span { color: #8b98a9; }
    .panel { background: #111b28; border: 1px solid #22303f; border-radius: 14px; padding: 18px; margin: 18px 0; }
    button { border: 0; border-radius: 8px; padding: 10px 16px; background: #06b6d4; color: #031018; font-weight: 700; cursor: pointer; }
    input[type="file"] { color: #cbd5e1; }
    pre { white-space: pre-wrap; overflow-wrap: anywhere; background: #080d13; padding: 14px; border-radius: 10px; max-height: 300px; overflow: auto; }
    table { width: 100%; border-collapse: collapse; margin-top: 10px; }
    th, td { text-align: left; padding: 9px 8px; border-bottom: 1px solid #22303f; font-size: 13px; }
    th { color: #8b98a9; }
    .pill { padding: 3px 8px; border-radius: 999px; background: #1a2a3a; }
  </style>
</head>
<body>
  <main class="wrap">
    <h1>绝缘子智能巡检服务端</h1>
    <p class="muted">FastAPI 已启动，下面是本地控制台。Swagger 文档页面可能因外部 CDN 无法加载而显示空白。</p>
    <div class="status"><span class="dot" id="dot"></span><span id="healthText">正在连接服务...</span></div>

    <section class="cards">
      <div class="card"><b id="total">0</b><span>检测记录</span></div>
      <div class="card"><b id="needsReview">0</b><span>待审核</span></div>
      <div class="card"><b id="confirmedFault">0</b><span>确认异常</span></div>
      <div class="card"><b id="pendingRepair">0</b><span>待维修</span></div>
      <div class="card"><b id="completedRepair">0</b><span>维修完成</span></div>
    </section>

    <section class="panel">
      <h2>上传图片或 ZIP</h2>
      <form id="uploadForm">
        <input id="fileInput" type="file" accept=".jpg,.jpeg,.png,.bmp,.webp,.zip" />
        <button type="submit">上传并检测</button>
      </form>
      <pre id="uploadResult">等待上传...</pre>
    </section>

    <section class="panel">
      <h2>最近检测记录</h2>
      <table>
        <thead><tr><th>编号</th><th>状态</th><th>检测数</th><th>审核</th><th>维修</th></tr></thead>
        <tbody id="recordsBody"><tr><td colspan="5">加载中...</td></tr></tbody>
      </table>
    </section>
  </main>

  <script>
    const $ = (id) => document.getElementById(id);

    async function loadSummary() {
      try {
        const health = await fetch('/health').then((r) => r.json());
        $('healthText').textContent = '服务正常：' + health.service;
        $('dot').style.background = '#22c55e';
      } catch (err) {
        $('healthText').textContent = '无法连接服务';
        $('dot').style.background = '#ef4444';
      }

      try {
        const s = await fetch('/api/summary').then((r) => r.json());
        $('total').textContent = s.total_records;
        $('needsReview').textContent = s.needs_review;
        $('confirmedFault').textContent = s.confirmed_fault;
        $('pendingRepair').textContent = s.pending_repair;
        $('completedRepair').textContent = s.completed_repair;
      } catch (_) {}
    }

    async function loadRecords() {
      try {
        const page = await fetch('/api/records?page=1&size=8').then((r) => r.json());
        const rows = page.items.map((item) => `
          <tr>
            <td>${item.record_code}</td>
            <td><span class="pill">${item.detection_status}</span></td>
            <td>${item.detection_count}</td>
            <td>${item.review_status}</td>
            <td>${item.repair_status}</td>
          </tr>`).join('');
        $('recordsBody').innerHTML = rows || '<tr><td colspan="5">暂无记录</td></tr>';
      } catch (_) {
        $('recordsBody').innerHTML = '<tr><td colspan="5">记录加载失败</td></tr>';
      }
    }

    $('uploadForm').addEventListener('submit', async (event) => {
      event.preventDefault();
      const file = $('fileInput').files[0];
      if (!file) {
        $('uploadResult').textContent = '请先选择文件';
        return;
      }
      const form = new FormData();
      form.append('file', file);
      const url = file.name.toLowerCase().endsWith('.zip') ? '/api/uploads/zip' : '/api/uploads/image';
      $('uploadResult').textContent = '正在上传并检测...';
      try {
        const response = await fetch(url, { method: 'POST', body: form });
        const data = await response.json();
        $('uploadResult').textContent = JSON.stringify(data, null, 2);
        await loadSummary();
        await loadRecords();
      } catch (err) {
        $('uploadResult').textContent = '上传失败：' + err;
      }
    });

    loadSummary();
    loadRecords();
    setInterval(() => { loadSummary(); loadRecords(); }, 4000);
  </script>
</body>
</html>
"""


REVIEW_HTML = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>人工审核系统</title>
  <style>
    :root { color-scheme: dark; }
    * { box-sizing: border-box; }
    body { margin: 0; background: #0b1119; color: #e6edf3; font-family: "Microsoft YaHei", "Segoe UI", sans-serif; }
    .wrap { max-width: 1180px; margin: 0 auto; padding: 24px 20px 60px; }
    h1 { margin: 0 0 18px; }
    .layout { display: grid; grid-template-columns: 340px 1fr; gap: 16px; }
    .panel { background: #111b28; border: 1px solid #22303f; border-radius: 14px; padding: 16px; }
    button { border: 0; border-radius: 8px; padding: 9px 14px; background: #06b6d4; color: #031018; font-weight: 700; cursor: pointer; margin-right: 6px; }
    button.warn { background: #f59e0b; }
    button.normal { background: #22c55e; }
    button.uncertain { background: #64748b; color: #fff; }
    table { width: 100%; border-collapse: collapse; margin-top: 10px; }
    th, td { text-align: left; padding: 8px; border-bottom: 1px solid #22303f; font-size: 13px; }
    .row { cursor: pointer; }
    .row:hover { background: #13202f; }
    .selected { outline: 1px solid #06b6d4; }
    img { max-width: 100%; border-radius: 10px; background: #080d13; }
    .pics { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
    select, input, textarea { width: 100%; background: #0a111b; color: #e6edf3; border: 1px solid #2b3a4a; border-radius: 8px; padding: 8px; margin: 6px 0 12px; }
    .muted { color: #8b98a9; }
    .pill { display: inline-block; padding: 3px 8px; border-radius: 999px; background: #1a2a3a; }
    .actions { margin-top: 12px; }
  </style>
</head>
<body>
  <main class="wrap">
    <h1>人工审核系统</h1>
    <div class="layout">
      <section class="panel">
        <h2>待审核记录</h2>
        <table>
          <thead><tr><th>编号</th><th>检测数</th><th>置信度</th></tr></thead>
          <tbody id="pendingBody"><tr><td colspan="3">加载中...</td></tr></tbody>
        </table>
      </section>
      <section class="panel" id="detailPanel">
        <p class="muted">点击左侧记录查看原图、标注图和检测框。</p>
      </section>
    </div>
  </main>
  <script>
    const $ = (id) => document.getElementById(id);
    let currentRecord = null;
    const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

    async function loadPending() {
      const page = await fetch('/api/records?review_status=pending&size=200').then((r) => r.json());
      $('pendingBody').innerHTML = page.items.map((item) => `
        <tr class="row" onclick="selectRecord(${item.id})">
          <td>${esc(item.record_code)}</td>
          <td>${item.detection_count}</td>
          <td>${item.avg_confidence.toFixed(3)}</td>
        </tr>`).join('') || '<tr><td colspan="3">暂无待审核记录</td></tr>';
    }

    async function selectRecord(id) {
      const data = await fetch('/api/records/' + id).then((r) => r.json());
      currentRecord = data.record;
      const detections = data.detections;
      $('detailPanel').innerHTML = `
        <h2>${esc(currentRecord.original_filename)}</h2>
        <div class="pics">
          <div><p class="muted">原图</p><img src="${currentRecord.original_url}" /></div>
          <div><p class="muted">标注图</p><img src="${currentRecord.annotated_url}" /></div>
        </div>
        <h3>检测框</h3>
        <table><thead><tr><th>类别</th><th>置信度</th><th>x1</th><th>y1</th><th>x2</th><th>y2</th></tr></thead>
        <tbody>${detections.map((d) => `<tr><td>${esc(d.class_name)}</td><td>${d.confidence.toFixed(3)}</td><td>${d.x1.toFixed(1)}</td><td>${d.y1.toFixed(1)}</td><td>${d.x2.toFixed(1)}</td><td>${d.y2.toFixed(1)}</td></tr>`).join('')}</tbody></table>
        <h3>审核意见</h3>
        <label>审核人</label><input id="reviewer" placeholder="审核人姓名" />
        <label>审核备注</label><textarea id="note" rows="3"></textarea>
        <label>优先级</label>
        <select id="priority"><option value="low">低</option><option value="medium" selected>中</option><option value="high">高</option><option value="critical">紧急</option></select>
        <label>维修负责人</label><input id="assignee" placeholder="可选" />
        <div class="actions">
          <button class="normal" onclick="submitReview('normal')">确认正常</button>
          <button class="warn" onclick="submitReview('fault')">确认异常并生成工单</button>
          <button class="uncertain" onclick="submitReview('uncertain')">无法判断</button>
        </div>`;
      document.querySelectorAll('.row').forEach((row) => row.classList.remove('selected'));
      event.target.closest('.row').classList.add('selected');
    }

    async function submitReview(decision) {
      if (!currentRecord) return;
      const body = {
        decision,
        note: $('note').value,
        reviewed_by: $('reviewer').value,
        priority: $('priority').value,
        assignee: $('assignee').value,
      };
      await fetch('/api/records/' + currentRecord.id + '/review', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(body),
      });
      currentRecord = null;
      $('detailPanel').innerHTML = '<p class="muted">审核已提交。</p>';
      loadPending();
    }

    window.selectRecord = selectRecord;
    window.submitReview = submitReview;
    loadPending();
    setInterval(loadPending, 4000);
  </script>
</body>
</html>
"""


REPAIR_HTML = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>维修工单系统</title>
  <style>
    :root { color-scheme: dark; }
    * { box-sizing: border-box; }
    body { margin: 0; background: #0b1119; color: #e6edf3; font-family: "Microsoft YaHei", "Segoe UI", sans-serif; }
    .wrap { max-width: 1180px; margin: 0 auto; padding: 24px 20px 60px; }
    h1 { margin: 0 0 18px; }
    .layout { display: grid; grid-template-columns: 400px 1fr; gap: 16px; }
    .panel { background: #111b28; border: 1px solid #22303f; border-radius: 14px; padding: 16px; }
    button { border: 0; border-radius: 8px; padding: 9px 14px; background: #06b6d4; color: #031018; font-weight: 700; cursor: pointer; margin-right: 6px; }
    button.green { background: #22c55e; }
    table { width: 100%; border-collapse: collapse; margin-top: 10px; }
    th, td { text-align: left; padding: 8px; border-bottom: 1px solid #22303f; font-size: 13px; }
    .row { cursor: pointer; }
    .row:hover { background: #13202f; }
    img { max-width: 100%; border-radius: 10px; background: #080d13; }
    .pics { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
    select, input, textarea { width: 100%; background: #0a111b; color: #e6edf3; border: 1px solid #2b3a4a; border-radius: 8px; padding: 8px; margin: 6px 0 12px; }
    .muted { color: #8b98a9; }
    .pill { display: inline-block; padding: 3px 8px; border-radius: 999px; background: #1a2a3a; }
  </style>
</head>
<body>
  <main class="wrap">
    <h1>维修工单系统</h1>
    <div class="layout">
      <section class="panel">
        <h2>工单列表</h2>
        <table>
          <thead><tr><th>工单</th><th>优先级</th><th>状态</th></tr></thead>
          <tbody id="orderBody"><tr><td colspan="3">加载中...</td></tr></tbody>
        </table>
      </section>
      <section class="panel" id="detailPanel">
        <p class="muted">点击左侧工单查看详情。</p>
      </section>
    </div>
  </main>
  <script>
    const $ = (id) => document.getElementById(id);
    let currentOrder = null;
    const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

    async function loadOrders() {
      const orders = await fetch('/api/repair-orders?size=200').then((r) => r.json());
      $('orderBody').innerHTML = orders.map((o) => `
        <tr class="row" onclick="selectOrder(${o.id})">
          <td>${esc(o.order_code)}</td>
          <td>${esc(o.priority)}</td>
          <td>${esc(o.status)}</td>
        </tr>`).join('') || '<tr><td colspan="3">暂无工单</td></tr>';
    }

    async function selectOrder(id) {
      const order = await fetch('/api/repair-orders/' + id).then((r) => r.json());
      const recordData = await fetch('/api/records/' + order.record_id).then((r) => r.json());
      currentOrder = order;
      const record = recordData.record;
      $('detailPanel').innerHTML = `
        <h2>${esc(order.order_code)}</h2>
        <p><span class="pill">${esc(order.status)}</span> · ${esc(order.priority)}</p>
        <p class="muted">${esc(order.description)}</p>
        <div class="pics">
          <div><p class="muted">原图</p><img src="${record.original_url}" /></div>
          <div><p class="muted">标注图</p><img src="${record.annotated_url}" /></div>
        </div>
        <h3>更新工单</h3>
        <label>状态</label>
        <select id="status"><option value="pending">待接单</option><option value="assigned">已接单</option><option value="repairing">维修中</option><option value="completed">已完成</option></select>
        <label>优先级</label>
        <select id="priority"><option value="low">低</option><option value="medium">中</option><option value="high">高</option><option value="critical">紧急</option></select>
        <label>负责人</label><input id="assignee" value="${esc(order.assignee || '')}" />
        <label>维修备注</label><textarea id="note" rows="3">${esc(order.repair_note || '')}</textarea>
        <button onclick="saveOrder()">保存</button>
        <button class="green" onclick="completeOrder()">标记维修完成</button>`;
    }

    async function saveOrder() {
      if (!currentOrder) return;
      await fetch('/api/repair-orders/' + currentOrder.id, {
        method: 'PATCH',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({status: $('status').value, priority: $('priority').value, assignee: $('assignee').value, repair_note: $('note').value}),
      });
      loadOrders();
    }

    async function completeOrder() {
      if (!currentOrder) return;
      await fetch('/api/repair-orders/' + currentOrder.id + '/complete', {method: 'POST'});
      $('detailPanel').innerHTML = '<p class="muted">维修已完成。</p>';
      loadOrders();
    }

    window.selectOrder = selectOrder;
    window.saveOrder = saveOrder;
    window.completeOrder = completeOrder;
    loadOrders();
    setInterval(loadOrders, 4000);
  </script>
</body>
</html>
"""


DEMO_HTML = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>检测演示与追踪</title>
  <style>
    :root { color-scheme: dark; }
    * { box-sizing: border-box; }
    body { margin: 0; background: #0b1119; color: #e6edf3; font-family: "Microsoft YaHei", "Segoe UI", sans-serif; }
    .wrap { max-width: 1220px; margin: 0 auto; padding: 24px 20px 60px; }
    h1 { margin: 0 0 18px; }
    .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; margin-bottom: 18px; }
    .card { background: #111b28; border: 1px solid #22303f; border-radius: 12px; padding: 16px; }
    .card b { display: block; font-size: 24px; }
    .layout { display: grid; grid-template-columns: 470px 1fr; gap: 16px; }
    .panel { background: #111b28; border: 1px solid #22303f; border-radius: 14px; padding: 16px; }
    table { width: 100%; border-collapse: collapse; margin-top: 10px; }
    th, td { text-align: left; padding: 8px; border-bottom: 1px solid #22303f; font-size: 12px; }
    .row { cursor: pointer; }
    .row:hover { background: #13202f; }
    img { max-width: 100%; border-radius: 10px; background: #080d13; }
    .pics { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
    .muted { color: #8b98a9; }
    .pill { display: inline-block; padding: 3px 8px; border-radius: 999px; background: #1a2a3a; }
    input, select { background: #0a111b; color: #e6edf3; border: 1px solid #2b3a4a; border-radius: 8px; padding: 8px; }
  </style>
</head>
<body>
  <main class="wrap">
    <h1>检测演示与追踪</h1>
    <section class="cards">
      <div class="card"><b id="total">0</b>检测记录</div>
      <div class="card"><b id="needs">0</b>待审核</div>
      <div class="card"><b id="fault">0</b>确认异常</div>
      <div class="card"><b id="repair">0</b>待维修</div>
      <div class="card"><b id="done">0</b>维修完成</div>
    </section>
    <section class="panel" style="margin-bottom:18px">
      <label>审核状态
        <select id="reviewFilter"><option value="">全部</option><option value="pending">待审核</option><option value="normal">正常</option><option value="fault">异常</option><option value="uncertain">无法判断</option></select>
      </label>
      <label>维修状态
        <select id="repairFilter"><option value="">全部</option><option value="pending">待接单</option><option value="assigned">已接单</option><option value="repairing">维修中</option><option value="completed">已完成</option></select>
      </label>
    </section>
    <div class="layout">
      <section class="panel">
        <h2>检测记录</h2>
        <table>
          <thead><tr><th>编号</th><th>文件名</th><th>检测</th><th>审核</th><th>维修</th></tr></thead>
          <tbody id="recordBody"><tr><td colspan="5">加载中...</td></tr></tbody>
        </table>
      </section>
      <section class="panel" id="detailPanel"><p class="muted">点击左侧记录查看完整参数。</p></section>
    </div>
  </main>
  <script>
    const $ = (id) => document.getElementById(id);
    const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

    async function loadSummary() {
      const s = await fetch('/api/summary').then((r) => r.json());
      $('total').textContent = s.total_records;
      $('needs').textContent = s.needs_review;
      $('fault').textContent = s.confirmed_fault;
      $('repair').textContent = s.pending_repair;
      $('done').textContent = s.completed_repair;
    }

    async function loadRecords() {
      const review = $('reviewFilter').value;
      const repair = $('repairFilter').value;
      const params = new URLSearchParams({size: '200'});
      if (review) params.set('review_status', review);
      if (repair) params.set('repair_status', repair);
      const page = await fetch('/api/records?' + params).then((r) => r.json());
      $('recordBody').innerHTML = page.items.map((item) => `
        <tr class="row" onclick="showRecord(${item.id})">
          <td>${esc(item.record_code)}</td>
          <td>${esc(item.original_filename)}</td>
          <td>${item.detection_count}</td>
          <td>${esc(item.review_status)}</td>
          <td>${esc(item.repair_status)}</td>
        </tr>`).join('') || '<tr><td colspan="5">暂无记录</td></tr>';
    }

    async function showRecord(id) {
      const data = await fetch('/api/records/' + id).then((r) => r.json());
      const r = data.record;
      $('detailPanel').innerHTML = `
        <h2>${esc(r.original_filename)}</h2>
        <p><span class="pill">${esc(r.detection_status)}</span> <span class="pill">${esc(r.review_status)}</span> <span class="pill">${esc(r.repair_status)}</span></p>
        <div class="pics"><div><p class="muted">原图</p><img src="${r.original_url}" /></div><div><p class="muted">标注图</p><img src="${r.annotated_url}" /></div></div>
        <table>
          <tr><td>图像尺寸</td><td>${r.width} × ${r.height}</td></tr>
          <tr><td>文件大小</td><td>${(r.file_size / 1024).toFixed(1)} KB</td></tr>
          <tr><td>模型</td><td>${esc(r.model_name)}</td></tr>
          <tr><td>检测数量</td><td>${r.detection_count}</td></tr>
          <tr><td>平均置信度</td><td>${r.avg_confidence.toFixed(4)}</td></tr>
          <tr><td>推理耗时</td><td>${r.elapsed_ms ? r.elapsed_ms.toFixed(1) + ' ms' : '-'}</td></tr>
          <tr><td>审核人</td><td>${esc(r.reviewed_by || '-')}</td></tr>
          <tr><td>审核备注</td><td>${esc(r.review_note || '-')}</td></tr>
        </table>
        <h3>检测框</h3>
        <table><thead><tr><th>类别</th><th>置信度</th><th>x1</th><th>y1</th><th>x2</th><th>y2</th></tr></thead>
        <tbody>${data.detections.map((d) => `<tr><td>${esc(d.class_name)}</td><td>${d.confidence.toFixed(3)}</td><td>${d.x1.toFixed(1)}</td><td>${d.y1.toFixed(1)}</td><td>${d.x2.toFixed(1)}</td><td>${d.y2.toFixed(1)}</td></tr>`).join('')}</tbody></table>`;
    }

    $('reviewFilter').addEventListener('change', loadRecords);
    $('repairFilter').addEventListener('change', loadRecords);
    window.showRecord = showRecord;
    loadSummary();
    loadRecords();
    setInterval(() => { loadSummary(); loadRecords(); }, 5000);
  </script>
</body>
</html>
"""


def get_page_html(mode: str) -> str:
    return {
        "upload": CONSOLE_HTML,
        "review": REVIEW_HTML,
        "repair": REPAIR_HTML,
        "demo": DEMO_HTML,
    }.get(mode, CONSOLE_HTML)

