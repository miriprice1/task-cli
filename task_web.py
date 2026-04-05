"""Flask web interface for task-cli."""
from flask import Flask, jsonify, request, render_template_string
import task_core

app = Flask(__name__)

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Task Manager</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: #f0f2f5;
      min-height: 100vh;
      display: flex;
      justify-content: center;
      padding: 2rem 1rem;
    }

    .container { width: 100%; max-width: 760px; }

    h1 {
      font-size: 1.6rem;
      color: #1a1a2e;
      margin-bottom: 1.5rem;
    }

    /* ── Add form ── */
    .add-form {
      display: grid;
      grid-template-columns: 1fr auto auto auto;
      gap: 0.5rem;
      margin-bottom: 1.5rem;
    }

    .add-form input[type="text"] {
      padding: 0.65rem 1rem;
      border: 1.5px solid #d1d5db;
      border-radius: 8px;
      font-size: 0.95rem;
      outline: none;
      transition: border-color 0.15s;
    }
    .add-form input[type="text"]:focus { border-color: #4f46e5; }

    .add-form select,
    .add-form input[type="date"] {
      padding: 0.65rem 0.75rem;
      border: 1.5px solid #d1d5db;
      border-radius: 8px;
      font-size: 0.88rem;
      background: #fff;
      outline: none;
      cursor: pointer;
      transition: border-color 0.15s;
    }
    .add-form select:focus,
    .add-form input[type="date"]:focus { border-color: #4f46e5; }

    /* ── Buttons ── */
    button {
      padding: 0.65rem 1.2rem;
      border: none;
      border-radius: 8px;
      font-size: 0.9rem;
      font-weight: 600;
      cursor: pointer;
      transition: opacity 0.15s;
    }
    button:hover { opacity: 0.85; }

    .btn-add      { background: #4f46e5; color: #fff; }
    .btn-done     { background: #10b981; color: #fff; padding: 0.35rem 0.7rem; font-size: 0.78rem; }
    .btn-rollback { background: #f59e0b; color: #fff; padding: 0.35rem 0.7rem; font-size: 0.78rem; }
    .btn-delete   { background: #ef4444; color: #fff; padding: 0.35rem 0.7rem; font-size: 0.78rem; }

    /* ── Filters ── */
    .filter-section { margin-bottom: 1.2rem; display: flex; flex-direction: column; gap: 0.5rem; }

    .filter-row { display: flex; align-items: center; gap: 0.4rem; flex-wrap: wrap; }

    .filter-label {
      font-size: 0.75rem;
      font-weight: 600;
      color: #6b7280;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      min-width: 60px;
    }

    .filter-btn {
      padding: 0.3rem 0.8rem;
      border-radius: 999px;
      background: #e5e7eb;
      color: #374151;
      font-size: 0.8rem;
      font-weight: 500;
    }
    .filter-btn.active       { background: #4f46e5; color: #fff; }
    .filter-btn.active-high  { background: #ef4444; color: #fff; }
    .filter-btn.active-medium{ background: #f59e0b; color: #fff; }
    .filter-btn.active-low   { background: #6b7280; color: #fff; }
    .filter-btn.active-overdue{ background: #dc2626; color: #fff; }

    /* ── Task list ── */
    .task-list { display: flex; flex-direction: column; gap: 0.55rem; }

    .task-card {
      background: #fff;
      border-radius: 10px;
      padding: 0.75rem 1rem;
      display: flex;
      align-items: center;
      gap: 0.75rem;
      box-shadow: 0 1px 3px rgba(0,0,0,0.07);
      border-left: 4px solid transparent;
    }

    .task-card.done        { opacity: 0.5; }
    .task-card.overdue     { border-left-color: #ef4444; background: #fff5f5; }
    .task-card.pri-high    { border-left-color: #ef4444; }
    .task-card.pri-medium  { border-left-color: #f59e0b; }
    .task-card.pri-low     { border-left-color: #9ca3af; }
    .task-card.done        { border-left-color: #d1d5db !important; }

    .task-id { font-size: 0.7rem; color: #9ca3af; min-width: 26px; text-align: right; }

    .task-body { flex: 1; display: flex; flex-direction: column; gap: 0.2rem; min-width: 0; }

    .task-desc {
      font-size: 0.93rem;
      color: #111827;
      word-break: break-word;
    }
    .task-card.done .task-desc { text-decoration: line-through; color: #9ca3af; }

    .task-sub { display: flex; align-items: center; gap: 0.5rem; flex-wrap: wrap; }

    .task-due {
      font-size: 0.72rem;
      color: #6b7280;
    }
    .task-due.overdue { color: #dc2626; font-weight: 600; }

    .task-actions { display: flex; gap: 0.35rem; flex-shrink: 0; }

    /* ── Badges ── */
    .badge {
      display: inline-block;
      padding: 0.15rem 0.5rem;
      border-radius: 999px;
      font-size: 0.7rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.03em;
    }
    .badge-pending  { background: #fef3c7; color: #92400e; }
    .badge-done     { background: #d1fae5; color: #065f46; }
    .badge-high     { background: #fee2e2; color: #991b1b; }
    .badge-medium   { background: #fef9c3; color: #854d0e; }
    .badge-low      { background: #f3f4f6; color: #4b5563; }

    /* ── Empty / Toast ── */
    .empty { text-align: center; color: #9ca3af; padding: 3rem 0; font-size: 0.95rem; }

    .toast {
      position: fixed;
      bottom: 1.5rem;
      left: 50%;
      transform: translateX(-50%) translateY(60px);
      background: #1f2937;
      color: #fff;
      padding: 0.65rem 1.2rem;
      border-radius: 8px;
      font-size: 0.88rem;
      opacity: 0;
      transition: transform 0.25s, opacity 0.25s;
      pointer-events: none;
    }
    .toast.show { transform: translateX(-50%) translateY(0); opacity: 1; }
  </style>
</head>
<body>
<div class="container">
  <h1>&#128203; Task Manager</h1>

  <!-- Add form -->
  <form class="add-form" id="addForm">
    <input id="descInput" type="text" placeholder="What needs to be done?" autocomplete="off" required />
    <select id="prioritySelect">
      <option value="medium">Medium</option>
      <option value="high">High</option>
      <option value="low">Low</option>
    </select>
    <input id="dueInput" type="date" title="Due date (optional)" />
    <button type="submit" class="btn-add">Add Task</button>
  </form>

  <!-- Filters -->
  <div class="filter-section">
    <div class="filter-row">
      <span class="filter-label">Status</span>
      <button class="filter-btn active" data-group="status" data-value="all">All</button>
      <button class="filter-btn" data-group="status" data-value="pending">Pending</button>
      <button class="filter-btn" data-group="status" data-value="done">Done</button>
    </div>
    <div class="filter-row">
      <span class="filter-label">Priority</span>
      <button class="filter-btn active" data-group="priority" data-value="all">All</button>
      <button class="filter-btn" data-group="priority" data-value="high">High</button>
      <button class="filter-btn" data-group="priority" data-value="medium">Medium</button>
      <button class="filter-btn" data-group="priority" data-value="low">Low</button>
      <button class="filter-btn" data-group="overdue" data-value="toggle">Overdue only</button>
    </div>
  </div>

  <div class="task-list" id="taskList"></div>
</div>

<div class="toast" id="toast"></div>

<script>
  const filters = { status: 'all', priority: 'all', overdue: false };
  const today = new Date().toISOString().slice(0, 10);

  function isOverdue(t) {
    return t.due_date && t.status !== 'done' && t.due_date < today;
  }

  function applyFilters(tasks) {
    return tasks.filter(t => {
      if (filters.status !== 'all' && t.status !== filters.status) return false;
      if (filters.priority !== 'all' && (t.priority || 'medium') !== filters.priority) return false;
      if (filters.overdue && !isOverdue(t)) return false;
      return true;
    });
  }

  function escHtml(s) {
    return String(s)
      .replace(/&/g,'&amp;').replace(/</g,'&lt;')
      .replace(/>/g,'&gt;').replace(/"/g,'&quot;');
  }

  function renderTasks(tasks) {
    const list = document.getElementById('taskList');
    const visible = applyFilters(tasks);

    if (!visible.length) {
      list.innerHTML = '<div class="empty">No tasks here.</div>';
      return;
    }

    list.innerHTML = visible.map(t => {
      const overdue   = isOverdue(t);
      const pri       = t.priority || 'medium';
      const cardClass = [
        t.status === 'done' ? 'done' : `pri-${pri}`,
        overdue ? 'overdue' : ''
      ].filter(Boolean).join(' ');

      const dueHtml = t.due_date
        ? `<span class="task-due ${overdue ? 'overdue' : ''}">
             Due: ${escHtml(t.due_date)}${overdue ? ' — OVERDUE' : ''}
           </span>`
        : '';

      const actionBtn = t.status !== 'done'
        ? `<button class="btn-done" onclick="markDone(${t.id})">Done</button>`
        : `<button class="btn-rollback" onclick="rollbackTask(${t.id})">Rollback</button>`;

      return `
        <div class="task-card ${cardClass}" data-id="${t.id}">
          <span class="task-id">#${t.id}</span>
          <div class="task-body">
            <span class="task-desc">${escHtml(t.description)}</span>
            <div class="task-sub">
              <span class="badge badge-${pri}">${pri}</span>
              <span class="badge badge-${t.status}">${t.status}</span>
              ${dueHtml}
            </div>
          </div>
          <div class="task-actions">
            ${actionBtn}
            <button class="btn-delete" onclick="deleteTask(${t.id})">Delete</button>
          </div>
        </div>`;
    }).join('');
  }

  async function refresh() {
    const res = await fetch('/api/tasks');
    renderTasks(await res.json());
  }

  // Add task
  document.getElementById('addForm').addEventListener('submit', async e => {
    e.preventDefault();
    const desc     = document.getElementById('descInput').value.trim();
    const priority = document.getElementById('prioritySelect').value;
    const due_date = document.getElementById('dueInput').value || null;
    if (!desc) return;

    const res = await fetch('/api/tasks', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ description: desc, priority, due_date })
    });
    if (res.ok) {
      document.getElementById('descInput').value = '';
      document.getElementById('dueInput').value = '';
      showToast('Task added.');
      refresh();
    }
  });

  // Actions
  async function markDone(id) {
    const res = await fetch(`/api/tasks/${id}/done`, { method: 'PATCH' });
    if (res.ok) { showToast('Marked as done.'); refresh(); }
  }

  async function rollbackTask(id) {
    const res = await fetch(`/api/tasks/${id}/pending`, { method: 'PATCH' });
    if (res.ok) { showToast('Task rolled back to pending.'); refresh(); }
  }

  async function deleteTask(id) {
    const res = await fetch(`/api/tasks/${id}`, { method: 'DELETE' });
    if (res.ok) { showToast('Task deleted.'); refresh(); }
  }

  // Filters
  document.querySelectorAll('.filter-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const group = btn.dataset.group;
      const value = btn.dataset.value;

      if (group === 'overdue') {
        filters.overdue = !filters.overdue;
        btn.classList.toggle('active-overdue', filters.overdue);
        btn.classList.toggle('active', filters.overdue);
      } else {
        document.querySelectorAll(`.filter-btn[data-group="${group}"]`)
          .forEach(b => b.className = b.className.replace(/active\\S*/g, '').trim());
        filters[group] = value;
        const activeClass = value !== 'all' ? `active-${value}` : 'active';
        btn.classList.add(activeClass);
      }
      refresh();
    });
  });

  function showToast(msg) {
    const t = document.getElementById('toast');
    t.textContent = msg;
    t.classList.add('show');
    setTimeout(() => t.classList.remove('show'), 2200);
  }

  refresh();
</script>
</body>
</html>"""


@app.get("/")
def index():
    return render_template_string(HTML)


@app.get("/api/tasks")
def api_list():
    priority = request.args.get("priority")
    overdue  = request.args.get("overdue") == "true"
    tasks = task_core.filter_tasks(task_core.load_tasks(), priority=priority, overdue=overdue)
    return jsonify(tasks)


@app.post("/api/tasks")
def api_add():
    data = request.get_json(silent=True) or {}
    description = (data.get("description") or "").strip()
    if not description:
        return jsonify({"error": "description required"}), 400
    priority = data.get("priority", "medium")
    if priority not in task_core.PRIORITIES:
        return jsonify({"error": f"priority must be one of {task_core.PRIORITIES}"}), 400
    due_date = data.get("due_date") or None
    task = task_core.add_task(description, priority=priority, due_date=due_date)
    return jsonify(task), 201


@app.patch("/api/tasks/<int:task_id>/done")
def api_done(task_id):
    task = task_core.mark_done(task_id)
    if task is None:
        return jsonify({"error": "not found"}), 404
    return jsonify(task)


@app.patch("/api/tasks/<int:task_id>/pending")
def api_rollback(task_id):
    task = task_core.rollback_task(task_id)
    if task is None:
        return jsonify({"error": "not found"}), 404
    return jsonify(task)


@app.delete("/api/tasks/<int:task_id>")
def api_delete(task_id):
    if not task_core.delete_task(task_id):
        return jsonify({"error": "not found"}), 404
    return "", 204


def run(host="127.0.0.1", port=5000, debug=False):
    print(f"Web interface running at http://{host}:{port}")
    app.run(host=host, port=port, debug=debug)
