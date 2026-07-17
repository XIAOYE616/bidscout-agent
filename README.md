# BidScout Agent

智能招投标情报聚合与订阅系统。项目来自 2026 AI 先锋未来人才大赛超聚变企业命题，目前处于 **Phase 1：意图解析与报告生成闭环**。

## 项目目标

用户可以输入：

```text
最近3个月上海的充电桩招标信息有哪些？请每天早上9点汇总给我。
```

系统将其解析为结构化任务：

```json
{
  "topic": "充电桩",
  "region": "上海",
  "execution_type": "scheduled",
  "frequency": "daily",
  "trigger_time": "09:00"
}
```

后续阶段将完成多来源抓取、内容清洗、双层去重、定时增量与 Word 报告交付。

## 当前已实现

- [x] FastAPI 可运行服务
- [x] 中文自然语言意图解析
- [x] 主题、区域、时间范围、频率与触发时刻提取
- [x] Pydantic 结构化校验
- [x] 根据传入公告生成 `.docx` 报告
- [x] 基础自动化测试
- [ ] 两个公开招投标来源适配器
- [ ] 免费会员登录来源
- [ ] 数据清洗、相似去重与增量记录
- [ ] APScheduler 持久化定时任务
- [ ] Web UI 与完整 Demo

## 快速开始

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

打开接口文档：`http://127.0.0.1:8000/docs`

### 解析自然语言

```bash
curl -X POST http://127.0.0.1:8000/api/intents/parse \
  -H "Content-Type: application/json" \
  -d "{\"query\":\"最近3个月上海的充电桩招标信息有哪些？请每天早上9点汇总给我\"}"
```

### 生成 Word 报告

`POST /api/reports/generate` 接受用户原始问题和动态传入的公告列表，不在程序中硬编码招标结果。

## 项目结构

```text
app/
├─ main.py
├─ schemas.py
└─ services/
   ├─ intent_parser.py
   └─ report_builder.py
docs/
tests/
```

## 设计原则

1. 原文负责事实，AI 负责理解和结构化。
2. 每条摘要必须保留来源链接和发布时间。
3. 定时报告只推送新增内容。
4. 登录来源只使用本人免费会员权限，不绕过验证码或付费限制。

## 运行测试

```bash
pytest -q
```

## 作者

叶又铭｜长春大学旅游学院人工智能专业｜AI Agent 应用开发方向

