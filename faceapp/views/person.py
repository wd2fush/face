import json

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.views.decorators.http import require_http_methods

from ..models import Person
from ..utils.face import delete_face_features
from ..utils.response import fail, ok


@login_required
def person_list(request):
    keyword = request.GET.get("keyword", "").strip()
    page_number = request.GET.get("page", 1)

    queryset = Person.objects.annotate(face_count=Count("faces")).order_by("code")
    if keyword:
        queryset = queryset.filter(
            Q(name__icontains=keyword) | Q(code__icontains=keyword)
        )

    paginator = Paginator(queryset, 8)
    page_obj = paginator.get_page(page_number)
    rows = [
        {
            "id": person.id,
            "code": person.code,
            "name": person.name,
            "department": person.department,
            "status": person.status,
            "status_text": person.get_status_display(),
            "remark": person.remark,
            "face_count": person.face_count,
        }
        for person in page_obj
    ]
    return ok(
        {
            "list": rows,
            "page": page_obj.number,
            "pages": paginator.num_pages,
            "total": paginator.count,
        }
    )


@login_required
@require_http_methods(["POST"])
def person_save(request):
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        return fail("请求格式错误")

    person_id = payload.get("id")
    code = (payload.get("code") or "").strip()
    name = (payload.get("name") or "").strip()
    department = (payload.get("department") or "").strip()

    if not code or not name or not department:
        return fail("编号、姓名、部门不能为空")

    duplicated = Person.objects.filter(code=code)
    if person_id:
        duplicated = duplicated.exclude(pk=person_id)
    if duplicated.exists():
        return fail("编号已存在")

    if person_id:
        person = Person.objects.filter(pk=person_id).first()
        if person is None:
            return fail("人员不存在")
    else:
        person = Person()

    person.code = code
    person.name = name
    person.department = department
    person.status = payload.get("status") or Person.STATUS_ACTIVE
    person.remark = (payload.get("remark") or "").strip()
    person.save()
    return ok({"id": person.id})


@login_required
@require_http_methods(["POST"])
def person_delete(request, person_id):
    person = Person.objects.filter(pk=person_id).first()
    if person is None:
        return fail("人员不存在")

    # 人删除后特征已无意义，把照片文件一起清理，避免残留
    delete_face_features(person.faces.all())
    person.delete()
    return ok()
