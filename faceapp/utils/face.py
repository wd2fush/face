"""人脸检测、特征提取与 1:N 比对。所有识别相关的代码都集中在本文件。"""

import face_recognition
import numpy as np
from PIL import Image, ImageOps
from django.conf import settings

from ..models import FaceFeature, Person

# 六种结果的统一提示语，视图和前端都以这里为准
RESULT_MESSAGES = {
    "success": "识别成功",
    "low": "相似度偏低，请调整姿态后重试",
    "unmatched": "数据库中未查询到该人员",
    "no_face": "未检测到人脸，请正对摄像头",
    "multi_face": "检测到多张人脸，请保证画面中只有一人",
    "too_small": "人脸过小，请靠近摄像头",
}


def validate_upload(uploaded):
    """上传文件的基本校验，返回错误信息或 None。"""
    if uploaded is None:
        return "未接收到图片"
    if uploaded.size > settings.FACE_MAX_UPLOAD_MB * 1024 * 1024:
        return f"图片不能超过 {settings.FACE_MAX_UPLOAD_MB}MB"
    name = (uploaded.name or "").lower()
    if not name.endswith((".jpg", ".jpeg", ".png")):
        return "仅支持 JPG / PNG 格式图片"
    return None


def analyze(file_obj):
    """检测 + 质量校验 + 特征提取。

    返回字典：
        result      ok / no_face / multi_face / too_small
        message     给用户看的提示
        embedding   128 维特征（仅 ok 时存在）
        box         人脸框 [left, top, right, bottom]
        size        人脸短边像素
    """
    image = ImageOps.exif_transpose(Image.open(file_obj)).convert("RGB")
    image.thumbnail((800, 800))          # 限制尺寸，检测更快
    rgb = np.array(image)

    locations = face_recognition.face_locations(rgb, model="hog")
    if not locations:
        return {"result": "no_face", "message": RESULT_MESSAGES["no_face"]}
    if len(locations) > 1:
        return {"result": "multi_face", "message": RESULT_MESSAGES["multi_face"]}

    top, right, bottom, left = locations[0]
    size = min(right - left, bottom - top)
    if size < settings.FACE_MIN_SIZE:
        return {
            "result": "too_small",
            "message": RESULT_MESSAGES["too_small"],
            "size": size,
        }

    encodings = face_recognition.face_encodings(
        rgb, known_face_locations=[locations[0]], num_jitters=1
    )
    if not encodings:
        return {"result": "no_face", "message": RESULT_MESSAGES["no_face"]}

    return {
        "result": "ok",
        "message": "人脸特征提取成功",
        "embedding": encodings[0].tolist(),
        "box": [left, top, right, bottom],
        "size": size,
    }


def match(embedding):
    """与在册人员的人脸特征做 1:N 比对，返回最小距离的候选与判定。"""
    features = list(
        FaceFeature.objects.filter(person__status=Person.STATUS_ACTIVE)
        .select_related("person")
    )
    if not features:
        # 底库为空，任何识别都只能判定为未查询到
        return {"result": "unmatched", "person": None, "distance": None}

    matrix = np.array([item.embedding for item in features], dtype=np.float64)
    distances = face_recognition.face_distance(matrix, np.array(embedding, dtype=np.float64))
    best_index = int(np.argmin(distances))
    distance = float(distances[best_index])
    person = features[best_index].person

    if distance <= settings.FACE_MATCH_THRESHOLD:
        result = "success"
    elif distance <= settings.FACE_LOW_THRESHOLD:
        result = "low"
    else:
        result = "unmatched"
        person = None       # 距离过远时不暴露候选身份

    return {"result": result, "person": person, "distance": distance}


def find_similar(embedding, exclude_person_id=None):
    """检查底库中是否已有同一张脸，用于阻止重复录入。

    返回 {"person": 已录入该脸的人员, "distance": 距离} 或 None。
    """
    features = list(FaceFeature.objects.select_related("person"))
    if exclude_person_id is not None:
        features = [item for item in features if item.person_id != exclude_person_id]
    if not features:
        return None

    matrix = np.array([item.embedding for item in features], dtype=np.float64)
    distances = face_recognition.face_distance(matrix, np.array(embedding, dtype=np.float64))
    best_index = int(np.argmin(distances))
    distance = float(distances[best_index])
    if distance > settings.FACE_MATCH_THRESHOLD:
        return None

    return {"person": features[best_index].person, "distance": distance}


def delete_face_features(features):
    """删除人脸特征记录，同时删掉磁盘上的照片，避免留下孤儿文件。"""
    features = list(features)
    if not features:
        return 0

    for feature in features:
        feature.image.delete(save=False)
    FaceFeature.objects.filter(pk__in=[item.pk for item in features]).delete()
    return len(features)


