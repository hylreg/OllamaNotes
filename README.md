# OllamaNotes

Ollama Python SDK 使用示例和笔记项目。

## 项目结构

```
OllamaNotes/
├── examples/              # Ollama 使用示例代码
│   ├── cloud.py          # 云端模型使用示例
│   ├── cloud_api_access.py  # 云端 API 访问示例（需要 API Key）
│   ├── embeddings.py     # 嵌入向量示例
│   ├── streaming.py      # 流式响应示例
│   ├── thinking.py       # 思考模式示例
│   └── vision.py         # 视觉模型示例
├── docs/                 # 文档目录
│   └── LLaMA-Factory_to_Ollama.md
├── main.py               # 基础聊天示例
├── pyproject.toml        # 项目配置文件
└── README.md             # 项目说明文档
```

## 使用说明

### 基础聊天
```bash
python main.py
```

### 运行示例
```bash
# 流式响应
python examples/streaming.py

# 视觉模型
python examples/vision.py

# 嵌入向量
python examples/embeddings.py

# 思考模式
python examples/thinking.py

# 云端模型（需要配置）
python examples/cloud.py

# 云端 API 访问（需要设置 OLLAMA_API_KEY 环境变量）
python examples/cloud_api_access.py
```

## 环境要求

- Python >= 3.10
- ollama Python SDK

## 安装依赖

```bash
pip install ollama
```

