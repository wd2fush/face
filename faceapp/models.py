from django.conf import settings
from django.db import models


class Person(models.Model):
    """人员档案，一个人只保留一份基础信息。"""

    STATUS_ACTIVE = "active"
    STATUS_DISABLED = "disabled"
    STATUS_CHOICES = [
        (STATUS_ACTIVE, "在册"),
        (STATUS_DISABLED, "停用"),
    ]

    code = models.CharField("编号", max_length=20, unique=True)
    name = models.CharField("姓名", max_length=30)
    department = models.CharField("部门", max_length=50)
    status = models.CharField(
        "状态", max_length=10, choices=STATUS_CHOICES, default=STATUS_ACTIVE
    )
    remark = models.CharField("备注", max_length=200, blank=True, default="")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        db_table = "person"
        ordering = ["code"]

    def __str__(self):
        return f"{self.code} {self.name}"


class FaceFeature(models.Model):
    """人脸特征。一个人可以录入多张，用于后续扩展平均特征。"""

    person = models.ForeignKey(
        Person, on_delete=models.CASCADE, related_name="faces", verbose_name="人员"
    )
    image = models.ImageField("人脸照片", upload_to="faces/")
    embedding = models.JSONField("特征向量")     # 128 个浮点数
    created_at = models.DateTimeField("录入时间", auto_now_add=True)

    class Meta:
        db_table = "face_feature"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.person.name} 的人脸特征"


class RecognizeLog(models.Model):
    """识别记录：成功、失败都要留痕。"""

    RESULT_SUCCESS = "success"
    RESULT_LOW = "low"
    RESULT_UNMATCHED = "unmatched"
    RESULT_NO_FACE = "no_face"
    RESULT_MULTI_FACE = "multi_face"
    RESULT_TOO_SMALL = "too_small"
    RESULT_CHOICES = [
        (RESULT_SUCCESS, "识别成功"),
        (RESULT_LOW, "相似度偏低"),
        (RESULT_UNMATCHED, "未查询到"),
        (RESULT_NO_FACE, "未检测到人脸"),
        (RESULT_MULTI_FACE, "检测到多张人脸"),
        (RESULT_TOO_SMALL, "人脸过小"),
    ]

    person = models.ForeignKey(
        Person, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="logs", verbose_name="匹配人员",
    )
    image = models.ImageField("抓拍图", upload_to="captures/%Y%m%d/")
    distance = models.FloatField("人脸距离", null=True, blank=True)
    result = models.CharField("结果", max_length=20, choices=RESULT_CHOICES)
    operator = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, verbose_name="操作账号",
    )
    created_at = models.DateTimeField("识别时间", auto_now_add=True)

    class Meta:
        db_table = "recognize_log"
        ordering = ["-id"]
