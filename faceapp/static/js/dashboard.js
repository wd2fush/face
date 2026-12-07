document.addEventListener('DOMContentLoaded', loadStats);

async function loadStats() {
  const resp = await fetch('/api/stats/');
  const json = await resp.json();
  if (!json.status) {
    toast(json.error || '统计数据加载失败', 'error');
    return;
  }

  const data = json.data;
  document.getElementById('card-total').textContent = data.today.total;
  document.getElementById('card-success').textContent = data.today.success;
  document.getElementById('card-failed').textContent = data.today.failed;
  document.getElementById('card-rate').textContent = data.today.rate + '%';

  const pie = echarts.init(document.getElementById('pie'));
  pie.setOption({
    tooltip: {trigger: 'item'},
    legend: {bottom: 0, textStyle: {fontSize: 12}},
    series: [{
      type: 'pie',
      radius: ['40%', '65%'],
      center: ['50%', '45%'],
      data: data.distribution.map(function (item) {
        return {name: item.label, value: item.count};
      })
    }]
  });

  const bar = echarts.init(document.getElementById('bar'));
  bar.setOption({
    tooltip: {trigger: 'axis'},
    grid: {left: 40, right: 20, top: 30, bottom: 30},
    xAxis: {type: 'category', data: data.week.labels},
    yAxis: {type: 'value', minInterval: 1},
    series: [{
      type: 'bar',
      data: data.week.counts,
      barWidth: 26,
      itemStyle: {color: '#0d6efd'}
    }]
  });

  window.addEventListener('resize', function () {
    pie.resize();
    bar.resize();
  });
}
