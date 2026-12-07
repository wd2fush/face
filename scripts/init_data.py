"""初始化管理员、演示账号与 10 名人员。运行：python scripts/init_data.py"""

import os
import sys

import django

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "simpleface.settings")
django.setup()

from django.contrib.auth.models import User          # noqa: E402

from faceapp.models import Person                    # noqa: E402

PEOPLE = [
    ("P001", "张三", "市场部"),
    ("P002", "李四", "技术部"),
    ("P003", "王五", "人事部"),
    ("P004", "赵六", "财务部"),
    ("P005", "钱七", "技术部"),
    ("P006", "孙八", "市场部"),
    ("P007", "周九", "人事部"),
    ("P008", "吴十", "财务部"),
    ("P009", "郑一", "技术部"),
    ("P010", "王二", "市场部"),
]


def main():
    if not User.objects.filter(username="admin").exists():
        User.objects.create_superuser("admin", "", "admin123456")
        print("已创建管理员：admin / admin123456")
    if not User.objects.filter(username="demo").exists():
        User.objects.create_user("demo", "", "demo123456")
        print("已创建演示账号：demo / demo123456")

    for code, name, department in PEOPLE:
        Person.objects.get_or_create(
            code=code, defaults={"name": name, "department": department}
        )

    print(f"人员初始化完成，共 {Person.objects.count()} 人")


if __name__ == "__main__":
    main()
