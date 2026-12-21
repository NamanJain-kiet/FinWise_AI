const API = '';

async function fetchJSON(path, opts={}){
  const res = await fetch(API + path, Object.assign({headers:{'Content-Type':'application/json'}}, opts));
  if(!res.ok){
    const msg = await res.text();
    throw new Error(msg || res.statusText);
  }
  return res.status === 204 ? null : res.json();
}

const state = { categories: [], transactions: [], summary: null, chart: null };

function formatCurrency(v){
  return new Intl.NumberFormat(undefined, {style:'currency', currency:'USD'}).format(v || 0);
}

async function loadCategories(){
  state.categories = await fetchJSON('/api/categories');
  const select = document.querySelector('#category');
  select.innerHTML = '';
  for(const c of state.categories.filter(c=>c.type==='expense').concat(state.categories.filter(c=>c.type==='income'))){
    const opt = document.createElement('option');
    opt.value = c.id; opt.textContent = `${c.name} (${c.type})`;
    select.appendChild(opt);
  }
}

async function loadTransactions(){
  const params = new URLSearchParams();
  const s = document.querySelector('#start-date').value;
  const e = document.querySelector('#end-date').value;
  if(s) params.set('start_date', s);
  if(e) params.set('end_date', e);
  state.transactions = await fetchJSON('/api/transactions' + (params.toString()?`?${params.toString()}`:''));
  const tbody = document.querySelector('#tx-table tbody');
  tbody.innerHTML = '';
  for(const t of state.transactions){
    const tr = document.createElement('tr');
    tr.innerHTML = `
      <td>${t.date}</td>
      <td>${t.description || ''}</td>
      <td>${t.category.name}</td>
      <td><span class="badge ${t.category.type}">${t.category.type}</span></td>
      <td class="num">${formatCurrency(t.amount)}</td>
      <td class="num"><button data-del="${t.id}" class="danger">Delete</button></td>`;
    tbody.appendChild(tr);
  }
}

async function loadSummary(){
  const params = new URLSearchParams();
  const s = document.querySelector('#start-date').value;
  const e = document.querySelector('#end-date').value;
  if(s) params.set('start_date', s);
  if(e) params.set('end_date', e);
  state.summary = await fetchJSON('/api/summary' + (params.toString()?`?${params.toString()}`:''));
  document.querySelector('#income').textContent = formatCurrency(state.summary.income);
  document.querySelector('#expense').textContent = formatCurrency(state.summary.expense);
  document.querySelector('#net').textContent = formatCurrency(state.summary.net);
  renderChart();
}

function renderChart(){
  const ctx = document.getElementById('overview-chart');
  const labels = state.summary.byCategory.filter(x=>x.type==='expense').map(x=>x.category);
  const data = state.summary.byCategory.filter(x=>x.type==='expense').map(x=>x.amount);
  if(state.chart){ state.chart.destroy(); }
  state.chart = new Chart(ctx, {
    type: 'doughnut',
    data: { labels, datasets: [{ data, backgroundColor: palette(data.length) }] },
    options: { plugins: { legend: { position: 'bottom' } } }
  });
}

function palette(n){
  const base = [
    '#22c55e','#16a34a','#84cc16','#06b6d4','#3b82f6','#a855f7',
    '#f97316','#ef4444','#eab308','#10b981','#8b5cf6','#f43f5e'
  ];
  const arr = [];
  for(let i=0;i<n;i++) arr.push(base[i%base.length]);
  return arr;
}

async function onAddTransaction(e){
  e.preventDefault();
  const payload = {
    date: document.querySelector('#date').value,
    amount: parseFloat(document.querySelector('#amount').value),
    category_id: parseInt(document.querySelector('#category').value, 10),
    description: document.querySelector('#description').value.trim()
  };
  await fetchJSON('/api/transactions', { method:'POST', body: JSON.stringify(payload) });
  document.querySelector('#amount').value='';
  document.querySelector('#description').value='';
  await Promise.all([loadTransactions(), loadSummary()]);
}

async function onCreateCategory(e){
  e.preventDefault();
  const payload = {
    name: document.querySelector('#cat-name').value.trim(),
    type: document.querySelector('#cat-type').value
  };
  await fetchJSON('/api/categories', { method:'POST', body: JSON.stringify(payload) });
  document.querySelector('#cat-name').value='';
  await loadCategories();
}

document.addEventListener('click', async (e)=>{
  const delId = e.target && e.target.getAttribute('data-del');
  if(delId){
    await fetchJSON(`/api/transactions/${delId}`, { method: 'DELETE' });
    await Promise.all([loadTransactions(), loadSummary()]);
  }
});

document.getElementById('tx-form').addEventListener('submit', onAddTransaction);
document.getElementById('cat-form').addEventListener('submit', onCreateCategory);
document.getElementById('filter-btn').addEventListener('click', async ()=>{
  await Promise.all([loadTransactions(), loadSummary()]);
});

(async function init(){
  await loadCategories();
  await Promise.all([loadTransactions(), loadSummary()]);
})();


