# 简易人脸识别系统

基于 Django + face_recognition + MySQL 的课程项目：浏览器摄像头抓拍，后台提取 128 维人脸特征，与底库做 1:N 比对，返回人员信息并写入识别记录。

## 功能

- **登录 / 注销**：未登录访问业务页自动跳转 `/login/`。
- **人脸识别**：打开摄像头 → 抓拍 → 后台比对 → 展示姓名 / 编号 / 部门 / 距离 / 相似度。
- **人员管理**：人员增删改查、按姓名或编号搜索、分页；支持摄像头当场录入人脸或选择本地照片，可删除人脸。
- **识别记录**：分页、按结果筛选、按人员搜索，保留每次抓拍缩略图。
- **统计看板**：今日识别总数 / 成功 / 失败 / 成功率，结果分布饼图与近 7 天柱状图。
- **防重复录入**：同一张脸不允许挂在多个人员名下；本人重新录入则覆盖旧特征。
- **记录导出**：识别记录一键导出 Excel（选做 S4）。

## 识别判定规则

| 距离 | 判定 | 页面提示 |
| --- | --- | --- |
| ≤ 0.40 | 识别成功 | 显示人员信息 |
| 0.40 ~ 0.50 | 相似度偏低 | 提示调整姿态后重试，不暴露身份 |
| > 0.50 | 未查询到 | 数据库中未查询到该人员 |
| 0 张脸 / 多张脸 / 人脸短边 < 80px | 感知失败 | 对应提示，同样写入记录 |

阈值集中在 `simpleface/settings.py`，可用环境变量 `FACE_MATCH_THRESHOLD`、`FACE_LOW_THRESHOLD`、`FACE_MIN_SIZE`、`FACE_MAX_UPLOAD_MB` 覆盖。

## 技术栈

| 组件 | 版本 |
| --- | --- |
| Python | 3.12（代码兼容 3.10+） |
| Django | 4.2.16 |
| MySQL | 8.0（utf8mb4） |
| face_recognition | 1.3.0 |
| dlib-bin | 19.24.6 |
| numpy | 1.26.4 |
| Bootstrap | 5.3.3（本地文件） |
| ECharts | 5.5.1（本地文件） |

## 目录结构

```text
simple-face/
├── manage.py
├── simpleface/              # 项目配置（settings / urls / wsgi）
├── faceapp/
│   ├── models.py            # Person / FaceFeature / RecognizeLog
│   ├── views/               # pages / person / face / record / stats
│   ├── utils/               # response.py 统一 JSON；face.py 检测、特征、比对
│   ├── templates/           # base / login / recognize / persons / records / dashboard
│   └── static/              # css、js、vendor（bootstrap、echarts 离线资源）
├── scripts/                 # init_data / check_face / load_face / verify_match
├── photos/                  # 演示用照片
├── media/                   # 运行时上传（不入库）
└── requirements.txt
```

## 快速开始

### 1. 安装依赖

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

人脸识别库在 Windows 上建议用预编译包，避免源码编译 dlib：

```powershell
pip install dlib-bin==19.24.6
pip install face_recognition==1.3.0 --no-deps
pip install face_recognition_models==0.3.0
pip install "setuptools<81"
```

> `face_recognition_models` 依赖 `pkg_resources`，setuptools 81 及以上会移除该模块，导致 `import face_recognition` 误报“请安装 face_recognition_models”。

验证安装：

```powershell
python -c "import face_recognition, dlib, numpy; print('face ok', dlib.__version__, numpy.__version__)"
```

### 2. 创建数据库

```sql
CREATE DATABASE simple_face DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

数据库连接默认 `root / 123456 @ 127.0.0.1:3306`，可通过环境变量覆盖：`DB_NAME`、`DB_USER`、`DB_PASSWORD`、`DB_HOST`、`DB_PORT`。

### 3. 初始化

```powershell
python manage.py migrate
python scripts/init_data.py
```

可选：用命令行录入人脸并验证比对。

```powershell
python scripts/load_face.py P001 photos/P001.jpg
python scripts/verify_match.py photos/P001_2.jpg
```

### 4. 启动

```powershell
python manage.py runserver
```

访问 <http://127.0.0.1:8000/login/>。

## 默认账号

| 账号 | 密码 | 角色 |
| --- | --- | --- |
| admin | admin123456 | 超级管理员（可进 `/admin/`） |
| demo | demo123456 | 演示账号 |

## 使用说明

- 摄像头只能在 `http://127.0.0.1`、`http://localhost` 或 https 下调用，首次使用需在浏览器弹窗中选择“允许”。
- 人员管理页点击“录入人脸”会打开弹窗并自动请求摄像头，可“拍照并录入”，也可改用本地照片。
- 识别抓拍图保存在 `media/captures/YYYYMMDD/capture.jpg`（同名自动加随机后缀），数据库只存路径；人脸录入照片保存在 `media/faces/`。
- 删除人员、删除人脸、覆盖重录时会同步删除磁盘上的对应照片，识别历史记录保留（匹配人员置空）。

## 主要接口

| 方法 | 地址 | 作用 |
| --- | --- | --- |
| GET | `/api/persons/` | 人员分页列表（`page`、`keyword`） |
| POST | `/api/persons/save/` | 新增 / 编辑人员 |
| POST | `/api/persons/<id>/delete/` | 删除人员并清理人脸照片 |
| POST | `/api/face/register/` | 录入人脸（`person_id` + `image`） |
| POST | `/api/face/<id>/delete/` | 删除人脸并清理照片 |
| POST | `/api/recognize/` | 抓拍识别，返回结果与记录编号 |
| GET | `/api/records/` | 识别记录分页（`page`、`result`、`keyword`） |
| GET | `/api/records/export/` | 导出 Excel |
| GET | `/api/stats/` | 今日指标、结果分布、近 7 天次数 |

所有接口统一返回 `{"status": bool, "data": ..., "error": ...}`。

## 演示照片

`photos/` 中的示例照片来自 `face_recognition` 官方示例仓库，仅用于本地演示与自测；实际部署请替换为已授权的照片。

## 说明

- 第 7 章选做仅实现 Excel 导出（S4），多帧识别、连续识别、阈值实验未实现。
- `venv/`、`media/`、`__pycache__` 等已在 `.gitignore` 中排除，运行产生的数据不会入库。
