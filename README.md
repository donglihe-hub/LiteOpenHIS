# LiteHIS (Python 门诊闭环示例)

LiteHIS 是一个轻量级 Python HIS 示例项目，覆盖门诊核心闭环并提供核心模块 CRUD：

- 患者信息增删改查（CRUD）
- 挂号/就诊/诊断增删改查（CRUD）
- 处方增删改查（CRUD）
- 收费回执增删改查（CRUD）
- 用户与角色增删改查（CRUD）
- 挂号
- 就诊诊断
- 处方
- 收费开票

技术栈：`FastAPI + PostgreSQL + Vue3 SPA + Docker Compose`

## 1. 快速启动

在 `litehis` 目录下执行：

```bash
bash scripts/up.sh
```

访问地址：

- 前端：`http://localhost`
- 后端健康检查：`http://localhost:8000/healthz`

停止服务：

```bash
bash scripts/down.sh
```

重置数据库并重建：

```bash
bash scripts/reset.sh
```

## 2. 默认账号

- 管理员：`admin / admin123`
- 医生：`doctor1 / doctor123`
- 收费员：`cashier1 / cashier123`

## 3. 角色权限

- `admin`：系统管理、用户管理、全业务访问
- `doctor`：患者建档、挂号、诊断、处方
- `cashier`：收费、回执查询、患者查看

## 4. 关键 API

前缀：`/api/v1`

- `POST /auth/login`
- `GET/POST/PUT/DELETE /patients`（`PUT/DELETE` 需 id）
- `GET/POST/PUT/DELETE /visits`（`PUT/DELETE` 需 id）
- `GET/POST/PUT/DELETE /visits/{id}/diagnosis`
- `GET/POST/PUT/DELETE /prescriptions`（`PUT/DELETE` 需 id）
- `POST /billing/checkout`
- `GET/PUT/DELETE /billing/receipts/{id}`
- `GET /billing/receipts`
- `GET/POST/PUT/DELETE /admin/roles`（`PUT/DELETE` 需 id）
- `GET/POST/PUT/DELETE /admin/users`（`PUT/DELETE` 需 id）

## 5. 数据模型

- `users`, `roles`, `user_roles`
- `patients`
- `visits`
- `diagnoses`
- `prescriptions`, `prescription_items`
- `invoices`, `invoice_items`, `payments`

就诊状态：

`registered -> in_consultation -> prescribed -> paid -> completed`

（当前 MVP 已实现到 `paid`，`completed` 预留）

## 6. 本地开发（可选）

后端：

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
python seed_data.py
uvicorn app.main:app --reload
```

前端：

```bash
cd frontend
npm install
npm run dev
```
