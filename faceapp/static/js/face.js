let facePersonId = null;
let faceModal = null;
let faceStream = null;
let faceUploading = false;

document.addEventListener('DOMContentLoaded', function () {
  faceModal = new bootstrap.Modal(document.getElementById('face-modal'));

  document.getElementById('face-open').addEventListener('click', openFaceCamera);
  document.getElementById('face-capture').addEventListener('click', captureAndRegister);
  document.getElementById('face-file-btn').addEventListener('click', function () {
    document.getElementById('face-file').click();
  });
  document.getElementById('face-file').addEventListener('change', uploadFace);

  const modalElement = document.getElementById('face-modal');
  modalElement.addEventListener('shown.bs.modal', openFaceCamera);
  modalElement.addEventListener('hidden.bs.modal', stopFaceCamera);
});

function pickFace(personId) {
  facePersonId = personId;
  const person = personCache[personId];
  document.getElementById('face-modal-title').textContent =
    person ? '录入人脸：' + person.code + ' ' + person.name : '录入人脸';
  document.getElementById('face-camera-tip').textContent = '';
  document.getElementById('face-capture').disabled = true;
  document.getElementById('face-file').value = '';
  faceModal.show();
}

async function openFaceCamera() {
  const tip = document.getElementById('face-camera-tip');
  tip.textContent = '';

  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    tip.textContent = '当前浏览器不支持摄像头调用，请改用本地照片';
    return;
  }
  if (faceStream) return;

  tip.textContent = '正在请求摄像头权限，请在浏览器提示中选择"允许"…';
  try {
    faceStream = await navigator.mediaDevices.getUserMedia({
      video: {width: {ideal: 640}, height: {ideal: 480}, facingMode: 'user'},
      audio: false
    });
  } catch (error) {
    const tips = {
      NotAllowedError: '摄像头权限被拒绝，请允许后重试，或改用本地照片',
      NotFoundError: '未检测到摄像头设备，请改用本地照片',
      NotReadableError: '摄像头被其他程序占用，请关闭后重试'
    };
    tip.textContent = tips[error.name] || ('无法打开摄像头：' + error.message);
    return;
  }

  const video = document.getElementById('face-video');

  // 授权弹窗期间用户可能已关闭页面弹窗，此时直接释放摄像头
  if (!document.getElementById('face-modal').classList.contains('show')) {
    faceStream.getTracks().forEach(function (track) { track.stop(); });
    faceStream = null;
    return;
  }

  video.srcObject = faceStream;
  await video.play();
  tip.textContent = '';
  document.getElementById('face-capture').disabled = false;
  document.getElementById('face-open').disabled = true;
}

function stopFaceCamera() {
  if (faceStream) {
    faceStream.getTracks().forEach(function (track) { track.stop(); });
    faceStream = null;
  }
  document.getElementById('face-video').srcObject = null;
  document.getElementById('face-capture').disabled = true;
  document.getElementById('face-open').disabled = false;
}

function captureFrame() {
  const video = document.getElementById('face-video');
  const canvas = document.getElementById('face-canvas');
  canvas.width = video.videoWidth || 640;
  canvas.height = video.videoHeight || 480;
  canvas.getContext('2d').drawImage(video, 0, 0, canvas.width, canvas.height);
  return new Promise(function (resolve) {
    canvas.toBlob(resolve, 'image/jpeg', 0.9);
  });
}

async function captureAndRegister() {
  if (!faceStream) {
    toast('请先打开摄像头', 'error');
    return;
  }
  const blob = await captureFrame();
  if (!blob) {
    toast('抓拍失败，请重试', 'error');
    return;
  }

  const formData = new FormData();
  formData.append('person_id', facePersonId);
  formData.append('image', blob, 'face.jpg');
  await submitFace(formData);
}

async function uploadFace(event) {
  const file = event.target.files[0];
  if (!file) return;

  const formData = new FormData();
  formData.append('person_id', facePersonId);
  formData.append('image', file);
  await submitFace(formData);
  event.target.value = '';
}

async function submitFace(formData) {
  if (faceUploading) return;
  faceUploading = true;

  const captureButton = document.getElementById('face-capture');
  captureButton.disabled = true;
  toast('正在检测人脸，请稍候…');
  try {
    const res = await postForm('/api/face/register/', formData);
    if (!res.status) {
      toast(res.error || '录入失败', 'error');
      return;
    }
    if (res.data.result !== 'ok') {
      toast(res.data.message, 'error');
      return;
    }
    toast(res.data.message, 'success');
    faceModal.hide();
    loadList(currentPage);
  } catch (error) {
    toast('网络异常，请检查服务是否启动', 'error');
  } finally {
    faceUploading = false;
    if (faceStream) captureButton.disabled = false;
  }
}

async function deleteFace(personId) {
  if (!confirm('删除后该人员无法被识别，确定继续？')) return;
  const res = await postForm('/api/face/' + personId + '/delete/', new FormData());
  if (!res.status) {
    toast(res.error || '删除失败', 'error');
    return;
  }
  toast('已删除人脸特征', 'success');
  loadList(currentPage);
}
