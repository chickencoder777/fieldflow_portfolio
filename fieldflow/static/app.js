const $ = (s) => document.querySelector(s)
let me = null,
  page = 'dashboard'
const titles = {
  dashboard: 'Dashboard',
  'work-orders': 'Work orders',
  inspections: 'Inspections',
  assets: 'Assets',
  customers: 'Customers & sites',
  reports: 'Reports',
  admin: 'Administration',
}
async function api(p, o = {}) {
  let r = await fetch('/api' + p, {
      headers: { 'Content-Type': 'application/json' },
      ...o,
    }),
    d = await r.json().catch(() => ({}))
  if (!r.ok) throw Error(d.detail || 'Request failed')
  return d
}
const esc = (s) =>
  String(s ?? '').replace(
    /[&<>"']/g,
    (c) =>
      ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[
        c
      ]
  )
function toast(t) {
  let x = $('#toast')
  x.textContent = t
  x.classList.add('show')
  setTimeout(() => x.classList.remove('show'), 2600)
}
function pill(v) {
  let c = ['Completed', 'Passed', 'Operational'].includes(v)
    ? 'green'
    : ['High', 'Critical', 'Failed', 'Needs Service'].includes(v)
      ? 'red'
      : ['In Progress', 'Medium'].includes(v)
        ? 'blue'
        : 'amber'
  return `<span class="pill ${c}">${esc(v)}</span>`
}
function modal(h) {
  $('#modal-content').innerHTML = h
  $('#modal').classList.remove('hidden')
}
function close() {
  $('#modal').classList.add('hidden')
}
$('#modal-close').onclick = close
$('#modal').onclick = (e) => {
  if (e.target.id === 'modal') close()
}
$('#login-form').onsubmit = async (e) => {
  e.preventDefault()
  try {
    me = (
      await api('/login', {
        method: 'POST',
        body: JSON.stringify(Object.fromEntries(new FormData(e.target))),
      })
    ).user
    start()
  } catch (x) {
    $('#login-error').textContent = x.message
  }
}
async function start() {
  $('#login-screen').classList.add('hidden')
  $('#app').classList.remove('hidden')
  $('#user-name').textContent = me.name
  $('#user-role').textContent = me.role
  $('#avatar').textContent = me.name
    .split(' ')
    .map((x) => x[0])
    .join('')
  document
    .querySelectorAll('.manager-only')
    .forEach(
      (x) =>
        (x.style.display = ['admin', 'manager'].includes(me.role)
          ? 'flex'
          : 'none')
    )
  document
    .querySelectorAll('.admin-only')
    .forEach((x) => (x.style.display = me.role === 'admin' ? 'flex' : 'none'))
  $('#today').textContent = new Date().toLocaleDateString()
  go('dashboard')
}
$('#logout').onclick = async () => {
  await api('/logout', { method: 'POST' })
  me = null
  $('#app').classList.add('hidden')
  $('#login-screen').classList.remove('hidden')
}
$('#nav').onclick = (e) => {
  let b = e.target.closest('[data-page]')
  if (b) go(b.dataset.page)
}
function go(p) {
  page = p
  document
    .querySelectorAll('.nav-item')
    .forEach((b) => b.classList.toggle('active', b.dataset.page === p))
  $('#page-title').textContent = titles[p]
  $('#crumb').textContent = p.toUpperCase()
  render()
}
async function render() {
  let el = $('#content')
  el.innerHTML = '<div class="empty">Loading…</div>'
  try {
    if (page === 'dashboard') await dashboard(el)
    if (page === 'work-orders') await orders(el)
    if (page === 'inspections') await inspections(el)
    if (page === 'assets') await assets(el)
    if (page === 'customers') await customers(el)
    if (page === 'reports') await reports(el)
    if (page === 'admin') await admin(el)
  } catch (e) {
    el.innerHTML = `<div class="panel empty">${esc(e.message)}</div>`
  }
}
function metric(l, v, n) {
  return `<div class="metric"><div class="metric-label">${l}</div><div class="metric-value">${v}</div><div class="metric-note">${n}</div></div>`
}
async function dashboard(el) {
  let d = await api('/dashboard')
  el.innerHTML = `<div class="page-head"><div><h3>Good ${new Date().getHours() < 12 ? 'morning' : 'afternoon'}, ${esc(me.name.split(' ')[0])}</h3><p>Here’s what’s happening across your operations today.</p></div><button class="primary" onclick="go('work-orders')">View work orders →</button></div><div class="grid">${metric('Open work orders', d.counts.open, 'Needs attention')}${metric('In progress', d.counts.in_progress, 'Currently being handled')}${metric('Completed', d.counts.completed, 'All-time completed')}${metric('Registered assets', d.counts.assets, 'Across customer sites')}</div><div class="two-col"><div class="panel"><h4 class="panel-title">Recent activity</h4>${d.activity.map((a) => `<div class="activity"><span class="activity-dot"></span><div>${esc(a.message)}<span class="subtext">${esc(a.created_at)}</span></div></div>`).join('') || 'No activity yet'}</div><div class="panel"><h4 class="panel-title">Inspection health</h4><div class="metric-value">${d.counts.failed_inspections}</div><p class="muted">Failed inspections recorded</p><button class="secondary" onclick="go('inspections')">Review inspections</button><div class="detail-line">Failed inspections automatically create corrective work.</div></div></div>`
}
async function orders(el) {
  let rows = await api('/work-orders')
  el.innerHTML = `<div class="page-head"><div><h3>${me.role === 'technician' ? 'My assigned work' : 'Work order register'}</h3><p>Track maintenance requests from intake through completion.</p></div>${['admin', 'manager'].includes(me.role) ? '<button class="primary" id="new-order">＋ New work order</button>' : ''}</div><div class="toolbar"><input id="search-order" placeholder="Search title, site or asset…"><select id="filter-status"><option value="">All statuses</option>${['Open', 'In Progress', 'On Hold', 'Completed'].map((x) => `<option>${x}</option>`).join('')}</select></div><div class="table-wrap"><table><thead><tr><th>Work order</th><th>Site / asset</th><th>Assignee</th><th>Priority</th><th>Status</th><th>Due</th><th></th></tr></thead><tbody id="order-body"></tbody></table></div>`
  function draw() {
    let q = $('#search-order').value.toLowerCase(),
      s = $('#filter-status').value
    $('#order-body').innerHTML =
      rows
        .filter(
          (r) =>
            (r.title + r.site_name + (r.asset_tag || ''))
              .toLowerCase()
              .includes(q) &&
            (!s || r.status === s)
        )
        .map(
          (r) =>
            `<tr><td><b>#${r.id} · ${esc(r.title)}</b><span class="subtext">${esc(r.source)}</span></td><td>${esc(r.site_name)}<span class="subtext">${esc(r.asset_tag || 'No asset linked')}</span></td><td>${esc(r.assignee || 'Unassigned')}</td><td>${pill(r.priority)}</td><td>${pill(r.status)}</td><td>${esc(r.due_date || '—')}</td><td><button class="small-btn" onclick="changeStatus(${r.id},'${r.status}')">Update</button></td></tr>`
        )
        .join('') ||
      '<tr><td colspan="7" class="empty">No matching work orders.</td></tr>'
  }
  $('#search-order').oninput = draw
  $('#filter-status').onchange = draw
  draw()
  if ($('#new-order')) $('#new-order').onclick = newOrder
}
async function newOrder() {
  let [ss, aa, uu] = await Promise.all([
    api('/sites'),
    api('/assets'),
    api('/technicians'),
  ])
  modal(
    `<h3>Create work order</h3><p class="muted">Add a request and route it to a technician.</p><form id="order-form"><label>Title<input name="title" minlength="4" required></label><label>Description<textarea name="description" minlength="5" required></textarea></label><div class="form-grid"><label>Site<select name="site_id">${ss.map((s) => `<option value="${s.id}">${esc(s.name)}</option>`).join('')}</select></label><label>Asset<select name="asset_id"><option value="">No asset</option>${aa.map((a) => `<option value="${a.id}">${esc(a.asset_tag)} · ${esc(a.name)}</option>`).join('')}</select></label><label>Priority<select name="priority"><option>Low</option><option selected>Medium</option><option>High</option><option>Critical</option></select></label><label>Assign to<select name="assigned_to"><option value="">Unassigned</option>${uu.map((u) => `<option value="${u.id}">${esc(u.full_name)}</option>`).join('')}</select></label><label class="wide">Due date<input type="date" name="due_date"></label></div><button class="primary full">Create work order</button></form>`
  )
  $('#order-form').onsubmit = async (e) => {
    e.preventDefault()
    let x = Object.fromEntries(new FormData(e.target))
    for (let k of ['site_id', 'asset_id', 'assigned_to'])
      x[k] = x[k] ? Number(x[k]) : null
    try {
      await api('/work-orders', { method: 'POST', body: JSON.stringify(x) })
      close()
      toast('Work order created')
      render()
    } catch (err) {
      toast(err.message)
    }
  }
}
async function changeStatus(id, old) {
  modal(
    `<h3>Update work order #${id}</h3><label>New status<select id="new-status">${['Open', 'In Progress', 'On Hold', 'Completed'].map((x) => `<option ${x === old ? 'selected' : ''}>${x}</option>`).join('')}</select></label><button class="primary full" id="save-status">Save status</button>`
  )
  $('#save-status').onclick = async () => {
    try {
      await api(`/work-orders/${id}/status`, {
        method: 'PATCH',
        body: JSON.stringify({ status: $('#new-status').value }),
      })
      close()
      toast('Status updated')
      render()
    } catch (e) {
      toast(e.message)
    }
  }
}
async function inspections(el) {
  let [rr, aa] = await Promise.all([api('/inspections'), api('/assets')])
  el.innerHTML = `<div class="page-head"><div><h3>Inspection records</h3><p>Capture asset condition and trigger corrective work when required.</p></div>${['admin', 'manager', 'inspector'].includes(me.role) ? '<button class="primary" id="new-inspection">＋ Record inspection</button>' : ''}</div><div class="table-wrap"><table><thead><tr><th>Inspection</th><th>Asset</th><th>Inspector</th><th>Result</th><th>Corrective order</th><th>Date</th></tr></thead><tbody>${rr.map((r) => `<tr><td>#${r.id}</td><td><b>${esc(r.asset_tag)} · ${esc(r.asset_name)}</b></td><td>${esc(r.inspector)}</td><td>${pill(r.result)}</td><td>${r.corrective_work_order_id ? 'WO #' + r.corrective_work_order_id : '—'}</td><td>${esc(r.created_at)}</td></tr>`).join('') || '<tr><td colspan="6" class="empty">No inspections recorded.</td></tr>'}</tbody></table></div>`
  if ($('#new-inspection'))
    $('#new-inspection').onclick = () => {
      modal(
        `<h3>Record inspection</h3><p class="muted">A failed result automatically opens a high-priority corrective work order.</p><form id="insp-form"><label>Asset<select name="asset_id">${aa.map((a) => `<option value="${a.id}">${esc(a.asset_tag)} · ${esc(a.name)}</option>`).join('')}</select></label><label>Result<select name="result"><option>Passed</option><option>Failed</option><option>Needs Follow-up</option></select></label><label>Findings / notes<textarea name="notes" minlength="3" required></textarea></label><button class="primary full">Submit inspection</button></form>`
      )
      $('#insp-form').onsubmit = async (e) => {
        e.preventDefault()
        let x = Object.fromEntries(new FormData(e.target))
        x.asset_id = Number(x.asset_id)
        try {
          let d = await api('/inspections', {
            method: 'POST',
            body: JSON.stringify(x),
          })
          close()
          toast(
            d.corrective_work_order_id
              ? `Corrective work order #${d.corrective_work_order_id} created`
              : 'Inspection saved'
          )
          render()
        } catch (err) {
          toast(err.message)
        }
      }
    }
}
async function assets(el) {
  let rr = await api('/assets')
  el.innerHTML = `<div class="page-head"><div><h3>Asset register</h3><p>Equipment inventory across customer locations.</p></div><span class="pill blue">${rr.length} assets</span></div><div class="toolbar"><input id="asset-search" placeholder="Search tag, equipment or customer…"></div><div class="table-wrap"><table><thead><tr><th>Asset</th><th>Category</th><th>Customer / site</th><th>Status</th><th>Last service</th></tr></thead><tbody id="asset-body"></tbody></table></div>`
  function draw() {
    let q = $('#asset-search').value.toLowerCase()
    $('#asset-body').innerHTML =
      rr
        .filter((a) =>
          (a.asset_tag + a.name + a.customer_name + a.site_name)
            .toLowerCase()
            .includes(q)
        )
        .map(
          (a) =>
            `<tr><td><b>${esc(a.asset_tag)}</b><span class="subtext">${esc(a.name)}</span></td><td>${esc(a.category)}</td><td>${esc(a.customer_name)}<span class="subtext">${esc(a.site_name)}</span></td><td>${pill(a.status)}</td><td>${esc(a.last_service)}</td></tr>`
        )
        .join('') ||
      '<tr><td colspan="5" class="empty">No assets found.</td></tr>'
  }
  $('#asset-search').oninput = draw
  draw()
}
async function customers(el) {
  let [cc, ss] = await Promise.all([api('/customers'), api('/sites')])
  el.innerHTML = `<div class="page-head"><div><h3>Customer directory</h3><p>Customer accounts and their operational sites.</p></div><span class="pill blue">${cc.length} customers · ${ss.length} sites</span></div><div class="grid">${cc
    .map(
      (c) =>
        `<div class="panel"><h4 class="panel-title">${esc(c.name)}</h4><p class="muted">${esc(c.contact)}</p><div class="detail-line">${esc(c.email)}</div>${ss
          .filter((s) => s.customer_id === c.id)
          .map(
            (s) =>
              `<div class="detail-line"><b>Site</b>${esc(s.name)}<span class="subtext">${esc(s.address)}</span></div>`
          )
          .join('')}</div>`
    )
    .join('')}</div>`
}
async function reports(el) {
  let d = await api('/reports')
  let bars = (a) =>
    a
      .map(
        (x) =>
          `<div class="bar-row"><span>${esc(x.status || x.priority || x.result)}</span><div class="bar"><span style="width:${Math.max(4, (x.total / Math.max(1, ...a.map((y) => y.total))) * 100)}%"></span></div><b>${x.total}</b></div>`
      )
      .join('')
  el.innerHTML = `<div class="page-head"><div><h3>Operational reports</h3><p>Workload distribution and inspection outcomes.</p></div><span class="pill green">Live data</span></div><div class="two-col"><div class="panel"><h4 class="panel-title">Work orders by status</h4><div class="report-bars">${bars(d.by_status) || 'No data'}</div></div><div class="panel"><h4 class="panel-title">Work orders by priority</h4><div class="report-bars">${bars(d.by_priority) || 'No data'}</div></div></div><div class="panel"><h4 class="panel-title">Inspection outcomes</h4><div class="report-bars">${bars(d.inspections) || 'No inspections yet'}</div></div>`
}
async function admin(el) {
  let rr = await api('/users')
  el.innerHTML = `<div class="page-head"><div><h3>User administration</h3><p>Active accounts and access roles.</p></div><span class="pill blue">${rr.length} demo users</span></div><div class="table-wrap"><table><thead><tr><th>User</th><th>Username</th><th>Role</th><th>Account</th></tr></thead><tbody>${rr.map((u) => `<tr><td><b>${esc(u.full_name)}</b></td><td>${esc(u.username)}</td><td>${pill(u.role)}</td><td>${u.active ? 'Active' : 'Disabled'}</td></tr>`).join('')}</tbody></table></div><div class="panel"><h4 class="panel-title">Role model</h4><div class="detail-line"><b>Administrator</b>Full access and user directory.</div><div class="detail-line"><b>Manager</b>Work orders, inspections and reports.</div><div class="detail-line"><b>Technician</b>Assigned work and status updates.</div><div class="detail-line"><b>Inspector</b>Asset visibility and inspections.</div></div>`
}
;(async () => {
  try {
    me = (await api('/me')).user
    start()
  } catch (e) {}
})()
