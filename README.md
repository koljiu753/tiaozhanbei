# 民族地区教师辅助教学平台（原型/Challenge Cup）

## 仓库内容
- `docs/PRD.md`：产品需求文档（更详尽版本）
- `docs/TECH_PLAN.md`：FastAPI + MySQL + React（原型）技术方案
- `backend/`：FastAPI 后端工程骨架（包含 `requirements.txt`、`.env`、路由与 CSV 工具原型）

> 说明：你当前根目录下已有一套前端页面 TSX（偏“静态原型拼装”）。本次先交付可落地的 PRD 与后端原型接口；后续建议把前端逐步迁移到 `frontend/` 的标准 Vite 工程。

## 后端启动
1. 进入 `backend/`
2. 创建虚拟环境并安装依赖
3. 启动 `uvicorn`

详见：`backend/README.md`

## 数据库
- 默认使用 MySQL 作为数据库（字段与表的创建为“原型阶段自动建表”，正式阶段建议用 Alembic 迁移）

## API
- `GET /api/v1/health`
- `GET /api/v1/courses/modules`
- `GET /api/v1/community/posts`
- `GET /api/v1/policy/national`
- `GET /api/v1/policy/local`
- `GET /api/v1/international/frameworks`
- `POST /api/v1/tools/scores-analysis`（CSV 文件上传，返回聚合统计与教学建议模板）

