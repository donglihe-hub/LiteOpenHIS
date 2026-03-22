#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if docker compose version >/dev/null 2>&1; then
  DC="docker compose"
elif command -v docker-compose >/dev/null 2>&1; then
  DC="docker-compose"
else
  echo "未检测到 docker compose，请先安装 Docker Compose。"
  exit 1
fi

echo "[1/4] 构建并启动容器..."
$DC up -d --build

echo "[2/4] 等待数据库就绪..."
until $DC exec -T db pg_isready -U postgres -d litehis >/dev/null 2>&1; do
  sleep 2
  echo "  - 等待中..."
done

echo "[3/4] 执行数据库迁移..."
$DC exec -T api alembic upgrade head

echo "[4/4] 初始化默认账号..."
$DC exec -T api python seed_data.py

echo "启动完成。"
echo "前端地址: http://localhost"
echo "后端健康检查: http://localhost:8000/healthz"
