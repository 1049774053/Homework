# dj-log-agent

电检log解析 Agent 项目。

## 环境准备

1. 创建虚拟环境
2. 安装依赖
3. 配置 `config/settings.yaml` 和 `.env`

## 启动服务

```bash
uvicorn app.main:app --reload
```

## Web 页面

浏览器访问：

`http://127.0.0.1:8000/`

页面支持：
- 粘贴原始日志文本
- 导入 `.txt` / `.log` 文件
- 以异步任务方式提交完整日志，不裁剪输入
- 等待本地模型返回 Markdown 结果
- 查看渲染后的 Markdown 和原始 Markdown

## API

接口：

`POST /api/v1/analyze`
`POST /api/v1/analyze/jobs`
`GET /api/v1/analyze/jobs/{task_id}`

请求示例：

```json
{
  "log_text": "10 03\n50 03 00 32 00 C8",
  "question": "为什么进入标定模式失败？"
}
```

异步任务创建响应示例：

```json
{
  "success": true,
  "task_id": "7b3d7d0a-6be3-4f98-bbc4-4d7ce7c8f7d7",
  "status": "pending"
}
```

异步任务查询响应示例：

```json
{
  "success": true,
  "task_id": "7b3d7d0a-6be3-4f98-bbc4-4d7ce7c8f7d7",
  "status": "succeeded",
  "result_markdown": "## 分析结果\n- 已进入扩展模式",
  "result_html": "<h2>分析结果</h2><ul><li>已进入扩展模式</li></ul>",
  "error": null
}
```
