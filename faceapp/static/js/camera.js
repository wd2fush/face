let stream = null;
const video = document.getElementById('video');
const canvas = document.getElementById('canvas');

const RESULT_CLASS = {
  success: 'success',
  low: 'warning',
  unmatched: 'danger',
  no_face: 'danger',
  multi_face: 'danger',
  too_small: 'warning'
};

function setButtons(isOpen) {
  document.getElementById('btn-open').disabled = isOpen;
  document.getElementById('btn-close').disabled = !isOpen;
  document.getElementById('btn-recognize').disabled = !isOpen;
}

async function openCamera() {
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    toast('当前浏览器不支持摄像头调用，请使用 Chrome/Edge 并通过 localhost 访问', 'error');
    return;
  }

  try {
    stream = await navigator.mediaDevices.getUserMedia({
      video: {width: {ideal: 640}, height: {ideal: 480}, facingMode: 'user'},
      audio: false
    });
  } catch (error) {
    const tips = {
      NotAllowedError: '摄像头权限被拒绝，请点击地址栏左侧图标允许摄像头',
      NotFoundError: '未检测到摄像头设备',
      NotReadableError: '摄像头被其他程序占用，请关闭后重试'
    };
    toast(tips[error.name] || ('无法打开摄像头：' + error.message), 'error');
    return;
  }

  video.srcObject = stream;
  await video.play();
  setButtons(true);
}

function closeCamera() {
  if (stream) {
    stream.getTracks().forEach(function (track) { track.stop(); });
    stream = null;
  }
  video.srcObject = null;
  setButtons(false);
}

function capture() {
  canvas.width = video.videoWidth || 640;
  canvas.height = video.videoHeight || 480;
  canvas.getContext('2d').drawImage(video, 0, 0, canvas.width, canvas.height);
  return new Promise(function (resolve) {
    canvas.toBlob(resolve, 'image/jpeg', 0.9);
  });
}

async function doRecognize() {
  if (!stream) {
    toast('请先打开摄像头', 'error');
    return;
  }

  const button = document.getElementById('btn-recognize');
  button.disabled = true;
  button.textContent = '识别中…';
  document.getElementById('result-box').innerHTML = '<p class="text-muted">正在比对，请稍候…</p>';

  const blob = await capture();
  const previewUrl = URL.createObjectURL(blob);
  const formData = new FormData();
  formData.append('image', blob, 'capture.jpg');

  try {
    const res = await postForm('/api/recognize/', formData);
    if (!res.status) {
      toast(res.error || '识别失败', 'error');
      document.getElementById('result-box').innerHTML = '<p class="text-danger">' + escapeHtml(res.error) + '</p>';
      return;
    }
    renderResult(res.data, previewUrl);
  } catch (error) {
    toast('网络异常，请检查服务是否启动', 'error');
  } finally {
    button.disabled = false;
    button.textContent = '开始识别';
  }
}

function renderResult(data, imageUrl) {
  const level = RESULT_CLASS[data.result] || 'secondary';
  let html = '<img src="' + imageUrl + '" class="result-image mb-3" alt="抓拍图">';
  html += '<div class="alert alert-' + level + ' py-2">' + escapeHtml(data.message) + '</div>';

  if (data.person) {
    html += '<table class="table table-sm mb-2">' +
      '<tr><th style="width: 80px;">姓名</th><td>' + escapeHtml(data.person.name) + '</td></tr>' +
      '<tr><th>编号</th><td>' + escapeHtml(data.person.code) + '</td></tr>' +
      '<tr><th>部门</th><td>' + escapeHtml(data.person.department) + '</td></tr>' +
      '</table>';
  }

  if (data.distance !== null && data.distance !== undefined) {
    html += '<div class="text-muted small">距离：' + data.distance +
      '　相似度：' + data.similarity + '%　记录编号：' + data.log_id + '</div>';
  } else {
    html += '<div class="text-muted small">本次未进入比对　记录编号：' + data.log_id + '</div>';
  }

  document.getElementById('result-box').innerHTML = html;
}

document.getElementById('btn-open').addEventListener('click', openCamera);
document.getElementById('btn-close').addEventListener('click', closeCamera);
document.getElementById('btn-recognize').addEventListener('click', doRecognize);
