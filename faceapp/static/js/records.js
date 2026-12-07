document.addEventListener('DOMContentLoaded', function () {
  loadRecords(1);
  document.getElementById('result-filter').addEventListener('change', function () {
    loadRecords(1);
  });
  document.getElementById('record-keyword').addEventListener('keyup', function (event) {
    if (event.key === 'Enter') loadRecords(1);
  });
});

function resultClass(result) {
  const classes = {success: 'success', low: 'warning', unmatched: 'danger'};
  return classes[result] || 'secondary';
}

async function loadRecords(page) {
  const result = document.getElementById('result-filter').value;
  const keyword = document.getElementById('record-keyword').value.trim();
  const url = '/api/records/?page=' + page +
    '&result=' + encodeURIComponent(result) +
    '&keyword=' + encodeURIComponent(keyword);

  const resp = await fetch(url);
  const json = await resp.json();
  if (!json.status) {
    toast(json.error || '加载失败', 'error');
    return;
  }

  const data = json.data;
  const tbody = document.getElementById('record-body');

  if (!data.list.length) {
    tbody.innerHTML = '<tr><td colspan="7" class="text-center text-muted py-3">暂无记录</td></tr>';
  } else {
    tbody.innerHTML = data.list.map(function (row) {
      const image = row.image
        ? '<a href="' + row.image + '" target="_blank"><img src="' + row.image + '" class="record-thumb"></a>'
        : '-';
      return '<tr>' +
        '<td>' + image + '</td>' +
        '<td>' + escapeHtml(row.time) + '</td>' +
        '<td>' + escapeHtml(row.name) + '</td>' +
        '<td>' + escapeHtml(row.code) + '</td>' +
        '<td>' + (row.distance === null ? '-' : row.distance) + '</td>' +
        '<td><span class="badge bg-' + resultClass(row.result) + '">' + escapeHtml(row.result_text) + '</span></td>' +
        '<td>' + escapeHtml(row.operator) + '</td>' +
      '</tr>';
    }).join('');
  }

  renderPager(data.page, data.pages);
}

function renderPager(page, pages) {
  const pager = document.getElementById('record-pager');
  let html = '';
  for (let i = 1; i <= pages; i += 1) {
    html += '<li class="page-item ' + (i === page ? 'active' : '') + '">' +
      '<a class="page-link" href="#" onclick="loadRecords(' + i + '); return false;">' + i + '</a></li>';
  }
  pager.innerHTML = html;
}
