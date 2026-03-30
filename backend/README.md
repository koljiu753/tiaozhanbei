# 后端（FastAPI + MySQL）快速启动

## 1. 准备环境
推荐 Python 3.11

```bash
cd backend
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
```

## 2. 配置环境变量
编辑 `backend/.env`：
- `DB_PASSWORD`
- `JWT_SECRET_KEY`（即便原型暂时不启用，也建议填真实值）

## 3. 启动服务
```bash
uvicorn app.main:app --reload --port 8000
```

服务地址：
- `http://localhost:8000/api/v1/health`

## 4. MySQL 初始化（原型）
当前骨架代码会在启动时自动建表（仅用于原型演示）。正式项目建议使用 Alembic 迁移。

建库命令示例（MySQL 客户端自行执行）：
```sql
CREATE DATABASE IF NOT EXISTS minzu_ai_platform DEFAULT CHARSET utf8mb4;
```

