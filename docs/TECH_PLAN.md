# 技术开发方案（FastAPI + MySQL + React 原型）

## 1. 总体架构
目标：在 Challenge Cup 原型阶段交付“可演示的完整链路”，同时为后续社区与 AI 工具链扩展预留接口和数据结构。

### 1.1 架构分层
1. 前端（React）
   - 页面/路由：`/`、`/courses`、`/community`、`/tools`、`/policy`、`/international`、`/research` 等
   - 与后端通过 REST API 交互
2. 后端（FastAPI）
   - 统一鉴权/路由/参数校验
   - 工具原型：CSV 上传 -> 聚合统计
   - 课程/社区/政策等列表接口（原型可 Mock/也可落库）
3. 数据库（MySQL）
   - 存储用户、课程元数据、社区帖子、工具记录等
4. AI 服务（外部/可插拔）
   - 可集成 Dify、RAGFlow 或直接调用 LLM 服务
   - 原型阶段先通过“规则/模板 + Mock”实现稳定演示，再逐步替换为 AI 推理

### 1.2 关键设计原则
1. 可演示优先：原型接口先跑通并返回确定结构的数据
2. 可扩展：AI 能力采用“Provider 接口”封装，便于替换服务商
3. 可追溯：工具调用与 AI 输出要有记录（用于研究与复盘）
4. 可控风险：上传与隐私策略、错误提示与限流必须有最小保障

## 2. 技术选型与版本建议（可写入商业计划书）
前端：
- React + TypeScript
- 路由：`wouter`（或后续可替换为 React Router）
- UI：TailwindCSS（或保持当前 UI 组件方案）

后端：
- Python 3.11
- FastAPI
- SQLAlchemy 2.x（ORM）
- Alembic（迁移）
- Pydantic Settings（配置管理）
- JWT（可选，原型阶段可延后，但建议预留鉴权接口）

数据库：
- MySQL 8.0+

## 3. 项目目录结构（建议）
```
.
├─ docs/
│  ├─ PRD.md
│  └─ TECH_PLAN.md
├─ backend/
│  ├─ requirements.txt
│  ├─ .env
│  ├─ README.md
│  └─ app/
│     ├─ main.py
│     ├─ core/
│     ├─ db/
│     └─ api/
│        └─ v1/
│           └─ ...
├─ frontend/（后续建议迁移）
│  ├─ README.md
│  └─ src/...
└─ （你当前已有的页面 TSX 可先作为 legacy 留存，逐步迁移到 frontend/src）
```

## 4. 数据模型（MySQL 初版）
原型阶段建议先落库“可演示的数据实体”，后续再补全评论、积分、学习进度等。

建议表：
1. `users`
   - `id`、`username`、`password_hash`、`role`（teacher/researcher/admin）、`created_at`
2. `course_modules`
   - `id`、`phase`（基础认知/工具实操/教学融合/反思提升/落地验证）、`level`、`title`、`hours`、`desc`、`topics_json`
3. `community_posts`
   - `id`、`category`（公告/资源/经验/求助/讨论）、`title`、`preview`、`body`（可选）、`author_id`、`pinned`、`created_at`、`stats_json`
4. `tool_csv_runs`
   - `id`、`user_id`（可为空）、`tool_type`（scores_analysis）、`input_schema_json`、`result_json`、`created_at`、`cost_estimate`（可选）
5. `announcements`（可选）
   - 用于社区公告区

## 5. 后端 API 设计（原型可演示优先）
统一前缀：`/api/v1`

### 5.1 Health
- `GET /api/v1/health`
  - 返回：`{"status":"ok","version":"..."}` 用于联调与部署探活

### 5.2 课程列表
- `GET /api/v1/courses/modules`
  - 返回：课程模块列表（支持按 `phase`/`level` 过滤，原型阶段可先忽略过滤）

### 5.3 社区列表（原型）
- `GET /api/v1/community/posts`
  - 参数：`category`（可选）
  - 返回：帖子列表（置顶优先）

### 5.4 政策与国际（原型 Mock）
- `GET /api/v1/policy/national`
- `GET /api/v1/policy/local`
- `GET /api/v1/international/frameworks`

### 5.5 AI 工具原型：成绩 CSV 分析
- `POST /api/v1/tools/scores-analysis`
  - `multipart/form-data`
    - `file`：CSV 文件
    - `score_column`（可选）：成绩列名
    - `pass_mark`（可选，默认 60）
  - 返回：
    - `class_stats`：`count`、`mean`、`pass_rate`
    - `bins`：分箱分布（用于前端图表）
    - `advice`：基于模板的教学建议（原型阶段为规则/模板，不依赖真实大模型推理）

> 注意：该工具原型的目标是“结构稳定 + 可演示”，后续再接入真正的 AI 分析与可解释引用。

## 6. AI 集成方案（RAG/Dify/RAGFlow 预留）
### 6.1 Provider 抽象
定义接口（概念）：
1. `KnowledgeSearch(query, tags/filters) -> retrieved_chunks`
2. `Generate(prompt, context) -> answer`
3. `Explain(answer) -> citations/mapping`

Provider 实现：
- `MockProvider`：原型阶段用于稳定演示
- `DifyProvider`：调用 Dify 的应用/工作流接口
- `RAGFlowProvider`：调用 RAGFlow 的检索与生成链路
- `DirectLLMProvider`（可选）：直接调用模型服务

### 6.2 RAG 工作流（建议）
1. 数据导入：课程/政策/工具指南 -> 文档切分 -> 向量化 -> 索引（由外部 RAGFlow 处理）
2. 检索：按用户问题/课程模块过滤检索 topK chunk
3. 生成：把检索结果拼入 prompt，要求输出“建议 + 依据（来源片段）”
4. 记录：保存“输入/检索结果ID/输出/耗时/成本估算”用于研究与复盘

## 7. 文件上传与安全策略
1. 允许 MIME/扩展名校验：仅允许 `.csv`
2. 大小限制：例如单次 <= 10MB（可在配置中调整）
3. 字段校验：
   - score_column 不存在 -> 返回 400 并给出可用列名
   - 分数解析失败 -> 返回 422
4. 输出可控：
   - `advice` 使用模板或 AI 解释输出，并在前端显式提示“参考建议，不替代专业判断”

## 8. 部署与运行（本地开发/演示）
### 8.1 本地运行
1. 启动 MySQL（可用本机安装或 Docker）
2. 配置 `backend/.env`
3. 安装依赖并运行：
   - `cd backend`
   - `python -m venv .venv`
   - `pip install -r requirements.txt`
   - `uvicorn app.main:app --reload --port 8000`

### 8.2 部署建议（商业计划书可写）
- 开发环境：直接用 `uvicorn` + 反向代理（Nginx 可选）
- 生产环境：建议使用容器化（后续可加入 Dockerfile + docker-compose）

## 9. 风险与对策
1. 前端工程化缺失（当前仓库可能是页面原型拼接）
   - 对策：后端接口先稳定，前端再逐步迁移到 `frontend/` 的 Vite 工程
2. AI 服务可用性（第三方接口限流/不可控）
   - 对策：Provider 抽象 + Mock 兜底；原型阶段确保“不依赖 AI 仍可演示”
3. 数据隐私合规
   - 对策：上传仅做分析不存储/或可配置存储周期；输出不回传原始敏感字段

## 10. 开发计划拆分（按模块）
### 第一周（原型骨架 + 文档）
- 完成 PRD、接口清单、数据模型草案
- 后端：实现 health + courses/modules mock + 工具 CSV 分析接口
- 前端：实现路由与页面挂载（或保持现有原型）

### 第二周（联调演示）
- 前后端联调工具原型：CSV -> 统计 -> 图表渲染
- 社区/政策列表接口打通（mock->落库可逐步迭代）

### 第三周（打磨与验收）
- 错误处理与提示完善
- 记录工具调用结果（供答辩材料）
- 输出商业计划书与技术路线图（从 PRD 与 TECH_PLAN 直接抽取）

