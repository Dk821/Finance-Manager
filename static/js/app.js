/* ============================================
   AI-Powered Finance Manager – Frontend JS
   ============================================ */

// ──────────────────────────────────────────
// Utility Helpers
// ──────────────────────────────────────────
function formatCurrency(n) {
    return '₹' + Number(n || 0).toLocaleString('en-IN', { minimumFractionDigits: 0, maximumFractionDigits: 0 });
}

function showToast(message, type = 'success') {
    let container = document.querySelector('.toast-container');
    if (!container) {
        container = document.createElement('div');
        container.className = 'toast-container';
        document.body.appendChild(container);
    }
    const icons = { success: 'bi-check-circle-fill text-success', danger: 'bi-x-circle-fill text-danger', info: 'bi-info-circle-fill text-info', warning: 'bi-exclamation-triangle-fill text-warning' };
    const toast = document.createElement('div');
    toast.className = 'custom-toast';
    toast.innerHTML = `<i class="bi ${icons[type] || icons.info}"></i><span>${message}</span>`;
    container.appendChild(toast);
    setTimeout(() => { toast.style.opacity = '0'; toast.style.transform = 'translateX(100%)'; setTimeout(() => toast.remove(), 300); }, 3500);
}

async function apiCall(url, options = {}) {
    try {
        const res = await fetch(url, {
            headers: { 'Content-Type': 'application/json' },
            ...options,
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || 'Request failed');
        return data;
    } catch (err) {
        showToast(err.message, 'danger');
        throw err;
    }
}

const chartColors = [
    '#6366f1', '#8b5cf6', '#a855f7', '#ec4899', '#ef4444',
    '#f59e0b', '#10b981', '#06b6d4', '#3b82f6', '#f97316',
];

const categoryEmojis = {
    Food: '🍕', Travel: '✈️', Fuel: '⛽', Shopping: '🛍️',
    Bills: '📄', Entertainment: '🎬', Health: '🏥', Education: '📚', Others: '📦',
};

// ──────────────────────────────────────────
// DASHBOARD
// ──────────────────────────────────────────
let categoryChart = null;
let trendChart = null;

async function loadDashboard() {
    try {
        const data = await apiCall('/api/dashboard/summary');
        // Update stat cards
        document.getElementById('statIncome').textContent = formatCurrency(data.income);
        document.getElementById('statExpenses').textContent = formatCurrency(data.total_expenses);
        document.getElementById('statSavings').textContent = formatCurrency(data.total_savings);
        document.getElementById('statBalance').textContent = formatCurrency(data.balance);
        document.getElementById('currentIncome').textContent = data.income;

        // Category Doughnut Chart
        const cats = data.categories || {};
        const catLabels = Object.keys(cats);
        const catValues = Object.values(cats);

        if (catLabels.length > 0) {
            document.getElementById('noCategoryData').style.display = 'none';
            if (categoryChart) categoryChart.destroy();
            categoryChart = new Chart(document.getElementById('categoryChart'), {
                type: 'doughnut',
                data: {
                    labels: catLabels,
                    datasets: [{
                        data: catValues,
                        backgroundColor: chartColors.slice(0, catLabels.length),
                        borderWidth: 0,
                        hoverOffset: 8,
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    cutout: '65%',
                    plugins: {
                        legend: { position: 'bottom', labels: { color: '#94a3b8', padding: 12, font: { family: 'Inter' } } },
                    },
                },
            });
        }

        // Daily Trend Line Chart
        const daily = data.daily_spending || [];
        if (daily.length > 0) {
            document.getElementById('noTrendData').style.display = 'none';
            if (trendChart) trendChart.destroy();
            trendChart = new Chart(document.getElementById('trendChart'), {
                type: 'line',
                data: {
                    labels: daily.map(d => d.date),
                    datasets: [{
                        label: 'Daily Spending',
                        data: daily.map(d => d.amount),
                        borderColor: '#6366f1',
                        backgroundColor: 'rgba(99, 102, 241, 0.1)',
                        borderWidth: 2.5,
                        fill: true,
                        tension: 0.4,
                        pointRadius: 4,
                        pointBackgroundColor: '#6366f1',
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                        x: { grid: { color: 'rgba(255,255,255,0.04)' }, ticks: { color: '#94a3b8', font: { family: 'Inter' } } },
                        y: { grid: { color: 'rgba(255,255,255,0.04)' }, ticks: { color: '#94a3b8', font: { family: 'Inter' } } },
                    },
                    plugins: {
                        legend: { display: false },
                    },
                },
            });
        }

        // Budget Progress
        const budgets = data.budgets || [];
        const budgetEl = document.getElementById('budgetProgress');
        if (budgets.length > 0) {
            budgetEl.innerHTML = budgets.map(b => {
                const pct = Math.min((b.spent / b.limit) * 100, 100);
                const barColor = pct > 90 ? 'bg-danger' : pct > 70 ? 'bg-warning' : 'bg-success';
                return `
                    <div class="budget-item">
                        <div class="budget-item-header">
                            <span class="budget-item-label">${categoryEmojis[b.category] || ''} ${b.category}</span>
                            <span class="budget-item-amounts">${formatCurrency(b.spent)} / ${formatCurrency(b.limit)}</span>
                        </div>
                        <div class="progress">
                            <div class="progress-bar ${barColor}" style="width:${pct}%"></div>
                        </div>
                    </div>`;
            }).join('');
        }

    } catch (e) {
        console.error('Dashboard load error:', e);
    }
}

async function updateIncome() {
    const income = parseFloat(document.getElementById('newIncome').value);
    if (isNaN(income) || income < 0) { showToast('Please enter a valid income.', 'warning'); return; }
    try {
        await apiCall('/api/user/income', { method: 'PUT', body: JSON.stringify({ income }) });
        document.getElementById('currentIncome').textContent = income;
        bootstrap.Modal.getInstance(document.getElementById('incomeModal')).hide();
        showToast('Income updated!', 'success');
        loadDashboard();
    } catch { }
}

// ──────────────────────────────────────────
// EXPENSES
// ──────────────────────────────────────────
async function loadExpenses() {
    const category = document.getElementById('filterCategory')?.value || 'All';
    const startDate = document.getElementById('filterStartDate')?.value || '';
    const endDate = document.getElementById('filterEndDate')?.value || '';

    let url = '/api/expenses?category=' + encodeURIComponent(category);
    if (startDate) url += '&start_date=' + startDate;
    if (endDate) url += '&end_date=' + endDate;

    try {
        const expenses = await apiCall(url);
        const tbody = document.getElementById('expensesBody');
        if (!tbody) return;

        if (expenses.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="text-center text-muted py-4">No expenses found. Click "Add Expense" to get started!</td></tr>';
        } else {
            tbody.innerHTML = expenses.map(e => `
                <tr>
                    <td>${e.date}</td>
                    <td><strong>${e.merchant}</strong></td>
                    <td><span class="category-badge">${categoryEmojis[e.category] || ''} ${e.category}</span></td>
                    <td class="text-danger fw-bold">${formatCurrency(e.amount)}</td>
                    <td class="text-muted">${e.notes || '-'}</td>
                    <td>
                        <button class="btn btn-sm btn-outline-primary me-1" onclick="editExpense(${e.id}, '${e.merchant.replace(/'/g, "\\'")}', ${e.amount}, '${e.category}', '${e.date}', '${(e.notes || '').replace(/'/g, "\\'")}')" >
                            <i class="bi bi-pencil"></i>
                        </button>
                        <button class="btn btn-sm btn-outline-danger" onclick="deleteExpense(${e.id})">
                            <i class="bi bi-trash"></i>
                        </button>
                    </td>
                </tr>
            `).join('');
        }

        // Update stats
        const total = expenses.reduce((s, e) => s + e.amount, 0);
        const count = expenses.length;
        const avg = count > 0 ? total / count : 0;
        document.getElementById('expenseTotal').textContent = formatCurrency(total);
        document.getElementById('expenseCount').textContent = count;
        document.getElementById('expenseAvg').textContent = formatCurrency(avg);
    } catch { }
}

function resetExpenseForm() {
    document.getElementById('expenseId').value = '';
    document.getElementById('expMerchant').value = '';
    document.getElementById('expAmount').value = '';
    document.getElementById('expCategory').value = 'Food';
    document.getElementById('expDate').value = new Date().toISOString().split('T')[0];
    document.getElementById('expNotes').value = '';
    document.getElementById('expenseModalTitle').innerHTML = '<i class="bi bi-plus-circle"></i> Add Expense';
}

function editExpense(id, merchant, amount, category, date, notes) {
    document.getElementById('expenseId').value = id;
    document.getElementById('expMerchant').value = merchant;
    document.getElementById('expAmount').value = amount;
    document.getElementById('expCategory').value = category;
    document.getElementById('expDate').value = date;
    document.getElementById('expNotes').value = notes;
    document.getElementById('expenseModalTitle').innerHTML = '<i class="bi bi-pencil"></i> Edit Expense';
    new bootstrap.Modal(document.getElementById('expenseModal')).show();
}

async function saveExpense() {
    const id = document.getElementById('expenseId').value;
    const payload = {
        merchant: document.getElementById('expMerchant').value.trim(),
        amount: parseFloat(document.getElementById('expAmount').value),
        category: document.getElementById('expCategory').value,
        date: document.getElementById('expDate').value,
        notes: document.getElementById('expNotes').value.trim(),
    };

    if (!payload.merchant || isNaN(payload.amount) || !payload.date) {
        showToast('Please fill all required fields.', 'warning');
        return;
    }

    try {
        if (id) {
            await apiCall(`/api/expenses/${id}`, { method: 'PUT', body: JSON.stringify(payload) });
            showToast('Expense updated!');
        } else {
            await apiCall('/api/expenses', { method: 'POST', body: JSON.stringify(payload) });
            showToast('Expense added!');
        }
        bootstrap.Modal.getInstance(document.getElementById('expenseModal')).hide();
        loadExpenses();
    } catch { }
}

async function deleteExpense(id) {
    if (!confirm('Delete this expense?')) return;
    try {
        await apiCall(`/api/expenses/${id}`, { method: 'DELETE' });
        showToast('Expense deleted!');
        loadExpenses();
    } catch { }
}

// ──────────────────────────────────────────
// BUDGETS
// ──────────────────────────────────────────
async function loadBudgets() {
    try {
        const budgets = await apiCall('/api/budgets');
        const container = document.getElementById('budgetCards');
        const noBudgets = document.getElementById('noBudgets');
        if (!container) return;

        if (budgets.length === 0) {
            if (noBudgets) noBudgets.style.display = 'block';
            return;
        }

        if (noBudgets) noBudgets.style.display = 'none';

        // Also get spending data to show progress
        const summary = await apiCall('/api/dashboard/summary');
        const categories = summary.categories || {};

        container.innerHTML = budgets.map(b => {
            const spent = categories[b.category] || 0;
            const pct = Math.min((spent / b.limit_amount) * 100, 100);
            const barColor = pct > 90 ? 'bg-danger' : pct > 70 ? 'bg-warning' : 'bg-success';
            const remaining = b.limit_amount - spent;
            return `
                <div class="col-md-6 col-lg-4">
                    <div class="budget-card">
                        <div class="budget-card-header">
                            <span class="budget-card-category">${categoryEmojis[b.category] || ''} ${b.category}</span>
                            <button class="btn btn-sm btn-outline-danger" onclick="deleteBudget(${b.id})"><i class="bi bi-trash"></i></button>
                        </div>
                        <div class="budget-card-amount">${formatCurrency(b.limit_amount)}</div>
                        <div class="saving-progress-text mt-2">
                            <span>Spent: ${formatCurrency(spent)}</span>
                            <span class="${remaining < 0 ? 'text-danger' : 'text-success'}">${remaining >= 0 ? 'Left: ' + formatCurrency(remaining) : 'Over: ' + formatCurrency(Math.abs(remaining))}</span>
                        </div>
                        <div class="progress mt-1">
                            <div class="progress-bar ${barColor}" style="width:${pct}%"></div>
                        </div>
                    </div>
                </div>`;
        }).join('');
    } catch { }
}

async function saveBudget() {
    const payload = {
        category: document.getElementById('budgetCategory').value,
        limit_amount: parseFloat(document.getElementById('budgetAmount').value),
    };
    if (isNaN(payload.limit_amount) || payload.limit_amount <= 0) {
        showToast('Please enter a valid amount.', 'warning');
        return;
    }
    try {
        await apiCall('/api/budgets', { method: 'POST', body: JSON.stringify(payload) });
        showToast('Budget saved!');
        bootstrap.Modal.getInstance(document.getElementById('budgetModal')).hide();
        loadBudgets();
    } catch { }
}

async function deleteBudget(id) {
    if (!confirm('Delete this budget?')) return;
    try {
        await apiCall(`/api/budgets/${id}`, { method: 'DELETE' });
        showToast('Budget deleted!');
        loadBudgets();
    } catch { }
}

async function getAIBudget() {
    const card = document.getElementById('aiBudgetCard');
    const body = document.getElementById('aiBudgetRecommendation');
    card.style.display = 'block';
    body.innerHTML = '<div class="ai-loading"><div class="spinner-border spinner-border-sm text-success"></div><span>Generating AI budget plan...</span></div>';
    try {
        const data = await apiCall('/api/ai/budget-recommend', { method: 'POST', body: JSON.stringify({}) });
        const rec = data.recommendation;
        if (typeof rec === 'object' && rec !== null) {
            body.innerHTML = '<div class="row g-3">' + Object.entries(rec).map(([k, v]) => `
                <div class="col-md-4 col-6">
                    <div class="stat-card stat-savings" style="cursor:pointer" onclick="applyBudget('${k}', ${v})">
                        <div class="stat-info">
                            <span class="stat-label">${k}</span>
                            <span class="stat-value fs-6">${formatCurrency(v)}</span>
                        </div>
                    </div>
                </div>`).join('') + '</div><p class="text-muted mt-2 small">Click any category to add it as a budget.</p>';
        } else {
            body.innerHTML = `<pre>${rec}</pre>`;
        }
    } catch { body.innerHTML = '<p class="text-muted">Could not get AI recommendations.</p>'; }
}

async function applyBudget(category, amount) {
    try {
        await apiCall('/api/budgets', { method: 'POST', body: JSON.stringify({ category, limit_amount: amount }) });
        showToast(`Budget for ${category} set to ${formatCurrency(amount)}!`);
        loadBudgets();
    } catch { }
}

// ──────────────────────────────────────────
// SAVINGS
// ──────────────────────────────────────────
async function loadSavings() {
    try {
        const goals = await apiCall('/api/savings');
        const container = document.getElementById('savingsCards');
        const noSavings = document.getElementById('noSavings');
        if (!container) return;

        if (goals.length === 0) {
            if (noSavings) noSavings.style.display = 'block';
            return;
        }

        if (noSavings) noSavings.style.display = 'none';

        let totalSaved = 0, totalTarget = 0;
        goals.forEach(g => { totalSaved += g.current_amount; totalTarget += g.target_amount; });

        document.getElementById('totalSaved').textContent = formatCurrency(totalSaved);
        document.getElementById('totalTarget').textContent = formatCurrency(totalTarget);
        document.getElementById('activeGoals').textContent = goals.length;

        container.innerHTML = goals.map(g => {
            const pct = g.progress || 0;
            const barColor = pct >= 100 ? 'bg-success' : pct > 50 ? 'bg-primary' : 'bg-warning';
            return `
                <div class="col-md-6 col-lg-4">
                    <div class="saving-card">
                        <div class="saving-card-header">
                            <div>
                                <div class="saving-card-title">${g.goal_name}</div>
                                ${g.deadline ? `<div class="saving-card-deadline"><i class="bi bi-calendar3"></i> ${g.deadline}</div>` : ''}
                            </div>
                            <div class="d-flex gap-1">
                                <button class="btn btn-sm btn-outline-primary" onclick="editSaving(${g.id}, '${g.goal_name.replace(/'/g, "\\'")}', ${g.target_amount}, ${g.current_amount}, '${g.deadline || ''}')"><i class="bi bi-pencil"></i></button>
                                <button class="btn btn-sm btn-outline-danger" onclick="deleteSaving(${g.id})"><i class="bi bi-trash"></i></button>
                            </div>
                        </div>
                        <div class="saving-progress-text">
                            <span>${formatCurrency(g.current_amount)}</span>
                            <span>${formatCurrency(g.target_amount)}</span>
                        </div>
                        <div class="progress mb-2">
                            <div class="progress-bar ${barColor}" style="width:${pct}%"></div>
                        </div>
                        <div class="text-center"><small class="text-muted">${pct.toFixed(1)}% complete</small></div>
                    </div>
                </div>`;
        }).join('');
    } catch { }
}

function resetSavingForm() {
    document.getElementById('savingId').value = '';
    document.getElementById('savGoalName').value = '';
    document.getElementById('savTarget').value = '';
    document.getElementById('savCurrent').value = '0';
    document.getElementById('savDeadline').value = '';
    document.getElementById('savingModalTitle').innerHTML = '<i class="bi bi-piggy-bank-fill"></i> New Savings Goal';
}

function editSaving(id, name, target, current, deadline) {
    document.getElementById('savingId').value = id;
    document.getElementById('savGoalName').value = name;
    document.getElementById('savTarget').value = target;
    document.getElementById('savCurrent').value = current;
    document.getElementById('savDeadline').value = deadline;
    document.getElementById('savingModalTitle').innerHTML = '<i class="bi bi-pencil"></i> Edit Goal';
    new bootstrap.Modal(document.getElementById('savingModal')).show();
}

async function saveSaving() {
    const id = document.getElementById('savingId').value;
    const payload = {
        goal_name: document.getElementById('savGoalName').value.trim(),
        target_amount: parseFloat(document.getElementById('savTarget').value),
        current_amount: parseFloat(document.getElementById('savCurrent').value) || 0,
        deadline: document.getElementById('savDeadline').value || null,
    };

    if (!payload.goal_name || isNaN(payload.target_amount) || payload.target_amount <= 0) {
        showToast('Please fill goal name and target amount.', 'warning');
        return;
    }

    try {
        if (id) {
            await apiCall(`/api/savings/${id}`, { method: 'PUT', body: JSON.stringify(payload) });
            showToast('Goal updated!');
        } else {
            await apiCall('/api/savings', { method: 'POST', body: JSON.stringify(payload) });
            showToast('Goal created!');
        }
        bootstrap.Modal.getInstance(document.getElementById('savingModal')).hide();
        loadSavings();
    } catch { }
}

async function deleteSaving(id) {
    if (!confirm('Delete this savings goal?')) return;
    try {
        await apiCall(`/api/savings/${id}`, { method: 'DELETE' });
        showToast('Goal deleted!');
        loadSavings();
    } catch { }
}

// ──────────────────────────────────────────
// RECURRING EXPENSES (SUBSCRIPTIONS)
// ──────────────────────────────────────────
function resetRecurringForm() {
    document.getElementById('recName').value = '';
    document.getElementById('recAmount').value = '';
    document.getElementById('recCategory').value = 'Bills';
    document.getElementById('recFrequency').value = 'monthly';
    document.getElementById('recNextDue').value = '';
}

async function loadRecurring() {
    try {
        const items = await apiCall('/api/recurring');
        const container = document.getElementById('recurringCards');
        const noEl = document.getElementById('noRecurring');
        if (!container) return;

        const active = items.filter(i => i.is_active);
        const total = active.reduce((s, i) => s + i.amount, 0);
        document.getElementById('recurringTotal').textContent = formatCurrency(total);
        document.getElementById('recurringCount').textContent = active.length;

        if (active.length > 0) {
            const nextDue = active.sort((a, b) => a.next_due.localeCompare(b.next_due))[0];
            document.getElementById('recurringNextDue').textContent = new Date(nextDue.next_due).toLocaleDateString('en-IN', { day: 'numeric', month: 'short' });
        }

        if (items.length === 0) {
            if (noEl) noEl.style.display = 'block';
            return;
        }

        if (noEl) noEl.style.display = 'none';

        container.innerHTML = items.map(r => {
            const freqBadge = { monthly: 'primary', weekly: 'info', yearly: 'warning' };
            return `
                <div class="col-md-6 col-lg-4">
                    <div class="glass-card h-100 ${!r.is_active ? 'opacity-50' : ''}">
                        <div class="d-flex justify-content-between align-items-start mb-2">
                            <h5 class="mb-0">${categoryEmojis[r.category] || ''} ${r.name}</h5>
                            <span class="badge bg-${freqBadge[r.frequency] || 'secondary'}">${r.frequency}</span>
                        </div>
                        <div class="fs-4 fw-bold text-primary mb-2">${formatCurrency(r.amount)}</div>
                        <div class="small text-muted mb-3"><i class="bi bi-calendar3"></i> Next: ${new Date(r.next_due).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })}</div>
                        <div class="d-flex gap-2">
                            <button class="btn btn-sm btn-outline-${r.is_active ? 'warning' : 'success'}" onclick="toggleRecurring(${r.id}, ${!r.is_active})">
                                <i class="bi bi-${r.is_active ? 'pause' : 'play'}"></i> ${r.is_active ? 'Pause' : 'Resume'}
                            </button>
                            <button class="btn btn-sm btn-outline-danger" onclick="deleteRecurring(${r.id})"><i class="bi bi-trash"></i></button>
                        </div>
                    </div>
                </div>`;
        }).join('');
    } catch { }
}

async function saveRecurring() {
    const payload = {
        name: document.getElementById('recName').value.trim(),
        amount: parseFloat(document.getElementById('recAmount').value),
        category: document.getElementById('recCategory').value,
        frequency: document.getElementById('recFrequency').value,
        next_due: document.getElementById('recNextDue').value,
    };
    if (!payload.name || isNaN(payload.amount) || !payload.next_due) {
        showToast('Please fill all fields.', 'warning'); return;
    }
    try {
        await apiCall('/api/recurring', { method: 'POST', body: JSON.stringify(payload) });
        showToast('Subscription added!');
        bootstrap.Modal.getInstance(document.getElementById('recurringModal')).hide();
        loadRecurring();
    } catch { }
}

async function toggleRecurring(id, active) {
    try {
        await apiCall(`/api/recurring/${id}`, { method: 'PUT', body: JSON.stringify({ is_active: active }) });
        showToast(active ? 'Resumed!' : 'Paused!');
        loadRecurring();
    } catch { }
}

async function deleteRecurring(id) {
    if (!confirm('Delete this subscription?')) return;
    try {
        await apiCall(`/api/recurring/${id}`, { method: 'DELETE' });
        showToast('Deleted!');
        loadRecurring();
    } catch { }
}

// ──────────────────────────────────────────
// BILL REMINDERS
// ──────────────────────────────────────────
async function loadReminders(filter = 'all') {
    try {
        const items = await apiCall(`/api/reminders?show=${filter}`);
        const container = document.getElementById('remindersList');
        if (!container) return;

        const paid = items.filter(i => i.is_paid).length;
        const pending = items.filter(i => !i.is_paid).length;
        const dueAmount = items.filter(i => !i.is_paid).reduce((s, i) => s + i.amount, 0);

        const dueEl = document.getElementById('reminderDue');
        const paidEl = document.getElementById('reminderPaid');
        const pendingEl = document.getElementById('reminderPending');
        if (dueEl) dueEl.textContent = formatCurrency(dueAmount);
        if (paidEl) paidEl.textContent = paid;
        if (pendingEl) pendingEl.textContent = pending;

        if (items.length === 0) {
            container.innerHTML = '<p class="text-center text-muted py-4">No reminders found.</p>';
            return;
        }

        container.innerHTML = items.map(b => {
            const overdue = b.is_overdue;
            const statusBadge = b.is_paid ? '<span class="badge bg-success">Paid</span>' :
                overdue ? '<span class="badge bg-danger">Overdue</span>' :
                    '<span class="badge bg-warning">Upcoming</span>';
            return `
                <div class="d-flex justify-content-between align-items-center py-3 border-bottom" style="border-color:rgba(255,255,255,0.06)!important">
                    <div class="d-flex align-items-center gap-3">
                        <div class="fs-3">${overdue && !b.is_paid ? '🔴' : b.is_paid ? '✅' : '🔔'}</div>
                        <div>
                            <div class="fw-bold">${b.title} ${statusBadge}</div>
                            <small class="text-muted"><i class="bi bi-calendar3"></i> Due: ${new Date(b.due_date).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })} · ${b.category}</small>
                            ${b.notes ? `<br><small class="text-muted">${b.notes}</small>` : ''}
                        </div>
                    </div>
                    <div class="d-flex align-items-center gap-2">
                        <span class="fw-bold ${overdue ? 'text-danger' : 'text-primary'}">${formatCurrency(b.amount)}</span>
                        ${!b.is_paid ? `<button class="btn btn-sm btn-outline-success" onclick="markPaid(${b.id})"><i class="bi bi-check-lg"></i></button>` : ''}
                        <button class="btn btn-sm btn-outline-danger" onclick="deleteReminder(${b.id})"><i class="bi bi-trash"></i></button>
                    </div>
                </div>`;
        }).join('');
    } catch { }
}

function filterReminders(filter, btn) {
    document.querySelectorAll('#reminderTabs button').forEach(b => b.classList.remove('active'));
    if (btn) btn.classList.add('active');
    loadReminders(filter);
}

async function saveReminder() {
    const payload = {
        title: document.getElementById('remTitle').value.trim(),
        amount: parseFloat(document.getElementById('remAmount').value),
        due_date: document.getElementById('remDueDate').value,
        category: document.getElementById('remCategory').value,
        notes: document.getElementById('remNotes').value.trim(),
    };
    if (!payload.title || isNaN(payload.amount) || !payload.due_date) {
        showToast('Please fill all required fields.', 'warning'); return;
    }
    try {
        await apiCall('/api/reminders', { method: 'POST', body: JSON.stringify(payload) });
        showToast('Reminder created!');
        bootstrap.Modal.getInstance(document.getElementById('reminderModal')).hide();
        loadReminders('all');
    } catch { }
}

async function markPaid(id) {
    try {
        await apiCall(`/api/reminders/${id}/pay`, { method: 'PUT' });
        showToast('Marked as paid!', 'success');
        loadReminders('all');
    } catch { }
}

async function deleteReminder(id) {
    if (!confirm('Delete this reminder?')) return;
    try {
        await apiCall(`/api/reminders/${id}`, { method: 'DELETE' });
        showToast('Deleted!');
        loadReminders('all');
    } catch { }
}

// ──────────────────────────────────────────
// INCOME SOURCES
// ──────────────────────────────────────────
async function loadIncomeSources() {
    try {
        const data = await apiCall('/api/income-sources');
        const container = document.getElementById('incomeCards');
        const noEl = document.getElementById('noIncome');
        if (!container) return;

        document.getElementById('totalMonthlyIncome').textContent = formatCurrency(data.total_monthly);
        const active = data.sources.filter(s => s.is_active);
        document.getElementById('totalIncomeSources').textContent = active.length;

        if (data.sources.length === 0) {
            if (noEl) noEl.style.display = 'block';
            return;
        }
        if (noEl) noEl.style.display = 'none';

        container.innerHTML = data.sources.map(s => {
            const freqColors = { monthly: 'primary', weekly: 'info', yearly: 'warning', 'one-time': 'secondary' };
            return `
                <div class="col-md-6 col-lg-4">
                    <div class="glass-card h-100 ${!s.is_active ? 'opacity-50' : ''}">
                        <div class="d-flex justify-content-between align-items-start mb-2">
                            <h5 class="mb-0">💰 ${s.source_name}</h5>
                            <span class="badge bg-${freqColors[s.frequency] || 'secondary'}">${s.frequency}</span>
                        </div>
                        <div class="fs-4 fw-bold text-success mb-2">${formatCurrency(s.amount)}</div>
                        ${s.date_received ? `<small class="text-muted"><i class="bi bi-calendar3"></i> Received: ${new Date(s.date_received).toLocaleDateString('en-IN')}</small>` : ''}
                        <div class="d-flex gap-2 mt-3">
                            <button class="btn btn-sm btn-outline-${s.is_active ? 'warning' : 'success'}" onclick="toggleIncome(${s.id}, ${!s.is_active})">
                                <i class="bi bi-${s.is_active ? 'pause' : 'play'}"></i> ${s.is_active ? 'Deactivate' : 'Activate'}
                            </button>
                            <button class="btn btn-sm btn-outline-danger" onclick="deleteIncomeSource(${s.id})"><i class="bi bi-trash"></i></button>
                        </div>
                    </div>
                </div>`;
        }).join('');
    } catch { }
}

async function saveIncomeSource() {
    const payload = {
        source_name: document.getElementById('incName').value.trim(),
        amount: parseFloat(document.getElementById('incAmount').value),
        frequency: document.getElementById('incFrequency').value,
        date_received: document.getElementById('incDate').value || null,
    };
    if (!payload.source_name || isNaN(payload.amount)) {
        showToast('Please fill all required fields.', 'warning'); return;
    }
    try {
        await apiCall('/api/income-sources', { method: 'POST', body: JSON.stringify(payload) });
        showToast('Income source added!');
        bootstrap.Modal.getInstance(document.getElementById('incomeModal')).hide();
        loadIncomeSources();
    } catch { }
}

async function toggleIncome(id, active) {
    try {
        await apiCall(`/api/income-sources/${id}`, { method: 'PUT', body: JSON.stringify({ is_active: active }) });
        showToast(active ? 'Activated!' : 'Deactivated!');
        loadIncomeSources();
    } catch { }
}

async function deleteIncomeSource(id) {
    if (!confirm('Delete this income source?')) return;
    try {
        await apiCall(`/api/income-sources/${id}`, { method: 'DELETE' });
        showToast('Deleted!');
        loadIncomeSources();
    } catch { }
}

// ──────────────────────────────────────────
// REPORTS & ANALYTICS
// ──────────────────────────────────────────
let reportCatChart = null;
let reportBarChart = null;
let currentReportType = 'monthly';

function switchReport(type) {
    currentReportType = type;
    document.getElementById('btnMonthly').classList.toggle('active', type === 'monthly');
    document.getElementById('btnYearly').classList.toggle('active', type === 'yearly');
    document.getElementById('monthSelector').style.display = type === 'monthly' ? 'block' : 'none';
    document.getElementById('topMerchantsCard').style.display = type === 'monthly' ? 'block' : 'none';
    loadReport();
}

async function loadReport() {
    const month = document.getElementById('reportMonth')?.value;
    const year = document.getElementById('reportYear')?.value;

    try {
        if (currentReportType === 'monthly') {
            const data = await apiCall(`/api/reports/monthly?month=${month}&year=${year}`);
            document.getElementById('reportTotal').textContent = formatCurrency(data.total);
            document.getElementById('reportIncome').textContent = formatCurrency(data.income);
            document.getElementById('reportSavingsRate').textContent = data.savings_rate + '%';
            document.getElementById('reportCatCount').textContent = data.categories.length;
            document.getElementById('chartTitle1').textContent = 'Category Breakdown';
            document.getElementById('chartTitle2').textContent = 'Daily Spending';

            // Category Pie Chart
            if (reportCatChart) reportCatChart.destroy();
            if (data.categories.length > 0) {
                reportCatChart = new Chart(document.getElementById('reportCatChart'), {
                    type: 'doughnut',
                    data: {
                        labels: data.categories.map(c => c.name),
                        datasets: [{ data: data.categories.map(c => c.amount), backgroundColor: chartColors, borderWidth: 0 }]
                    },
                    options: { responsive: true, maintainAspectRatio: false, cutout: '60%', plugins: { legend: { position: 'bottom', labels: { color: '#94a3b8' } } } }
                });
            }

            // Daily Bar Chart
            if (reportBarChart) reportBarChart.destroy();
            if (data.daily.length > 0) {
                reportBarChart = new Chart(document.getElementById('reportBarChart'), {
                    type: 'bar',
                    data: {
                        labels: data.daily.map(d => d.date.split('-')[2]),
                        datasets: [{ label: 'Amount', data: data.daily.map(d => d.amount), backgroundColor: 'rgba(99, 102, 241, 0.7)', borderRadius: 6 }]
                    },
                    options: { responsive: true, maintainAspectRatio: false, scales: { x: { grid: { display: false }, ticks: { color: '#94a3b8' } }, y: { grid: { color: 'rgba(255,255,255,0.04)' }, ticks: { color: '#94a3b8' } } }, plugins: { legend: { display: false } } }
                });
            }

            // Top Merchants
            const tmEl = document.getElementById('topMerchants');
            if (data.top_merchants.length > 0) {
                tmEl.innerHTML = data.top_merchants.map((m, i) => `
                    <div class="d-flex justify-content-between py-2 ${i < data.top_merchants.length - 1 ? 'border-bottom' : ''}" style="border-color:rgba(255,255,255,0.06)!important">
                        <span>${i + 1}. ${m.name} <small class="text-muted">(${m.count}x)</small></span>
                        <span class="fw-bold text-primary">${formatCurrency(m.amount)}</span>
                    </div>
                `).join('');
            } else {
                tmEl.innerHTML = '<p class="text-muted">No data</p>';
            }

            // Category Table
            const tbody = document.getElementById('reportCatTable');
            if (data.categories.length > 0) {
                tbody.innerHTML = data.categories.sort((a, b) => b.amount - a.amount).map(c => `
                    <tr>
                        <td>${categoryEmojis[c.name] || ''} ${c.name}</td>
                        <td class="fw-bold">${formatCurrency(c.amount)}</td>
                        <td>${c.count}</td>
                        <td><div class="progress" style="width:100px"><div class="progress-bar bg-primary" style="width:${c.percentage}%"></div></div> ${c.percentage}%</td>
                    </tr>`).join('');
            } else {
                tbody.innerHTML = '<tr><td colspan="4" class="text-center text-muted">No data for this period</td></tr>';
            }

        } else {
            // Yearly report
            const data = await apiCall(`/api/reports/yearly?year=${year}`);
            document.getElementById('reportTotal').textContent = formatCurrency(data.total);
            document.getElementById('reportIncome').textContent = '—';
            document.getElementById('reportSavingsRate').textContent = '—';
            document.getElementById('reportCatCount').textContent = data.months.filter(m => m.amount > 0).length + ' months';
            document.getElementById('chartTitle1').textContent = 'Monthly Distribution';
            document.getElementById('chartTitle2').textContent = 'Monthly Spending Trend';

            // Monthly Bar
            if (reportBarChart) reportBarChart.destroy();
            reportBarChart = new Chart(document.getElementById('reportBarChart'), {
                type: 'bar',
                data: {
                    labels: data.months.map(m => m.month),
                    datasets: [{ label: 'Spending', data: data.months.map(m => m.amount), backgroundColor: chartColors.slice(0, 12).concat(chartColors), borderRadius: 6 }]
                },
                options: { responsive: true, maintainAspectRatio: false, scales: { x: { grid: { display: false }, ticks: { color: '#94a3b8' } }, y: { grid: { color: 'rgba(255,255,255,0.04)' }, ticks: { color: '#94a3b8' } } }, plugins: { legend: { display: false } } }
            });

            // Pie for months with spending
            if (reportCatChart) reportCatChart.destroy();
            const activeMonths = data.months.filter(m => m.amount > 0);
            if (activeMonths.length > 0) {
                reportCatChart = new Chart(document.getElementById('reportCatChart'), {
                    type: 'doughnut',
                    data: {
                        labels: activeMonths.map(m => m.month),
                        datasets: [{ data: activeMonths.map(m => m.amount), backgroundColor: chartColors, borderWidth: 0 }]
                    },
                    options: { responsive: true, maintainAspectRatio: false, cutout: '60%', plugins: { legend: { position: 'bottom', labels: { color: '#94a3b8' } } } }
                });
            }

            // Table
            const tbody = document.getElementById('reportCatTable');
            tbody.innerHTML = data.months.filter(m => m.amount > 0).map(m => `
                <tr>
                    <td>${m.month}</td>
                    <td class="fw-bold">${formatCurrency(m.amount)}</td>
                    <td>${m.count} transactions</td>
                    <td>${data.total > 0 ? (m.amount / data.total * 100).toFixed(1) : 0}%</td>
                </tr>`).join('') || '<tr><td colspan="4" class="text-center text-muted">No data</td></tr>';
        }
    } catch {
        showToast('Failed to load report', 'danger');
    }
}

// ──────────────────────────────────────────
// PROFILE & SETTINGS
// ──────────────────────────────────────────
async function loadProfile() {
    try {
        const data = await apiCall('/api/profile');
        const el = document.getElementById('profileMemberSince');
        if (el) el.textContent = `Member since ${data.member_since}`;
    } catch { }
}

async function updateProfile() {
    const payload = {
        email: document.getElementById('profileEmail').value.trim(),
        income: parseFloat(document.getElementById('profileIncome').value) || 0,
    };
    try {
        await apiCall('/api/profile', { method: 'PUT', body: JSON.stringify(payload) });
        showToast('Profile updated!');
    } catch { }
}

async function changePassword() {
    const current = document.getElementById('currentPassword').value;
    const newPass = document.getElementById('newPassword').value;
    const confirm = document.getElementById('confirmPassword').value;

    if (!current || !newPass) { showToast('Please fill all fields', 'warning'); return; }
    if (newPass !== confirm) { showToast('Passwords do not match', 'warning'); return; }
    if (newPass.length < 6) { showToast('Password must be at least 6 characters', 'warning'); return; }

    try {
        await apiCall('/api/profile/password', {
            method: 'PUT',
            body: JSON.stringify({ current_password: current, new_password: newPass }),
        });
        showToast('Password changed!');
        document.getElementById('currentPassword').value = '';
        document.getElementById('newPassword').value = '';
        document.getElementById('confirmPassword').value = '';
    } catch { }
}
