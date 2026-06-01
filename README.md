# 学生管理系统

基于 **Python + FastAPI + SQLAlchemy + MySQL** 的本地 Web 学生管理系统，无需 Docker。

## 功能

- 用户登录（Session）
- 学生信息管理（增删改查、搜索）
- 班级管理
- 课程管理
- 成绩管理（同一学生 + 课程 + 学期唯一）
- 首页数据统计

## 环境要求

- Python 3.10+
- MySQL 5.7+ 或 8.0（本地安装并启动服务）

## 快速开始

### 1. 进入项目目录

```bash
cd student_mgmt
```

### 2. 创建虚拟环境并安装依赖

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 3. 配置数据库

复制环境变量文件并修改 MySQL 密码：

```bash
copy .env.example .env
```

编辑 `.env`：

```env
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=你的密码
MYSQL_DATABASE=student_mgmt
SECRET_KEY=随机字符串
```

### 4. 初始化数据库与演示数据

```bash
python scripts/init_db.py
```

脚本会自动创建数据库、表结构，并导入演示数据。

### 5. 启动服务

```bash
python run.py
```

浏览器访问：<http://127.0.0.1:8000>

默认管理员账号：**admin** / **admin123**

## 项目结构

```
student_mgmt/
├── app/
│   ├── main.py          # FastAPI 入口
│   ├── config.py        # 配置
│   ├── database.py      # 数据库连接
│   ├── auth.py          # 密码加密
│   ├── deps.py          # 登录依赖
│   ├── models/          # ORM 模型
│   ├── routers/         # 路由
│   ├── templates/       # Jinja2 页面
│   └── static/          # 静态资源
├── scripts/
│   ├── init_db.py       # 初始化脚本
│   └── init_database.sql
├── run.py
├── requirements.txt
└── .env.example
```

## API 文档

启动后访问：<http://127.0.0.1:8000/docs>（OpenAPI 自动生成）

## 常见问题

**连接 MySQL 失败**

- 确认 MySQL 服务已启动
- 检查 `.env` 中的用户名、密码、端口

**bcrypt 报错**

- 使用 `pip install bcrypt==4.2.1`（已在 requirements.txt 中固定版本）
