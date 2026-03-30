from __future__ import annotations

import io
import logging
from typing import Any

import numpy as np
import pandas as pd
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.models import CourseModule, CommunityPost
from app.db.session import get_db

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/health")
def health():
    return {"status": "ok", "api_v1_prefix": settings.api_v1_prefix}


# ----------------------------
# Mock data（用于原型阶段演示）
# ----------------------------
MOCK_COURSE_MODULES = [
    {
        "id": 1,
        "phase": "基础认知",
        "level": "入门",
        "title": "人工智能概论与教育应用",
        "hours": 3,
        "desc": "了解AI基本概念、发展历程，认识AI在教育领域的应用场景与潜力",
        "topics": ["AI发展简史", "机器学习基础概念", "AI教育应用案例", "民族地区AI教育现状"],
    },
    {
        "id": 2,
        "phase": "基础认知",
        "level": "入门",
        "title": "AI伦理与教育公平",
        "hours": 2,
        "desc": "探讨AI技术的伦理问题，理解AI在促进教育公平中的角色与责任",
        "topics": ["AI偏见与公平性", "数据隐私保护", "教育公平理论", "民族地区教育伦理"],
    },
    {
        "id": 3,
        "phase": "工具实操",
        "level": "基础",
        "title": "生成式AI工具入门",
        "hours": 4,
        "desc": "掌握ChatGPT、文心一言等生成式AI工具的基本操作与提示词技巧",
        "topics": ["大语言模型原理", "提示词工程基础", "文本生成实操", "多模态AI工具"],
    },
    {
        "id": 4,
        "phase": "工具实操",
        "level": "基础",
        "title": "AI辅助教学设计",
        "hours": 4,
        "desc": "利用AI工具辅助教案编写、课件制作、教学资源开发",
        "topics": ["AI辅助教案生成", "智能课件制作", "教学资源AI改编", "双语教学资源开发"],
    },
    {
        "id": 5,
        "phase": "工具实操",
        "level": "基础",
        "title": "AI数据分析与学情诊断",
        "hours": 3,
        "desc": "运用AI工具进行学生学习数据分析，实现精准教学",
        "topics": ["学习数据采集", "AI学情分析", "个性化教学策略", "教学效果可视化"],
    },
    {
        "id": 6,
        "phase": "教学融合",
        "level": "进阶",
        "title": "AI融合学科教学实践",
        "hours": 4,
        "desc": "将AI工具融入具体学科教学，设计AI增强的课堂教学方案",
        "topics": ["语文学科AI融合", "数学学科AI融合", "英语学科AI融合", "跨学科AI项目"],
    },
    {
        "id": 7,
        "phase": "教学融合",
        "level": "进阶",
        "title": "AI支持的差异化教学",
        "hours": 3,
        "desc": "利用AI技术实现面向不同学习需求的差异化教学策略",
        "topics": ["学习者画像构建", "自适应学习路径", "多语言教学支持", "特殊需求学生支持"],
    },
    {
        "id": 8,
        "phase": "教学融合",
        "level": "进阶",
        "title": "AI赋能课堂评价",
        "hours": 3,
        "desc": "运用AI工具创新课堂评价方式，实现形成性评价与总结性评价的有机结合",
        "topics": ["AI自动评分系统", "学习过程性评价", "多元评价设计", "评价数据分析"],
    },
    {
        "id": 9,
        "phase": "反思提升",
        "level": "进阶",
        "title": "AI时代的教师专业发展",
        "hours": 2,
        "desc": "反思AI对教师角色的影响，规划AI时代的专业发展路径",
        "topics": ["教师角色转型", "终身学习策略", "专业学习社区", "AI素养自评"],
    },
    {
        "id": 10,
        "phase": "反思提升",
        "level": "高级",
        "title": "AI教育创新项目设计",
        "hours": 4,
        "desc": "独立设计AI教育创新项目，完成从构思到实施的全过程",
        "topics": ["项目选题与设计", "实施方案制定", "效果评估设计", "成果展示与分享"],
    },
    {
        "id": 11,
        "phase": "落地验证",
        "level": "高级",
        "title": "边疆校实地教学实践",
        "hours": 8,
        "desc": "在内蒙古等民族地区学校进行实地教学实践与效果验证",
        "topics": ["实地调研方法", "教学实践记录", "师生反馈收集", "文化适应性调整"],
    },
    {
        "id": 12,
        "phase": "落地验证",
        "level": "高级",
        "title": "培训效果评估与改进",
        "hours": 3,
        "desc": "基于柯氏四级评估模型，系统评估培训效果并提出改进建议",
        "topics": ["反应层评估", "学习层评估", "行为层评估", "结果层评估"],
    },
]

MOCK_COMMUNITY_POSTS = [
    {
        "id": 1,
        "pinned": True,
        "category": "公告",
        "title": "欢迎加入AI教育公平平台教师社区！",
        "author": "平台管理员",
        "time": "2025-03-01",
        "replies": 24,
        "views": 356,
        "likes": 45,
        "preview": "亲爱的老师们，欢迎来到AI教育公平平台教师社区。这里是一个专为民族地区教师打造的学习交流空间...",
    },
    {
        "id": 2,
        "pinned": True,
        "category": "资源",
        "title": "【资源汇总】民族地区教师AI教学资源包（持续更新）",
        "author": "解嘉怡",
        "time": "2025-03-05",
        "replies": 18,
        "views": 289,
        "likes": 38,
        "preview": "整理了一份适合民族地区教师使用的AI教学资源包，包含教案模板、工具指南、视频教程等...",
    },
    {
        "id": 3,
        "pinned": False,
        "category": "经验",
        "title": "在牧区学校用文心一言辅助蒙古语-汉语双语教学的实践",
        "author": "巴图老师",
        "time": "2025-03-08",
        "replies": 12,
        "views": 178,
        "likes": 29,
        "preview": "我在内蒙古锡林郭勒盟的一所牧区小学任教，尝试用文心一言来辅助双语教学...",
    },
    {
        "id": 4,
        "pinned": False,
        "category": "求助",
        "title": "网络条件差的情况下，有哪些可以离线使用的AI教学工具？",
        "author": "阿依古丽",
        "time": "2025-03-07",
        "replies": 8,
        "views": 145,
        "likes": 15,
        "preview": "我在新疆南疆的一所乡村学校，网络信号不太稳定。想问问大家有没有可以离线使用的AI工具推荐...",
    },
    {
        "id": 5,
        "pinned": False,
        "category": "经验",
        "title": "用DeepSeek帮助学生理解数学应用题——藏区教学实录",
        "author": "扎西老师",
        "time": "2025-03-06",
        "replies": 15,
        "views": 203,
        "likes": 32,
        "preview": "在青海玉树的教学中，很多藏族学生在理解汉语数学应用题时存在困难。我尝试用DeepSeek...",
    },
]


@router.get("/courses/modules")
def list_course_modules(phase: str | None = None, db: Session = Depends(get_db)):
    # 优先落库查询；若数据库不可用，返回 mock 以保证原型可演示。
    try:
        q = db.query(CourseModule)
        if phase:
            q = q.filter(CourseModule.phase == phase)
        rows = q.all()
        if rows:
            return [
                {
                    "id": r.id,
                    "phase": r.phase,
                    "level": r.level,
                    "title": r.title,
                    "hours": r.hours,
                    "desc": r.desc,
                    "topics": list(r.topics_json or []),
                }
                for r in rows
            ]
    except SQLAlchemyError as e:
        logger.warning("DB query failed, fallback to mock: %s", e)

    filtered = MOCK_COURSE_MODULES
    if phase:
        filtered = [m for m in filtered if m["phase"] == phase]
    return filtered


@router.get("/community/posts")
def list_community_posts(category: str | None = None, db: Session = Depends(get_db)):
    try:
        # 置顶优先
        q = db.query(CommunityPost).order_by(CommunityPost.pinned.desc(), CommunityPost.created_at.desc())
        if category:
            q = q.filter(CommunityPost.category == category)
        rows = q.all()
        if rows:
            return [
                {
                    "id": r.id,
                    "pinned": bool(r.pinned),
                    "category": r.category,
                    "title": r.title,
                    "preview": r.preview,
                    "author": None if r.author_id is None else f"user#{r.author_id}",
                    "time": r.created_at.isoformat() if r.created_at else None,
                    "replies": (r.stats_json or {}).get("replies", 0),
                    "views": (r.stats_json or {}).get("views", 0),
                    "likes": (r.stats_json or {}).get("likes", 0),
                }
                for r in rows
            ]
    except SQLAlchemyError as e:
        logger.warning("DB query failed, fallback to mock: %s", e)

    posts = MOCK_COMMUNITY_POSTS
    if category:
        posts = [p for p in posts if p["category"] == category]
    return posts


@router.get("/policy/national")
def list_policy_national():
    # 原型阶段：先给结构固定的数据（你可以后续落库）
    return [
        {
            "title": "数字化赋能教师发展行动",
            "issuer": "教育部办公厅",
            "date": "2025年7月",
            "code": "教师厅函〔2025〕13号",
            "summary": "提出六大行动：教师数字素养提升、数字赋能教育教学改革等。",
            "tags": ["数字素养", "六大行动", "教师发展"],
            "importance": "核心",
            "url": "http://www.moe.gov.cn/",
        }
    ]


@router.get("/policy/local")
def list_policy_local():
    return [
        {
            "region": "内蒙古",
            "title": "国家智慧教育平台全域应用试点",
            "desc": "推进智慧教育平台应用，重点培训牧区教师数字化教学能力。",
            "source": "内蒙古教育厅",
        }
    ]


@router.get("/international/frameworks")
def list_international_frameworks():
    return [
        {
            "org": "UNESCO",
            "name": "AI Competency Framework for Teachers",
            "year": "2024",
            "desc": "定义教师在 AI 时代必须掌握的知识、技能和价值观。",
            "dimensions": [
                "以人为本的思维 (Human-centred Mindset)",
                "AI 伦理 (Ethics of AI)",
                "AI 基础与应用 (AI Foundations & Applications)",
                "AI 教学法 (AI Pedagogy)",
                "AI 促进专业学习 (AI for Professional Learning)",
            ],
            "levels": ["获取 (Acquire)", "深化 (Deepen)", "创造 (Create)"],
            "url": "https://www.unesco.org/en/articles/ai-competency-framework-teachers",
        }
    ]


def _pick_score_column(df: pd.DataFrame, score_column: str | None) -> str:
    if score_column and score_column in df.columns:
        return score_column

    if score_column and score_column not in df.columns:
        raise HTTPException(
            status_code=400,
            detail={
                "message": f"score_column 不存在：{score_column}",
                "available_columns": list(df.columns),
            },
        )

    # 自动选择：优先选择可转换为数值且非空数量最多的列
    best_col = None
    best_non_na = -1
    for c in df.columns:
        parsed = pd.to_numeric(df[c], errors="coerce")
        non_na = int(parsed.notna().sum())
        if non_na > best_non_na:
            best_non_na = non_na
            best_col = c
    if best_col is None or best_non_na <= 0:
        raise HTTPException(status_code=422, detail="未找到可用于分析的分数列（数值列）。")
    return best_col


@router.post("/tools/scores-analysis")
async def scores_analysis(
    file: UploadFile = File(...),
    score_column: str | None = Form(None),
    pass_mark: float = Form(60),
):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="仅支持 .csv 文件上传")

    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=400, detail="上传的文件为空")

    try:
        df = pd.read_csv(io.BytesIO(contents))
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"CSV 解析失败：{e}")

    score_col = _pick_score_column(df, score_column)
    scores = pd.to_numeric(df[score_col], errors="coerce").dropna()

    if len(scores) == 0:
        raise HTTPException(status_code=422, detail="分数列解析后为空，请检查 CSV 格式")

    mean = float(scores.mean())
    pass_rate = float((scores >= pass_mark).mean())

    # 分箱分布：用分位数构造 bins，便于前端做柱状/直方图
    quantiles = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
    edges = np.unique(np.quantile(scores.to_numpy(), quantiles))
    if len(edges) < 3:
        # 退化情况：使用等间隔
        mn, mx = float(scores.min()), float(scores.max())
        if mn == mx:
            edges = np.array([mn - 1, mn, mn + 1], dtype=float)
        else:
            edges = np.linspace(mn, mx, num=6)

    bins = pd.cut(scores, bins=edges, include_lowest=True)
    bin_counts = bins.value_counts(sort=False)

    bins_payload: list[dict[str, Any]] = []
    for interval, cnt in bin_counts.items():
        if interval is None:
            continue
        r = f"{float(interval.left):.0f}-{float(interval.right):.0f}"
        bins_payload.append({"range": r, "count": int(cnt)})

    # 教学建议（模板/规则，原型阶段保证稳定演示）
    advice: list[str] = []
    if pass_rate < 0.6:
        advice.append("及格率偏低：建议先回到关键概念与常见易错点，使用“示例讲解 + 练习巩固”完成补齐。")
        advice.append("对困难学生可采用分层作业：基础题保证掌握率，再逐步提升到应用题。")
        advice.append("建议下次测评前进行一次形成性小测，便于及时调整教学节奏。")
    elif pass_rate < 0.85:
        advice.append("整体达标：可以在巩固基础题的同时，引入一到两个更贴近生活/应用情境的练习。")
        advice.append("建议针对最高频错题类型做“微专题讲解”（10-15分钟）。")
        advice.append("可用同伴互助或分组讨论提升理解迁移能力。")
    else:
        advice.append("学习表现较好：可进入拓展阶段，提升学生的思维深度与迁移能力。")
        advice.append("建议布置挑战题或项目化任务，并引导学生解释解题思路。")
        advice.append("可用反思日志或课堂提问收集反馈，优化后续教学设计。")

    return {
        "tool_type": "scores_analysis",
        "input": {
            "score_column": score_col,
            "pass_mark": pass_mark,
            "count": int(len(scores)),
        },
        "class_stats": {
            "mean": mean,
            "pass_rate": pass_rate,
        },
        "bins": bins_payload,
        "advice": advice,
        "notes": "建议为规则/模板输出，非必然结论；后续将接入 AI 并提供可解释引用。",
    }

