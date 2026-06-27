/* ═══════════════════════════════════════════
   素数研究工具 — 前端逻辑
   ═══════════════════════════════════════════ */

// ── Input clamping ─────────────────────

function clampInput(el) {
  const min = el.hasAttribute('min') ? +el.min : null;
  const max = el.hasAttribute('max') ? +el.max : null;
  let v = el.value.trim() === '' ? NaN : +el.value;
  if (isNaN(v)) return;
  if (min !== null && v < min) { el.value = min; }
  if (max !== null && v > max) { el.value = max; }
}

document.querySelectorAll('input[type="number"]').forEach(el => {
  el.addEventListener('change', () => clampInput(el));
  el.addEventListener('blur', () => clampInput(el));
});

// ── Tab switching ──────────────────────

document.querySelectorAll('.tab-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById('tab-' + btn.dataset.tab).classList.add('active');
  });
});

// ── Toast ──────────────────────────────

function toast(msg) {
  let t = document.querySelector('.toast');
  if (!t) {
    t = document.createElement('div');
    t.className = 'toast';
    document.body.appendChild(t);
  }
  t.textContent = msg;
  t.classList.add('show');
  clearTimeout(t._tid);
  t._tid = setTimeout(() => t.classList.remove('show'), 2000);
}

// ── Loading helpers ────────────────────

function setLoading(btn, text) {
  btn.disabled = true;
  btn.dataset.prevText = btn.textContent;
  btn.innerHTML = '<span class="spinner"></span>' + text;
}
function clearLoading(btn) {
  btn.disabled = false;
  btn.textContent = btn.dataset.prevText || btn.textContent;
}

// ── API helpers ────────────────────────

async function post(url, body) {
  const res = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || '请求失败');
  }
  return res.json();
}

// ═══════════════════════════════════════
//  Tab 1: 素数生成
// ═══════════════════════════════════════

let genData = [];

async function generatePrimes() {
  const btn = document.getElementById('genBtn');
  setLoading(btn, '生成中…');
  document.getElementById('genStatus').textContent = '';

  try {
    const bits = +document.getElementById('genBits').value;
    const rounds = +document.getElementById('genRounds').value;
    const count = +document.getElementById('genCount').value;

    const data = await post('/api/prime/generate', { bits, rounds, count });
    genData = data.primes;

    const tbody = document.querySelector('#genTable tbody');
    tbody.innerHTML = '';
    data.primes.forEach((p, i) => {
      const tr = document.createElement('tr');
      tr.innerHTML = `
        <td>${i + 1}</td>
        <td class="prime-cell">${groupDigits(p.decimal, 10)}</td>
        <td>${p.decimal_digits}</td>
        <td>${p.bit_length}</td>
        <td><button class="btn secondary sm" onclick="copyPrime(${i})">复制</button></td>
      `;
      tbody.appendChild(tr);
    });

    document.getElementById('genStatus').textContent =
      `生成 ${data.primes.length} 个素数，耗时 ${data.elapsed_ms.toFixed(0)} ms  |  平均 ${(data.elapsed_ms / data.primes.length).toFixed(1)} ms/个`;
  } catch (e) {
    document.getElementById('genStatus').textContent = '错误: ' + e.message;
  } finally {
    clearLoading(btn);
  }
}

function groupDigits(str, n) {
  const out = [];
  for (let i = 0; i < str.length; i += n) out.push(str.slice(i, i + n));
  return out.join(' ');
}

function copyPrime(idx) {
  if (genData[idx]) {
    navigator.clipboard.writeText(genData[idx].decimal).then(() => toast('已复制到剪贴板'));
  }
}

function exportCSV() {
  if (!genData.length) return toast('没有可导出的数据');
  let csv = '序号,十进制素数,十进制位数,二进制位数\n';
  genData.forEach((p, i) => {
    csv += `${i + 1},"${p.decimal}",${p.decimal_digits},${p.bit_length}\n`;
  });
  const blob = new Blob(['﻿' + csv], { type: 'text/csv' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'primes.csv';
  a.click();
  toast('CSV 已下载');
}

function clearGen() {
  genData = [];
  document.querySelector('#genTable tbody').innerHTML = '';
  document.getElementById('genStatus').textContent = '';
}

// ═══════════════════════════════════════
//  Tab 2: 素性检验
// ═══════════════════════════════════════

async function testPrimality() {
  const btn = document.getElementById('testBtn');
  setLoading(btn, '检验中…');

  const n = document.getElementById('testInput').value.trim();
  const rounds = +document.getElementById('testRounds').value;

  try {
    const data = await post('/api/prime/test', { n, rounds });

    const tbody = document.querySelector('#testTable tbody');
    tbody.innerHTML = '';

    const algos = [
      { key: 'miller_rabin', name: 'Miller-Rabin', desc: '概率检验，误判率 ≤ 4⁻ᵏ' },
      { key: 'fermat', name: 'Fermat', desc: '存在 Carmichael 数缺陷' },
      { key: 'solovay_strassen', name: 'Solovay-Strassen', desc: '基于 Jacobi 符号' },
    ];

    algos.forEach(a => {
      const r = data[a.key];
      const tr = document.createElement('tr');
      tr.innerHTML = `
        <td>${a.name}</td>
        <td class="${r.is_prime ? 'prime-tag' : 'comp-tag'}">${r.is_prime ? '素数' : '合数'}</td>
        <td>${r.elapsed_ms.toFixed(2)}</td>
        <td style="font-family:var(--font);font-size:13px;color:var(--muted)">${a.desc}</td>
      `;
      tbody.appendChild(tr);
    });

    const verdictEl = document.getElementById('testVerdict');
    if (data.verdict === '素数') {
      verdictEl.textContent = '✅ 综合判定：素数';
      verdictEl.className = 'verdict prime';
    } else if (data.verdict === '合数') {
      verdictEl.textContent = '❌ 综合判定：合数';
      verdictEl.className = 'verdict composite';
    } else {
      verdictEl.textContent = '⚠ 综合判定：' + data.verdict;
      verdictEl.className = 'verdict uncertain';
    }

    document.getElementById('testResultCard').style.display = '';
  } catch (e) {
    document.getElementById('testVerdict').textContent = '错误: ' + e.message;
    document.getElementById('testVerdict').className = 'verdict';
    document.getElementById('testResultCard').style.display = '';
  } finally {
    clearLoading(btn);
  }
}

function importFromGen() {
  if (genData.length > 0) {
    document.getElementById('testInput').value = genData[0].decimal;
    toast('已导入 ' + genData[0].bit_length + ' 位素数');
  } else {
    toast('生成页没有可导入的素数');
  }
}

function clearTest() {
  document.getElementById('testInput').value = '';
  document.querySelector('#testTable tbody').innerHTML = '';
  document.getElementById('testVerdict').textContent = '';
  document.getElementById('testVerdict').className = 'verdict';
  document.getElementById('testResultCard').style.display = 'none';
}

// ═══════════════════════════════════════
//  Tab 3: 大数分解
// ═══════════════════════════════════════

async function startFactor() {
  const btn = document.getElementById('factorBtn');
  setLoading(btn, '分解中…');

  const n = document.getElementById('factorInput').value.trim();
  const timeout_s = +document.getElementById('factorTimeout').value;
  const method = document.getElementById('factorMethod').value;

  try {
    const data = await post('/api/factor', { n, timeout_s, method });

    let html = '';
    if (data.factors.length) {
      html += '<ul class="factor-list">';
      data.factors.forEach(f => {
        html += `<li>${f.value} <span style="color:var(--muted)">(${f.bit_length} bits)</span></li>`;
      });
      html += '</ul>';
    } else {
      html += '<p>未找到因子。</p>';
    }

    html += `<p style="margin-top:8px"><strong>${data.complete ? '✅ 完全分解' : '⚠ 部分分解'}</strong> &nbsp; 耗时 ${data.elapsed_ms.toFixed(0)} ms</p>`;

    document.getElementById('factorResult').innerHTML = html;
    document.getElementById('factorLog').textContent = data.log.join('\n');
    document.getElementById('factorStatus').textContent =
      `${data.complete ? '✅' : '⚠'} 找到 ${data.factors.length} 个因子 | 耗时 ${data.elapsed_ms.toFixed(0)} ms`;
    document.getElementById('factorResultCard').style.display = '';
  } catch (e) {
    document.getElementById('factorStatus').textContent = '错误: ' + e.message;
    document.getElementById('factorResultCard').style.display = '';
  } finally {
    clearLoading(btn);
  }
}

function clearFactor() {
  document.getElementById('factorInput').value = '';
  document.getElementById('factorResult').innerHTML = '';
  document.getElementById('factorLog').textContent = '';
  document.getElementById('factorStatus').textContent = '';
  document.getElementById('factorResultCard').style.display = 'none';
}

// ═══════════════════════════════════════
//  Tab 4: 统计可视化
// ═══════════════════════════════════════

let chartInstances = [];

async function runStats() {
  const btn = document.getElementById('statsBtn');
  setLoading(btn, '计算中…');

  const bits = +document.getElementById('statsBits').value;
  const count = +document.getElementById('statsCount').value;

  try {
    const data = await post('/api/stats', { bits, count });

    // Summary
    const range = data.max_val - data.min_val;
    document.getElementById('statsSummary').innerHTML = `
      <div class="stat-item"><div class="label">生成数量</div><div class="value">${count}</div></div>
      <div class="stat-item"><div class="label">平均间距</div><div class="value">${data.avg_gap.toLocaleString(undefined, {maximumFractionDigits:1})}</div></div>
      <div class="stat-item"><div class="label">最大间距</div><div class="value">${data.max_gap.toLocaleString()}</div></div>
      <div class="stat-item"><div class="label">数值范围</div><div class="value">${range.toLocaleString()}</div></div>
      <div class="stat-item"><div class="label">耗时</div><div class="value">${data.elapsed_ms.toFixed(0)} ms</div></div>
    `;
    document.getElementById('statsResultCard').style.display = '';

    // Destroy old charts
    chartInstances.forEach(c => c.destroy());
    chartInstances = [];
    document.getElementById('chartGrid').style.display = '';

    const sorted = [...data.primes].sort((a, b) => a - b);

    // Chart 1: Histogram
    const histData = makeHistogram(sorted);
    chartInstances.push(new Chart(document.getElementById('chartHist'), {
      type: 'bar',
      data: {
        labels: histData.labels,
        datasets: [{
          label: '素数个数',
          data: histData.counts,
          backgroundColor: '#6366f1',
          borderRadius: 4,
        }]
      },
      options: {
        responsive: true,
        plugins: { title: { display: true, text: '素数分布直方图', font: { weight: 'bold' } } },
        scales: { x: { ticks: { maxTicksLimit: 10, autoSkip: true } } }
      }
    }));

    // Chart 2: Gap scatter
    const indices = data.gaps.map((_, i) => i + 1);
    chartInstances.push(new Chart(document.getElementById('chartGap'), {
      type: 'scatter',
      data: {
        datasets: [{
          label: '间距',
          data: indices.map((i, idx) => ({ x: i, y: data.gaps[idx] })),
          backgroundColor: '#7c3aed',
          pointRadius: 3,
        }]
      },
      options: {
        responsive: true,
        plugins: { title: { display: true, text: '素数间距分布', font: { weight: 'bold' } } },
        scales: { x: { title: { display: true, text: '序号' } }, y: { title: { display: true, text: '间距' } } }
      }
    }));

    // Chart 3: π(x) vs x/ln(x)
    const step = Math.max(1, Math.floor(sorted.length / 100));
    const sampleX = [], samplePi = [], theory = [];
    for (let i = 0; i < sorted.length; i += step) {
      const x = sorted[i];
      sampleX.push(x.toExponential(2));
      samplePi.push(i + 1);
      theory.push(x > 1 ? x / Math.log(x) : 0);
    }
    chartInstances.push(new Chart(document.getElementById('chartPi'), {
      type: 'line',
      data: {
        labels: sampleX,
        datasets: [
          { label: 'π(x) 实际', data: samplePi, borderColor: '#6366f1', tension: .3, pointRadius: 0, yAxisID: 'y' },
          { label: 'x/ln(x) 预测', data: theory, borderColor: '#f59e0b', borderDash: [5, 3], tension: .3, pointRadius: 0, yAxisID: 'y1' },
        ]
      },
      options: {
        responsive: true,
        plugins: { title: { display: true, text: '素数定理对比', font: { weight: 'bold' } } },
        scales: {
          x: { ticks: { maxTicksLimit: 8, autoSkip: true } },
          y: { type: 'linear', position: 'left', title: { display: true, text: 'π(x) 实际' }, beginAtZero: true },
          y1: { type: 'linear', position: 'right', title: { display: true, text: 'x/ln(x) 预测' }, grid: { drawOnChartArea: false } }
        }
      }
    }));

  } catch (e) {
    document.getElementById('statsSummary').innerHTML = '<p style="color:var(--danger)">错误: ' + e.message + '</p>';
    document.getElementById('statsResultCard').style.display = '';
  } finally {
    clearLoading(btn);
  }
}

function makeHistogram(sorted, bins = 20) {
  const min = sorted[0], max = sorted[sorted.length - 1];
  const width = (max - min) / bins || 1;
  const labels = [], counts = [];
  for (let i = 0; i < bins; i++) {
    const lo = min + i * width;
    const hi = lo + width;
    labels.push(lo.toExponential(2));
    counts.push(sorted.filter(v => v >= lo && (i < bins - 1 ? v < hi : v <= hi)).length);
  }
  return { labels, counts };
}
