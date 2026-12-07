from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpResponse
from openpyxl import Workbook

from ..models import RecognizeLog
from ..utils.response import ok


@login_required
def record_list(request):
    page_number = request.GET.get("page", 1)
    result = request.GET.get("result", "").strip()
    keyword = request.GET.get("keyword", "").strip()

    queryset = RecognizeLog.objects.select_related("person", "operator").order_by("-id")
    if result:
        queryset = queryset.filter(result=result)
    if keyword:
        queryset = queryset.filter(
            Q(person__name__icontains=keyword) | Q(person__code__icontains=keyword)
        )

    paginator = Paginator(queryset, 10)
    page_obj = paginator.get_page(page_number)
    rows = [
        {
            "id": log.id,
            "time": log.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            "result": log.result,
            "result_text": log.get_result_display(),
            "name": log.person.name if log.person else "-",
            "code": log.person.code if log.person else "-",
            "distance": round(log.distance, 4) if log.distance is not None else None,
            "image": log.image.url if log.image else "",
            "operator": log.operator.username if log.operator else "-",
        }
        for log in page_obj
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
def record_export(request):
    logs = RecognizeLog.objects.select_related("person").order_by("-id")[:1000]

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "识别记录"
    sheet.append(["序号", "识别时间", "结果", "姓名", "编号", "距离", "操作账号"])
    for index, log in enumerate(logs, start=1):
        sheet.append([
            index,
            log.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            log.get_result_display(),
            log.person.name if log.person else "",
            log.person.code if log.person else "",
            round(log.distance, 4) if log.distance is not None else "",
            log.operator.username if log.operator else "",
        ])

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename="recognize_logs.xlsx"'
    workbook.save(response)
    return response
