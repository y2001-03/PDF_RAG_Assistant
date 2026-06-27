# PDF_RAG_Assistant

`PDF_RAG_Assistant` 是一个用于学习和展示 RAG 全流程的 V1.0 项目，聚焦于 PDF 文档问答场景。项目覆盖从 PDF 上传、文本解析、分块、向量化、FAISS 检索，到基于检索上下文生成回答并返回来源引用的完整链路。

## 项目介绍

这是一个面向本地单机演示的最小可用版本，目标是帮助快速验证 PDF RAG 的核心工作流，而不是生产级多用户系统。

## 技术栈

### 后端

- Python
- FastAPI
- Pydantic Settings
- PyMuPDF
- FAISS
- OpenAI Compatible SDK（对接 DashScope compatible API）

### 前端

- Vue 3
- TypeScript
- Vite
- Element Plus
- Axios

## 功能列表

- PDF 上传
- PDF 文本解析
- 文本切分为 chunks
- 生成 Embedding
- 本地 FAISS 向量索引
- Top-K 相关片段检索
- 基于检索上下文进行问答
- 返回 `answer + sources` 来源信息

## RAG 流程

1. 上传 PDF 文件
2. 解析 PDF 文本内容
3. 按配置进行 chunk 切分
4. 为 chunk 生成 embedding
5. 写入本地 FAISS 索引
6. 用户提问后生成 query embedding
7. 检索最相关的 chunks
8. 将检索上下文传给大模型生成回答
9. 返回答案与来源页码、文件名、chunk 标识

返回结构示例：

```json
{
  "answer": "...",
  "sources": [
    {
      "source_file": "demo.pdf",
      "page_number": 1,
      "chunk_id": "demo.pdf-p1-c0"
    }
  ]
}
```

## 项目结构

```text
PDF_RAG_Assistant/
|-- backend/
|   |-- app/
|   |   |-- api/
|   |   |-- schemas/
|   |   |-- services/
|   |   |-- vectorstore/
|   |   `-- main.py
|   |-- requirements.txt
|   `-- storage/  (本地运行目录，uploads/indexes 不提交)
|-- frontend/
|   |-- src/
|   |-- package.json
|   |-- tsconfig.json
|   |-- vite.config.ts
|   `-- index.html
|-- .env.example
|-- .gitignore
|-- docker-compose.yml
`-- README.md
```

## 后端启动方式

1. 进入项目目录

```powershell
cd D:\vscode\PDF_RAG_Assistant
```

2. 复制环境变量模板

```powershell
Copy-Item .env.example .env
```

3. 启动后端

```powershell
D:\vscode\tools\Python312-embed\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8001
```

后端地址：

- `http://127.0.0.1:8001`
- 健康检查：`http://127.0.0.1:8001/api/v1/health`

## 前端启动方式

```powershell
cd D:\vscode\PDF_RAG_Assistant\frontend
npm.cmd install
npm.cmd run dev -- --host 127.0.0.1 --port 5173
```

前端地址：

- `http://127.0.0.1:5173`

## API Key 说明

项目通过 `.env` 读取以下配置：

```env
DASHSCOPE_API_KEY=
DASHSCOPE_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
LLM_MODEL=deepseek-v4-flash
EMBEDDING_MODEL=text-embedding-v3
DEBUG=false
CHUNK_SIZE=500
CHUNK_OVERLAP=100
RETRIEVAL_TOP_K=5
```

字段说明：

- `DASHSCOPE_API_KEY`：DashScope compatible API 的密钥
- `DASHSCOPE_BASE_URL`：DashScope compatible API 基础地址
- `LLM_MODEL`：问答模型名称
- `EMBEDDING_MODEL`：向量模型名称
- `DEBUG`：是否以调试模式运行
- `CHUNK_SIZE`：文本切分大小
- `CHUNK_OVERLAP`：文本切分重叠长度
- `RETRIEVAL_TOP_K`：检索返回的 chunk 数量

## Mock Fallback 说明

如果没有配置可用的 API Key，或者外部模型调用失败，项目会自动回退到 mock 模式：

- Embedding 失败时，自动使用 mock embedding
- LLM 调用失败时，自动返回 mock answer
- 不影响前后端联调和接口结构验证
- 便于先验证上传、检索、问答、来源展示链路

## 当前 V1.0 状态

当前版本定位为 V1.0 最小可用演示版，已经覆盖：

- 后端启动
- 前端启动
- Health 接口可用
- PDF 上传可用
- 文档入库与索引可用
- 问答接口可用
- `sources` 来源返回可用
- 无真实 API Key 时可走 mock fallback

当前版本未包含：

- 用户系统
- 多租户
- 复杂权限控制
- Rerank
- LangGraph

## 注意事项

- `.env` 仅用于本地开发，不应提交到 GitHub
- `frontend/node_modules`、`frontend/dist`、`backend/storage/uploads`、本地 FAISS 索引均属于运行产物，不应提交
- PowerShell 下如 `npm` 受执行策略影响，建议使用 `npm.cmd`
- 当前联调示例使用端口：后端 `8001`，前端 `5173`
- 如果本地 Python 环境不同，请按实际环境替换启动命令中的 Python 路径
