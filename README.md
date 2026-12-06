# Hello-Agents 学习实践

跟着《Hello-Agents》一边读一边动手写的代码仓库：前半部分是逐章练习，后半部分把书里的框架自己重新实现了一遍，沉淀成可复用的 `my_hello_agents` 包。

从零实现的内容包括：OpenAI 兼容的 LLM 客户端、五种 Agent 范式、工具注册与调用、三层记忆与 RAG 流水线、上下文工程、以及 MCP / A2A / ANP 三种多智能体协议。

## 目录结构

```
hello-agents-learn/
├── my_hello_agents/          # 自己实现的 Agent 框架包（核心）
│   ├── core/                 # LLM 客户端、消息、配置、异常、数据库配置
│   ├── agents/               # Simple / ReAct / Reflection / Plan-Solve / FunctionCall
│   ├── tools/                # 工具基类、注册表、执行链、内置工具
│   ├── memory/               # 记忆类型、存储后端、嵌入、RAG 流水线
│   ├── context/              # ContextBuilder（GSSC 上下文流水线）
│   └── protocols/            # MCP client/server、A2A、ANP
├── chapter4/                 # 四种基础范式的最小示例
├── chapter7/                 # 手写 Agent + 工具层重写 + pytest 测试
├── chapter8/                 # 记忆系统、RAG 工具、问答助手
├── chapter9/                 # 上下文工程、笔记/终端工具、代码库维护 Agent
├── chapter10/                # MCP / A2A / ANP 协议与多智能体协作
├── .env                      # 本地密钥（已在 .gitignore 中，切勿提交）
└── README.md
```

## 核心能力

- **Agent 范式**：`MySimpleAgent`、`MyReActAgent`、`MyReflectionAgent`、`MyPlanAndSolveAgent`、`FunctionCallAgent`，统一继承 `core/agent.py` 的基类。
- **LLM 客户端**：`HelloAgentsLLM` 走 OpenAI 兼容接口，支持 openai / deepseek / qwen / zhipu / modelscope / kimi / ollama / vllm，默认流式输出，provider 可自动探测。
- **工具系统**：`ToolRegistry` 统一注册与调度，内置计算器、搜索（Tavily / SerpApi）、记忆、RAG、笔记、终端命令，以及把 MCP 工具包装成本地工具的适配器。
- **记忆体系**：工作记忆、情景记忆、语义记忆、感知记忆四类，配 Qdrant（向量）、Neo4j（图）、文档存储三种后端，嵌入模块支持 API 与本地模型。
- **RAG 流水线**：MarkItDown 解析文档 → 清洗切分 → 向量化入库 → 检索增强生成。
- **上下文工程**：`ContextBuilder` 按 GSSC 流水线组织上下文，支持与 Agent 组合使用。
- **多智能体协议**：MCP 客户端与服务端、A2A 点对点协作、ANP 网络发现与负载均衡。

## 快速开始

1. 准备环境（推荐 Python 3.11+，当前开发使用 3.13）

```powershell
conda create -n hello-agents python=3.13 -y
conda activate hello-agents
```

2. 安装依赖

```powershell
pip install openai python-dotenv pydantic tavily-python serpapi dashscope `
            qdrant-client neo4j sentence-transformers markitdown fastmcp a2a-sdk `
            flask gradio pandas numpy tiktoken
```

涉及本地嵌入、语音或多模态的章节，另需 `torch transformers librosa` 等较重依赖，按需安装。

3. 配置 `.env`

复制模板再填值，至少填好 LLM 相关三项：

```powershell
Copy-Item .env.example .env
```

```ini
LLM_API_KEY=你的密钥
LLM_MODEL_ID=模型名称
LLM_BASE_URL=兼容OpenAI的服务地址
```

4. 运行示例

```powershell
$env:PYTHONPATH="."
python chapter4\simple_agent.py
python chapter7\my_main.py
python chapter10\01_TestConnect.py
```

`chapter7`、`chapter8`、`chapter9`、`chapter10` 里的大部分脚本会 `import my_hello_agents`，所以要么在项目根目录并设置 `PYTHONPATH`，要么先 `pip install -e .`（需自行补一个 `pyproject.toml`）。

5. 跑测试

```powershell
python -m pytest chapter7\test -v
```

## 环境变量

按需配置，未用到的可以留空或注释掉。

| 分组 | 变量 | 用途 |
| --- | --- | --- |
| LLM | `LLM_API_KEY` / `LLM_MODEL_ID` / `LLM_BASE_URL` | 模型调用（必需） |
| LLM | `TEMPERATURE` / `MAX_TOKENS` / `LLM_TIMEOUT` / `DEBUG` / `LOG_LEVEL` | 生成参数与日志 |
| 搜索 | `TAVILY_API_KEY` / `SERPAPI_API_KEY` | 联网搜索工具 |
| 向量库 | `QDRANT_URL` / `QDRANT_API_KEY` / `QDRANT_COLLECTION` / `QDRANT_VECTOR_SIZE` / `QDRANT_DISTANCE` | 语义记忆与 RAG 检索 |
| 图数据库 | `NEO4J_URI` / `NEO4J_USERNAME` / `NEO4J_PASSWORD` / `NEO4J_DATABASE` | 图结构记忆 |
| 嵌入 | `EMBED_MODEL_TYPE` / `EMBED_MODEL_NAME` / `EMBED_API_KEY` / `EMBED_BASE_URL` | 向量化模型 |
| GitHub | `GITHUB_PERSONAL_ACCESS_TOKEN` | GitHub MCP 与代码检索 |

Qdrant 和 Neo4j 都支持本地 Docker 部署，把地址换成 `http://localhost:6333`、`bolt://localhost:7687` 即可，无需云服务。

## 各章说明

- **chapter4**：`simple_agent.py`、`react_agent.py`、`reflection_agent.py`、`plan_solve_agent.py`，四种范式的最简可运行版本，适合先跑通再看实现。
- **chapter7**：`my_*` 系列是照着书自己重写的一版，含 `my_llm.py`、`my_calculator_tool.py`、`my_search_tool.py`、`my_advanced_search.py`；`test/` 下是配套 pytest 用例。
- **chapter8**：记忆工具基础操作、MarkItDown + RAG 流水线、综合问答助手，`memory_data/memory.db` 是 SQLite 记忆库，`learning_report_session_*.json` 为会话产出示例。
- **chapter9**：ContextBuilder 基础与 Agent 集成、笔记工具与终端工具、三天工作流演示，`codebase_maintainer.py` 是自动维护代码库并生成报告的 Agent。
- **chapter10**：MCP 连接与传输、GitHub MCP、在 Agent 中调用 MCP 工具、多智能体文档协作，以及 A2A（`09_*`、`10_*`）和 ANP（`11_*` 到 `13_*`）的初始化、任务分发与负载均衡；`14_*` 是一个完整的天气 MCP 服务 + Agent 样例。

## 注意事项

- `.env` 里放的是真实密钥，已在 `.gitignore` 中排除，提交前请再确认一次。
- A2A / ANP 的部分示例会启动本地服务并互相调用，建议先开服务端再跑客户端。
- 使用云端 Qdrant / Neo4j 时注意免费额度，`memory_data/` 与各 `*_notes/` 目录是运行产物，可随时清理重建。