from datetime import date, timedelta

from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.db.models.functions import TruncDate

from ..models import RecognizeLog
from ..utils.response import ok


@login_required
def stats(request):
    today = date.today()
    today_queryset = RecognizeLog.objects.filter(created_at__date=today)

    total = today_queryset.count()
    success = today_queryset.filter(result=RecognizeLog.RESULT_SUCCESS).count()
    failed = total - success
    rate = round(success / total * 100, 1) if total else 0.0

    # 今日各结果类型数量（六种类型都要出现，没有的补 0）
    result_map = dict(
        today_queryset.values_list("result").annotate(count=Count("id"))
    )
    distribution = [
        {"result": value, "label": label, "count": result_map.get(value, 0)}
        for value, label in RecognizeLog.RESULT_CHOICES
    ]

    # 近 7 天识别次数
    start = today - timedelta(days=6)
    week_rows = (
        RecognizeLog.objects.filter(created_at__date__gte=start)
        .annotate(day=TruncDate("created_at"))
        .values("day")
        .annotate(count=Count("id"))
    )
    week_map = {row["day"]: row["count"] for row in week_rows}

    labels, counts = [], []
    for offset in range(6, -1, -1):
        day = today - timedelta(days=offset)
        labels.append(day.strftime("%m-%d"))
        counts.append(week_map.get(day, 0))

    return ok(
        {
            "today": {
                "total": total,
                "success": success,
                "failed": failed,
                "rate": rate,
            },
            "distribution": distribution,
            "week": {"labels": labels, "counts": counts},
        }
    )
