(() => {
  'use strict';

  const $ = (id) => document.getElementById(id);
  const data = JSON.parse($('research-dataset').textContent);
  const m = data.metrics;
  const papers = data.papers; // ranked: most cited first
  const byId = Object.fromEntries(papers.map((p) => [p.id, p]));
  const PAGE_SIZE = 5;
  const SECTIONS = ['priorities', 'recommendations', 'targets', 'papers', 'metrics', 'strategies'];
  const state = { section: 'priorities', page: 0, query: '', sort: 'citations', filter: 'all' };

  const esc = (x) => String(x ?? '').replace(/[&<>"']/g, (c) => (
    { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const num = (n) => Number(n).toLocaleString('en-US');
  const ext = (href, label) => `<a href="${esc(href)}" target="_blank" rel="noopener noreferrer">${esc(label)}</a>`;
  const paperLink = (p) => (p.doi_url ? ext(p.doi_url, 'DOI') : p.scopus_url ? ext(p.scopus_url, 'Scopus') : 'No DOI');
  const kpi = (label, value) => `<div class="kpi"><span>${esc(label)}</span><strong>${esc(value)}</strong></div>`;
  const option = (value, label, current) => `<option value="${value}"${value === current ? ' selected' : ''}>${label}</option>`;
  const paperRefs = (ids) => (ids && ids.length
    ? `<ul class="refs">${ids.filter((id) => byId[id]).map((id) => {
      const p = byId[id];
      return `<li>${p.doi_url ? ext(p.doi_url, p.title) : esc(p.title)} <span class="muted">(${esc(p.year)}, ${esc(p.citations)} citation${p.citations === 1 ? '' : 's'})</span></li>`;
    }).join('')}</ul>` : '');

  $('kpis').innerHTML = kpi('h-index', m.h_index) + kpi('Citations', num(m.total_citations))
    + kpi('Publications', m.publication_count) + kpi('g-index', m.g_index) + kpi('i10-index', m.i10_index);

  /* ---------- Priorities (rule-based) ---------- */
  function prioritiesView() {
    return '<div class="panel">' + data.signals.map((s) => `<article class="item">`
      + `<div class="item-head"><h2>${esc(s.title)}</h2><span class="pill ${esc(s.level)}">${esc(s.urgency)}</span></div>`
      + `<p>${esc(s.action)}</p>${paperRefs(s.paper_ids)}</article>`).join('') + '</div>';
  }

  /* ---------- Recommendations (LLM, dated) ---------- */
  function freshness(recs) {
    const generated = new Date(recs.generated_at);
    const days = Math.max(0, Math.floor((Date.now() - generated.getTime()) / 86400000));
    const age = days === 0 ? 'today' : days === 1 ? '1 day ago' : `${days} days ago`;
    const when = new Intl.DateTimeFormat('en-GB', {
      day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit', timeZoneName: 'short',
    }).format(generated);
    let status = '<span class="pill ok">Current</span>';
    let note = '';
    if (recs.data_as_of !== data.data_as_of) {
      status = '<span class="pill high">Out of date</span>';
      note = `<p class="warn">Written for data of ${esc(recs.data_as_of)}; the page now shows data of ${esc(data.data_as_of)}. Regenerate the recommendations.</p>`;
    } else if (days > 90) {
      status = '<span class="pill medium">Over 90 days old</span>';
    }
    return `<div class="freshness">${status}<span>Last updated ${esc(when)} (${esc(age)}) · ${esc(recs.generator)} · data of ${esc(recs.data_as_of)}</span></div>${note}`;
  }

  function recommendationsView() {
    const recs = data.recommendations;
    if (!recs || !recs.items.length) return '<div class="panel"><p>No recommendations yet.</p></div>';
    return `<div class="panel">${freshness(recs)}` + recs.items.map((r) => `<article class="item">`
      + `<div class="item-head"><h2>${esc(r.title)}</h2><span class="pill">${esc(r.when)}</span><span class="pill">Effort: ${esc(r.effort)}</span></div>`
      + `<p>${esc(r.why)}</p><ol class="steps">${r.steps.map((x) => `<li>${esc(x)}</li>`).join('')}</ol>`
      + `${paperRefs(r.paper_ids)}</article>`).join('') + '</div>';
  }

  /* ---------- H-index targets (paper x target matrix) ---------- */
  function targetRange() {
    const [lo, hi] = data.table_targets;
    const start = Math.max(lo, m.h_index + 1);
    const end = Math.min(hi, m.publication_count);
    const out = [];
    for (let t = start; t <= end; t += 1) out.push(t);
    return out;
  }

  function targetsView() {
    const targets = targetRange();
    if (!targets.length) return '<div class="panel"><p>Your h-index is above the configured target range.</p></div>';
    const maxT = targets[targets.length - 1];
    const rows = papers.slice(0, maxT);
    const totals = targets.map((t) => papers.slice(0, t).reduce((s, p) => s + Math.max(0, t - p.citations), 0));
    let out = '<div class="panel"><p class="small">Extra citations each paper needs for each h-index. '
      + '<span class="done">✓</span> already enough · blank = not needed. Papers with equal citations can stand in for each other.</p>'
      + '<div class="table-scroll" tabindex="0" role="region" aria-label="Citations needed per paper for each h-index target">'
      + '<table class="matrix"><thead><tr><th scope="col" class="paper-col">Paper</th><th scope="col">Now</th>'
      + targets.map((t, i) => `<th scope="col"${i === 0 ? ' class="next"' : ''}>h=${t}</th>`).join('') + '</tr></thead><tbody>';
    for (const p of rows) {
      out += `<tr><th scope="row" class="paper-col"><span class="clip" title="${esc(p.title)}">${esc(p.title)}</span><span class="muted">${esc(p.year)}</span></th><td>${esc(p.citations)}</td>`;
      targets.forEach((t, i) => {
        const cls = i === 0 ? ' next' : '';
        if (p.rank > t) out += `<td class="none${cls}"></td>`;
        else {
          const need = Math.max(0, t - p.citations);
          out += need ? `<td class="need${cls}">${need}</td>` : `<td class="done${cls}" aria-label="already enough">✓</td>`;
        }
      });
      out += '</tr>';
    }
    out += '</tbody><tfoot><tr><th scope="row" class="paper-col">Total needed</th><td></td>'
      + totals.map((v, i) => `<td${i === 0 ? ' class="next"' : ''}>${num(v)}</td>`).join('') + '</tr></tfoot></table></div></div>';
    return out;
  }

  /* ---------- Publications ---------- */
  function filteredPapers() {
    const q = state.query.trim().toLowerCase();
    let list = papers.filter((p) => `${p.title} ${p.venue} ${p.keywords}`.toLowerCase().includes(q));
    if (state.filter === 'hcore') list = list.filter((p) => p.in_h_core);
    else if (state.filter === 'near') list = list.filter((p) => p.citations >= m.h_index - 2 && p.citations <= m.h_index + 1);
    else if (state.filter === 'uncited') list = list.filter((p) => !p.citations);
    const sorters = {
      citations: (a, b) => b.citations - a.citations || b.year - a.year,
      year: (a, b) => b.year - a.year || b.citations - a.citations,
      low: (a, b) => a.citations - b.citations || b.year - a.year,
    };
    return list.slice().sort(sorters[state.sort] || sorters.citations);
  }

  function papersView() {
    return '<div class="panel"><div class="controls">'
      + '<label class="sr-only" for="paper-search">Search publications</label>'
      + `<input id="paper-search" type="search" placeholder="Search titles or keywords" value="${esc(state.query)}">`
      + '<label class="sr-only" for="paper-filter">Filter publications</label>'
      + `<select id="paper-filter">${option('all', 'All papers', state.filter)}${option('hcore', 'In h-index', state.filter)}${option('near', 'Near threshold', state.filter)}${option('uncited', 'Uncited', state.filter)}</select>`
      + '<label class="sr-only" for="paper-sort">Sort publications</label>'
      + `<select id="paper-sort">${option('citations', 'Most cited', state.sort)}${option('year', 'Newest', state.sort)}${option('low', 'Least cited', state.sort)}</select>`
      + '</div><div id="paper-results"></div></div>';
  }

  function renderPaperResults() {
    const list = filteredPapers();
    const pages = Math.max(1, Math.ceil(list.length / PAGE_SIZE));
    state.page = Math.min(Math.max(0, state.page), pages - 1);
    const start = state.page * PAGE_SIZE;
    const chunk = list.slice(start, start + PAGE_SIZE);
    let out = '<ol class="paper-list">';
    for (const p of chunk) {
      out += `<li class="paper-item"><div class="paper-title">${esc(p.title)}</div>`
        + `<div class="paper-meta">${esc(p.year)} · ${esc(p.venue)} · ${paperLink(p)}</div>`
        + `<div class="paper-stat"><span><strong>${esc(p.citations)}</strong> citation${p.citations === 1 ? '' : 's'}</span>${p.in_h_core ? '<span class="pill">In h-index</span>' : ''}</div></li>`;
    }
    if (!chunk.length) out += '<li class="paper-item muted">No publications match.</li>';
    out += '</ol>';
    const range = list.length ? `${start + 1}–${Math.min(list.length, start + PAGE_SIZE)} of ${list.length}` : '0 of 0';
    out += `<div class="pagination"><button type="button" id="prev"${state.page === 0 ? ' disabled' : ''}>Previous</button>`
      + `<span class="small" role="status">${range}</span>`
      + `<button type="button" id="next"${state.page + 1 >= pages ? ' disabled' : ''}>Next</button></div>`;
    $('paper-results').innerHTML = out;
    $('prev').addEventListener('click', () => { state.page -= 1; renderPaperResults(); });
    $('next').addEventListener('click', () => { state.page += 1; renderPaperResults(); });
  }

  function bindPapers() {
    $('paper-search').addEventListener('input', (e) => { state.query = e.target.value; state.page = 0; renderPaperResults(); });
    $('paper-filter').addEventListener('change', (e) => { state.filter = e.target.value; state.page = 0; renderPaperResults(); });
    $('paper-sort').addEventListener('change', (e) => { state.sort = e.target.value; state.page = 0; renderPaperResults(); });
    renderPaperResults();
  }

  /* ---------- Metrics (table + h-index chart) ---------- */
  function metricsView() {
    const next = (m.target_gaps.find((g) => g.target === m.h_index + 1) || {}).minimum_additional_citations;
    const rows = [['h-index', m.h_index], ['g-index', m.g_index], ['i10-index', m.i10_index],
      ['Total citations', num(m.total_citations)], ['Citations per paper', m.mean_citations],
      ['Uncited papers', m.uncited_count]];
    if (next != null) rows.push([`Citations needed for h=${m.h_index + 1}`, next]);
    return '<div class="panel"><h2>Citations per paper</h2>'
      + '<div class="legend"><span><i class="sw core"></i>Counted in h-index</span><span><i class="sw rest"></i>Not yet</span><span><i class="sw line"></i>Citations = rank</span></div>'
      + '<div class="chart-wrap"><div class="chart" id="hchart"></div><div class="tip" id="htip" role="status" hidden></div></div></div>'
      + '<div class="panel"><table class="data-table"><tbody>'
      + rows.map(([k, v]) => `<tr><td>${esc(k)}</td><td>${esc(v)}</td></tr>`).join('') + '</tbody></table></div>';
  }

  function drawChart() {
    const box = $('hchart');
    if (!box) return;
    const W = Math.max(280, box.clientWidth);
    const H = 240;
    const pad = { l: 30, r: 10, t: 14, b: 38 };
    const n = papers.length;
    const pw = W - pad.l - pad.r;
    const ph = H - pad.t - pad.b;
    const maxRaw = Math.max(n, ...papers.map((p) => p.citations), 1);
    const step = maxRaw <= 20 ? 5 : maxRaw <= 50 ? 10 : 25;
    const yMax = Math.ceil(maxRaw / step) * step;
    const band = pw / n;
    const bw = Math.max(4, Math.min(24, band - 4));
    const x = (i) => pad.l + band * i + band / 2; // centre of rank i+1
    const y = (v) => pad.t + ph - (v / yMax) * ph;
    let svg = `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Citations per paper ranked from most to least cited. ${m.h_index} papers reach the citations equals rank line, giving h-index ${m.h_index}.">`;
    for (let v = 0; v <= yMax; v += step) {
      svg += `<line class="grid" x1="${pad.l}" x2="${W - pad.r}" y1="${y(v)}" y2="${y(v)}"/><text class="tick" x="${pad.l - 6}" y="${y(v) + 4}" text-anchor="end">${v}</text>`;
    }
    papers.forEach((p, i) => {
      const h = y(0) - y(p.citations);
      const r = Math.min(4, h, bw / 2);
      const x0 = x(i) - bw / 2;
      const top = y(p.citations);
      const shape = h > 0 ? `<path class="bar ${p.in_h_core ? 'core' : 'rest'}" d="M${x0},${y(0)} V${top + r} Q${x0},${top} ${x0 + r},${top} H${x0 + bw - r} Q${x0 + bw},${top} ${x0 + bw},${top + r} V${y(0)} Z"/>` : '';
      svg += `<g class="hit" tabindex="0" data-i="${i}" aria-label="Rank ${p.rank}: ${esc(p.title)}, ${p.citations} citations">`
        + `<rect x="${pad.l + band * i}" y="${pad.t}" width="${band}" height="${ph}" fill="transparent"/>${shape}</g>`;
      if (band >= 16 || (i + 1) % 2 === 1) svg += `<text class="tick" x="${x(i)}" y="${y(0) + 15}" text-anchor="middle">${i + 1}</text>`;
    });
    // Reference: citations = rank. Bars reaching it count toward the h-index.
    const lastRank = Math.min(n, yMax);
    svg += `<line class="ref" x1="${x(0)}" y1="${y(1)}" x2="${x(lastRank - 1)}" y2="${y(lastRank)}"/>`;
    if (m.h_index > 0 && m.h_index < n) {
      const bx = pad.l + band * m.h_index;
      svg += `<line class="boundary" x1="${bx}" x2="${bx}" y1="${pad.t}" y2="${y(0)}"/><text class="note" x="${bx - 4}" y="${pad.t + 10}" text-anchor="end">h = ${m.h_index}</text>`;
    }
    svg += `<text class="axis-title" x="${pad.l + pw / 2}" y="${H - 4}" text-anchor="middle">Papers ranked by citations</text></svg>`;
    box.innerHTML = svg;

    const tip = $('htip');
    const show = (g) => {
      const p = papers[Number(g.dataset.i)];
      tip.innerHTML = `<strong>${esc(p.citations)} citations</strong> · rank ${p.rank}<br>${esc(p.title)} (${esc(p.year)})`;
      tip.hidden = false;
      const left = Math.min(Math.max(0, x(Number(g.dataset.i)) - 120), W - 250);
      tip.style.left = `${left}px`;
      tip.style.top = `${Math.max(0, y(p.citations) - 64)}px`;
    };
    box.querySelectorAll('.hit').forEach((g) => {
      g.addEventListener('mouseenter', () => show(g));
      g.addEventListener('focus', () => show(g));
      g.addEventListener('mouseleave', () => { tip.hidden = true; });
      g.addEventListener('blur', () => { tip.hidden = true; });
    });
  }

  /* ---------- Strategies ---------- */
  function strategiesView() {
    return `<div class="panel prose-lite">${$('strategies-content').innerHTML}</div>`;
  }

  /* ---------- Section switching ---------- */
  const views = { priorities: prioritiesView, recommendations: recommendationsView, targets: targetsView,
    papers: papersView, metrics: metricsView, strategies: strategiesView };
  const binders = { papers: bindPapers, metrics: drawChart };

  function render(moveFocus) {
    document.querySelectorAll('[data-section]').forEach((b) => {
      const active = b.dataset.section === state.section;
      b.classList.toggle('active', active);
      if (active) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current');
      // On phones the tab row scrolls sideways: keep the active tab visible without moving the page.
      if (active && b.parentElement.scrollWidth > b.parentElement.clientWidth) b.parentElement.scrollLeft = b.offsetLeft - b.parentElement.offsetLeft - 16;
    });
    $('screen').innerHTML = views[state.section]();
    (binders[state.section] || (() => {}))();
    if (moveFocus) $('screen').focus({ preventScroll: true });
  }

  const fromHash = () => {
    const wanted = location.hash.replace('#', '');
    return SECTIONS.includes(wanted) ? wanted : 'priorities';
  };

  document.querySelectorAll('[data-section]').forEach((b) => b.addEventListener('click', () => {
    state.section = b.dataset.section;
    history.replaceState(null, '', `#${state.section}`);
    render(false);
  }));
  window.addEventListener('hashchange', () => { state.section = fromHash(); render(true); });
  let resizeTimer;
  window.addEventListener('resize', () => {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(() => { if (state.section === 'metrics') drawChart(); }, 150);
  });

  state.section = fromHash();
  render(false);
})();
