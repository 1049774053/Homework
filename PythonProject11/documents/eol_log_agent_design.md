# 电检log解析 Agent 设计方案

## 1. 目标与范围

第一版目标是基于 LangChain 搭建一个电检log解析服务，面向汽车产线 EOL 检测与 ECU 标定场景，接收原始多行日志文本，调用本地 LLM 输出专业解析结果。

本期范围：
- 先做后端 HTTP API 服务
- 输入为原始文本日志
- 使用 LangChain 封装单任务分析能力
- LLM 连接配置可外部配置
- 系统提示词可外部配置
- 内置 EOL/UDS 标定流程知识库
- 返回结构化 JSON 和模型原始分析结果

本期不做：
- Web 页面
- SQL 生成功能
- 多轮对话
- Python 侧十六进制报文结构化解析
- 向量库 / RAG / 数据库知识库
- 多工具 ReAct Agent

## 2. 关键决策

### 2.1 服务形态

第一阶段实现 HTTP API 服务，后续再追加 Web 页面。这样可以先稳定核心分析能力，避免界面层影响接口设计。

### 2.2 输入方式

接口只接收原始日志文本，不要求调用方先结构化拆分字段。日志语义识别、Hex 命令匹配、流程判断都交由 LLM 完成。

### 2.3 实现范式

虽然对外称为“日志解析 agent”，内部实现不采用复杂多工具 AgentExecutor，而采用更稳定的 LangChain Runnable/Chain 方案。

原因：
- 当前只有单一核心任务：日志分析
- 本地模型对 tool calling 的兼容性不一定稳定
- 复杂 agent 编排会增加失败面，不提升本期业务价值

### 2.4 配置边界

以下内容做成外部可配置：
- LLM 连接配置
- 系统提示词

以下内容先内置在代码中：
- EOL/UDS 标定流程知识库

## 3. 总体架构

建议采用五层结构：

1. API 层
   - 使用 FastAPI 暴露 `POST /api/v1/analyze`
   - 负责请求校验、响应封装、错误码返回

2. Agent 应用层
   - 提供 `LogAnalyzeAgent`
   - 负责拼装系统提示词、知识库、用户问题、原始日志
   - 调用 LangChain 执行分析

3. LLM 适配层
   - 屏蔽不同本地模型接入差异
   - 默认支持 OpenAI-compatible 接口
   - 后续可扩展 Ollama 或其他 provider

4. Prompt 配置层
   - 从外部文件读取系统提示词
   - 支持后续直接替换提示词内容，不改业务代码

5. 领域知识层
   - 内置 EOL/UDS 标定流程知识库
   - 作为系统上下文注入 LLM

## 4. 请求处理流程

单次分析流程如下：

`原始日志文本 -> FastAPI -> LogAnalyzeAgent -> LangChain -> 本地 LLM -> 结构化结果校验/修复 -> API 响应`

具体说明：
- API 层接收 `log_text` 和可选 `question`
- Agent 层读取外部系统提示词
- Agent 层加载内置 EOL/UDS 知识库并拼接到 system prompt
- LangChain 调用本地模型进行分析
- 服务层校验模型输出是否符合目标 JSON schema
- 校验成功则直接返回
- 校验失败则进入一次格式修复流程
- 若仍失败，则返回明确错误码

## 5. API 设计

### 5.1 路径

`POST /api/v1/analyze`

### 5.2 请求体

```json
{
  "log_text": "原始多行log文本",
  "question": "可选，用户补充问题"
}
```

字段约束：
- `log_text`：必填，原始多行日志文本
- `question`：可选，用于补充分析目标，如“为什么进入标定模式失败”

### 5.3 成功响应

```json
{
  "success": true,
  "request_id": "uuid",
  "data": {
    "summary": "对本次日志的简要结论",
    "process_category": "进入标定模式",
    "current_step": "进入扩展模式",
    "next_step": "执行工厂模式确认",
    "communication_status": "成功",
    "matched_frames": [
      {
        "hex": "10 03",
        "type": "request",
        "meaning": "进入扩展模式"
      }
    ],
    "issues": [
      {
        "title": "前置条件未满足",
        "detail": "Bit0=1，近光灯条件未满足",
        "evidence": "71 01 9A AC ..."
      }
    ],
    "suggestions": [
      "确认近光灯状态后重试"
    ],
    "raw_answer": "模型原始完整分析文本"
  },
  "error": null
}
```

### 5.4 失败响应

```json
{
  "success": false,
  "request_id": "uuid",
  "data": null,
  "error": {
    "code": "LLM_CALL_FAILED",
    "message": "本地模型调用失败"
  }
}
```

### 5.5 预定义错误码

- `INVALID_REQUEST`
- `PROMPT_LOAD_FAILED`
- `LLM_CALL_FAILED`
- `MODEL_OUTPUT_INVALID`

## 6. 配置设计

### 6.1 配置文件

建议拆分为两类：

1. `config/settings.yaml`
   - 存放非敏感配置
   - 如 app 名称、provider、base_url、model、timeout、prompt 路径

2. `.env`
   - 存放敏感配置
   - 如 `LLM_API_KEY`

### 6.2 配置示例

`config/settings.yaml`

```yaml
app:
  name: dj-log-agent
  env: dev

llm:
  provider: openai_compatible
  base_url: http://127.0.0.1:8000/v1
  model: your-local-model
  temperature: 0
  timeout_seconds: 60

agent:
  system_prompt_path: prompts/eol_log_analyzer_system.txt
```

`.env`

```env
LLM_API_KEY=your-key
```

### 6.3 配置策略

- 长提示词不直接写入 YAML，而是独立为文本文件
- 启动时读取 YAML 与 `.env`
- provider 层负责将配置映射到具体 LangChain 模型初始化参数

## 7. 提示词与知识库设计

### 7.1 系统提示词

系统提示词采用外部文件管理，初始内容使用用户提供的专业提示词。后续允许直接替换文本文件内容。

### 7.2 知识库注入

EOL/UDS 流程知识库先以内置 Python 常量模块保存，例如：

`app/knowledge/eol_calibration.py`

运行时将：
- 外部系统提示词
- 内置标定流程知识库
- 用户问题
- 原始日志文本

组合成最终传给模型的上下文。

## 8. 结构化输出策略

### 8.1 主路径

优先要求模型直接输出目标 JSON，字段包括：
- `summary`
- `process_category`
- `current_step`
- `next_step`
- `communication_status`
- `matched_frames`
- `issues`
- `suggestions`
- `raw_answer`

### 8.2 回退路径

若模型未严格输出 JSON，则触发一次格式修复流程：
- 将第一次输出作为输入
- 要求模型重整为目标 schema

注意：回退流程只负责修复输出格式，不做 Python 侧报文语义解析。

### 8.3 最终兜底

若结构仍不合法：
- 返回 `MODEL_OUTPUT_INVALID`
- 保留必要调试信息

## 9. 目录结构

```text
dj_log/
├── app/
│   ├── api/
│   │   └── v1/
│   │       └── analyze.py
│   ├── core/
│   │   ├── config.py
│   │   └── logging.py
│   ├── schemas/
│   │   └── analyze.py
│   ├── services/
│   │   └── log_analyzer_agent.py
│   ├── llm/
│   │   ├── factory.py
│   │   └── providers.py
│   ├── prompts/
│   │   └── loader.py
│   ├── knowledge/
│   │   └── eol_calibration.py
│   └── main.py
├── config/
│   └── settings.yaml
├── prompts/
│   └── eol_log_analyzer_system.txt
├── tests/
│   ├── test_api_analyze.py
│   ├── test_config.py
│   └── test_log_analyzer_agent.py
├── documents/
│   └── eol_log_agent_design.md
├── plans/
│   └── 2026-05-08-eol-log-agent_plan.md
├── TODO.md
├── .env.example
├── pyproject.toml
└── README.md
```

## 10. 测试策略

第一版测试重点是服务稳定性和契约正确性，而不是验证模型“是否足够聪明”。

### 10.1 配置测试

- `settings.yaml` 能正确加载
- `.env` 能注入敏感配置
- 缺失关键配置时能返回明确错误

### 10.2 Prompt/知识库测试

- 提示词文件能正确读取
- 内置知识库能正确拼装进最终 prompt
- 提示词文件缺失时能返回预期错误

### 10.3 Agent 服务测试

- 模拟 LLM 返回合法 JSON，验证结构映射
- 模拟 LLM 返回普通文本，验证格式修复流程
- 模拟 LLM 调用失败，验证错误封装

### 10.4 API 契约测试

- 正常请求返回 `success / request_id / data`
- 缺失 `log_text` 时返回参数错误
- 较大文本输入时接口仍能处理

### 10.5 人工烟测

在本地模型配置完成后，使用 2 到 3 份真实或脱敏日志做 smoke test，重点验证：
- 当前流程识别是否正确
- 步骤跳转判断是否符合知识库
- Bit 位解释是否正确
- 失败建议是否有可执行性

## 11. 风险与取舍

### 11.1 模型结构化输出不稳定

风险：
- 本地模型可能不能稳定输出 JSON

应对：
- 使用明确 schema 提示
- 增加一次格式修复调用
- 最终保留错误码和调试信息

### 11.2 原始日志格式差异大

风险：
- 不同设备或日志系统的文本格式不统一

应对：
- 第一版只要求传入原始文本
- 通过提示词强调提取 Hex 与方向信息
- 后续如有必要再补轻量预处理

### 11.3 过早引入复杂 Agent 机制

风险：
- 多工具、多轮状态机会显著增加调试难度

应对：
- 第一版只保留单任务分析链
- 待 Web、日志样本、真实使用模式稳定后再决定是否演进为 LangGraph

## 12. 下一阶段实施原则

- 先完成最小 API 闭环
- 严格按 TDD 实施
- 先保证接口稳定，再追加 Web 页面
- 不做与当前闭环无关的抽象和扩展
