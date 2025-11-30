# LLaMA-Factory 微调模型部署到 Ollama 指南

本文档详细介绍如何将使用 LLaMA-Factory 微调后的模型部署到 Ollama，以便本地使用和服务化。

## 目录

- [前置准备](#前置准备)
- [模型格式转换](#模型格式转换)
- [创建 Modelfile](#创建-modelfile)
- [部署模型到 Ollama](#部署模型到-ollama)
- [验证和使用](#验证和使用)
- [常见问题](#常见问题)

---

## 前置准备

### 1. 安装 Ollama

从 [Ollama 官方网站](https://ollama.com/) 下载并安装适合您操作系统的版本。

**macOS:**
```bash
brew install ollama
```

**Linux:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

**Windows:**
从官网下载安装包并按照指示安装。

### 2. 配置环境变量（可选）

设置自定义模型存储路径：

```bash
# macOS/Linux
export OLLAMA_MODELS=/path/to/your/models

# Windows (PowerShell)
$env:OLLAMA_MODELS="E:\AI\ollama_models"
```

### 3. 拉取基础模型（如需要）

如果您的微调是基于某个基础模型的 LoRA，需要先拉取基础模型：

```bash
ollama pull qwen2.5:7b
# 或其他基础模型，如：
# ollama pull llama3:8b
# ollama pull mistral:7b
```

### 4. 准备转换工具

如果模型需要转换格式，需要准备 `llama.cpp`：

```bash
git clone https://github.com/ggerganov/llama.cpp.git
cd llama.cpp

# 创建虚拟环境
python -m venv .venv
source .venv/bin/activate  # macOS/Linux
# 或 .venv\Scripts\activate  # Windows

# 安装转换依赖
pip install -r requirements/requirements-convert_lora_to_gguf.txt
```

---

## 模型格式转换

### 情况 0: 直接使用 Safetensors 格式（推荐，如果架构支持）

根据 [Ollama 官方文档](https://docs.ollama.com/modelfile#build-from-a-safetensors-model)，如果您的模型架构在支持列表中，**可以直接使用 Safetensors 格式，无需转换**。

**支持的架构：**
- Llama (包括 Llama 2, Llama 3, Llama 3.1, 和 Llama 3.2)
- Mistral (包括 Mistral 1, Mistral 2, 和 Mixtral)
- Gemma (包括 Gemma 1 和 Gemma 2)
- Phi3

如果您的模型是上述架构之一，可以直接在 Modelfile 中使用：
```dockerfile
FROM /path/to/your/safetensors/model/directory
```

**注意：** 如果您的模型架构不在支持列表中（如 Qwen3、ChatGLM 等），则需要转换为 GGUF 格式（见下方情况 2）。

### 情况 1: LoRA 微调模型转换

如果使用 LLaMA-Factory 进行 LoRA 微调，需要将 LoRA 权重转换为 GGUF 格式：

```bash
cd llama.cpp

# 转换 LoRA 模型
python convert_lora_to_gguf.py \
    --base /path/to/base/model \
    /path/to/llama-factory/saves/your-model/lora/train_xxx

# 示例：
# python convert_lora_to_gguf.py \
#     --base "E:\AI\models\Qwen2.5-7B-Instruct" \
#     "E:\AI\LLaMA-Factory\saves\Qwen2.5-7B-Instruct\lora\train_xxx"
```

转换完成后，会在 LoRA 训练目录下生成 GGUF 格式的适配器文件。

### 情况 2: 全量微调模型转换

对于全量微调的模型，需要将整个模型转换为 GGUF 格式：

```bash
# 使用 llama.cpp 的转换脚本
python convert.py \
    /path/to/your/finetuned/model \
    --outtype f32 \
    --outdir /path/to/output

# 或使用量化版本
python convert.py \
    /path/to/your/finetuned/model \
    --outtype q4_0 \
    --outdir /path/to/output
```

### 情况 3: 已为 GGUF 格式

如果您的模型已经是 GGUF 格式（例如从 HuggingFace 下载的），可以直接使用。

---

## 创建 Modelfile

Modelfile 是 Ollama 的模型配置文件。创建一个 `Modelfile` 文件来定义您的模型。

### 基本 Modelfile 模板

```dockerfile
# 指定基础模型（如果使用 LoRA，这里指向基础模型）
FROM qwen2.5:7b

# 设置温度参数（控制输出的随机性）
PARAMETER temperature 0.7

# 设置最大输出令牌数
PARAMETER num_predict 512

# 设置停止词
PARAMETER stop "<|start_header_id|>"
PARAMETER stop "<|end_header_id|>"
PARAMETER stop "<|eot_id|>"
PARAMETER stop "<|reserved_special_token|>"

# 设置系统提示词
SYSTEM You are a helpful assistant fine-tuned with LLaMA-Factory.

# 设置对话模板（根据模型类型调整）
TEMPLATE """{{ if .System }}<|start_header_id|>system<|end_header_id|>
{{ .System }}<|eot_id|>{{ end }}{{ if .Prompt }}<|start_header_id|>user<|end_header_id|>
{{ .Prompt }}<|eot_id|>{{ end }}<|start_header_id|>assistant<|end_header_id|>
{{ .Response }}<|eot_id|>
"""
```

### 使用 LoRA 适配器的 Modelfile

如果使用 LoRA 微调：

```dockerfile
# 基础模型
FROM qwen2.5:7b

# LoRA 适配器路径
ADAPTER /path/to/your/ggml-adapter-model.bin

# 其他参数
PARAMETER temperature 0.7
PARAMETER num_predict 512

SYSTEM You are a helpful assistant fine-tuned with LLaMA-Factory.
```

### 使用 Safetensors 模型的 Modelfile

根据 [Ollama 官方文档](https://docs.ollama.com/modelfile#build-from-a-safetensors-model)，Ollama 支持直接从 Safetensors 格式的模型目录构建（无需转换）：

```dockerfile
# 直接指定包含 Safetensors 文件的模型目录
FROM /path/to/your/model/directory

PARAMETER temperature 0.7
PARAMETER num_predict 512

SYSTEM You are a helpful assistant fine-tuned with LLaMA-Factory.
```

**支持的架构：**
- Llama (包括 Llama 2, Llama 3, Llama 3.1, 和 Llama 3.2)
- Mistral (包括 Mistral 1, Mistral 2, 和 Mixtral)
- Gemma (包括 Gemma 1 和 Gemma 2)
- Phi3

**注意：** 如果您的模型架构不在上述支持列表中（如 Qwen3），则需要转换为 GGUF 格式。

### 使用完整 GGUF 模型的 Modelfile

如果使用完整的 GGUF 模型文件（或架构不支持 Safetensors 的情况）：

```dockerfile
# 直接指定 GGUF 模型文件（使用绝对路径）
FROM /path/to/your/model.gguf

PARAMETER temperature 0.7
PARAMETER num_predict 512

SYSTEM You are a helpful assistant fine-tuned with LLaMA-Factory.
```

### 常见模型的模板示例

**Qwen 系列:**
```dockerfile
FROM qwen2.5:7b

TEMPLATE """<|im_start|>system
{{ .System }}<|im_end|>
<|im_start|>user
{{ .Prompt }}<|im_end|>
<|im_start|>assistant
{{ .Response }}<|im_end|>
"""

PARAMETER stop "<|im_start|>"
PARAMETER stop "<|im_end|>"
```

**Llama 系列:**
```dockerfile
FROM llama3:8b

TEMPLATE """{{ if .System }}<|start_header_id|>system<|end_header_id|>
{{ .System }}<|eot_id|>{{ end }}{{ if .Prompt }}<|start_header_id|>user<|end_header_id|>
{{ .Prompt }}<|eot_id|>{{ end }}<|start_header_id|>assistant<|end_header_id|>
{{ .Response }}<|eot_id|>
"""

PARAMETER stop "<|start_header_id|>"
PARAMETER stop "<|end_header_id|>"
PARAMETER stop "<|eot_id|>"
```

---

## 部署模型到 Ollama

### 1. 创建模型

使用 `ollama create` 命令创建模型：

```bash
ollama create your-model-name -f Modelfile

# 示例：
# ollama create my-custom-model -f Modelfile
```

### 2. 查看模型信息

验证模型是否创建成功：

```bash
ollama show your-model-name
```

### 3. 查看所有模型

列出所有已安装的模型：

```bash
ollama list
```

---

## 验证和使用

### 1. 命令行测试

使用交互式命令行测试模型：

```bash
ollama run your-model-name

# 在交互模式下输入问题测试
```

### 2. Python API 调用

```python
from ollama import chat

response = chat(model='your-model-name', messages=[
    {
        'role': 'user',
        'content': '你好，请介绍一下你自己',
    },
])

print(response['message']['content'])
```

### 3. 流式调用

```python
from ollama import chat

stream = chat(
    model='your-model-name',
    messages=[
        {'role': 'user', 'content': '写一首关于春天的诗'}
    ],
    stream=True,
)

for chunk in stream:
    if chunk['message']['content']:
        print(chunk['message']['content'], end='', flush=True)
```

### 4. HTTP API 调用

**流式请求:**
```bash
curl http://localhost:11434/api/generate -d '{
    "model": "your-model-name",
    "prompt": "你好",
    "stream": true
}'
```

**非流式请求:**
```bash
curl http://localhost:11434/api/generate -d '{
    "model": "your-model-name",
    "prompt": "你好",
    "stream": false
}'
```

**Chat API:**
```bash
curl http://localhost:11434/api/chat -d '{
    "model": "your-model-name",
    "messages": [
        {
            "role": "user",
            "content": "你好"
        }
    ]
}'
```

---

## 常见问题

### Q1: 如何更新模型？

如果修改了 Modelfile 或模型文件，可以重新创建模型：

```bash
ollama create your-model-name -f Modelfile --force
```

### Q2: 如何删除模型？

```bash
ollama rm your-model-name
```

### Q3: 模型路径问题

如果模型文件较大，确保：
- 有足够的磁盘空间
- 路径权限正确
- 使用绝对路径而不是相对路径

### Q4: LoRA 适配器加载失败

- 检查 ADAPTER 路径是否正确
- 确认适配器文件格式为 GGUF
- 确保基础模型已正确安装

### Q5: 模板格式不匹配

不同模型使用不同的对话模板，参考模型原始文档或使用 `ollama show` 查看基础模型的模板格式。

### Q6: 性能优化

- 使用量化模型（q4_0, q5_0, q8_0 等）减少内存占用
- 根据硬件调整 `num_gpu` 和 `num_thread` 参数
- 考虑使用更小的模型尺寸

### Q7: 内存不足

如果遇到内存不足：
- 使用量化版本的模型
- 减少 `num_predict` 参数
- 关闭其他占用内存的程序

### Q8: 错误 "unsupported architecture"

如果遇到 `Error: unsupported architecture "XXXForCausalLM"` 错误，可能的原因：

**情况 1：模型架构不在支持列表中**

虽然 Ollama 支持直接从 Safetensors 格式构建（参考[官方文档](https://docs.ollama.com/modelfile#build-from-a-safetensors-model)），但仅支持以下架构：
- Llama (包括 Llama 2, Llama 3, Llama 3.1, 和 Llama 3.2)
- Mistral (包括 Mistral 1, Mistral 2, 和 Mixtral)
- Gemma (包括 Gemma 1 和 Gemma 2)
- Phi3

如果您的模型是 Qwen3、ChatGLM 等其他架构，则需要转换为 GGUF 格式。

**详细转换指南：** 请参考 [Qwen3 模型转换为 GGUF 格式指南](./convert_qwen3_to_gguf.md)

**情况 2：需要转换为 GGUF 格式**

对于不支持的架构，需要将模型转换为 GGUF 格式：

1. **将 HuggingFace 模型转换为 GGUF 格式：**

```bash
# 使用 llama.cpp 的转换工具
cd llama.cpp

# 安装转换依赖
pip install -r requirements/requirements-convert-hf-to-gguf.txt

# 转换模型（全精度）
python3 convert_hf_to_gguf.py \
    /Users/admin/Documents/LLaMA-Factory/Qwen3-0.6B-Thinking \
    --outfile /Users/admin/Documents/LLaMA-Factory/Qwen3-0.6B-Thinking-gguf/ \
    --outtype f32

# 或转换为量化版本（推荐，节省空间）
python3 convert_hf_to_gguf.py \
    /Users/admin/Documents/LLaMA-Factory/Qwen3-0.6B-Thinking \
    --outfile /Users/admin/Documents/LLaMA-Factory/Qwen3-0.6B-Thinking-gguf/ \
    --outtype q4_0
```

2. **检查转换后的文件并修改 Modelfile：**

首先检查生成的 GGUF 文件名：
```bash
ls -lh /Users/admin/Documents/LLaMA-Factory/Qwen3-0.6B-Thinking-gguf/*.gguf
```

然后修改 Modelfile 指向实际的 GGUF 文件（使用绝对路径，替换为实际文件名）：
```dockerfile
# 指向转换后的 GGUF 文件（使用绝对路径，文件名根据实际生成的文件名调整）
FROM /Users/admin/Documents/LLaMA-Factory/Qwen3-0.6B-Thinking-gguf/qwen3-0.6b-thinking-f32.gguf

TEMPLATE """{{ if .System }}<|im_start|>system
{{ .System }}<|im_end|>
{{ end }}{{ range .Messages }}{{ if eq .Role "user" }}<|im_start|>user
{{ .Content }}<|im_end|>
<|im_start|>assistant
{{ else if eq .Role "assistant" }}{{ .Content }}<|im_end|>
{{ end }}{{ end }}"""

PARAMETER stop "<|im_end|>"
PARAMETER num_ctx 4096
```

3. **重新创建模型：**

```bash
ollama create My-Qwen3-0.6B-Thinking -f /Users/admin/Documents/LLaMA-Factory/Qwen3-0.6B-Thinking-gguf/Modelfile
```

**对于支持的架构（Llama、Mistral、Gemma、Phi3）：**

如果您的模型架构在支持列表中，可以直接使用 Safetensors 目录：

```dockerfile
# 直接使用 Safetensors 模型目录（使用绝对路径）
FROM /path/to/your/safetensors/model/directory

PARAMETER temperature 0.7
PARAMETER num_predict 512
```

**注意：** 
- 如果模型目录中包含多个 GGUF 文件（如不同量化版本），需要明确指定文件名
- 使用绝对路径而不是相对路径，避免路径问题

---

## 完整示例工作流

### 示例：部署 Qwen2.5 LoRA 微调模型

```bash
# 1. 拉取基础模型
ollama pull qwen2.5:7b

# 2. 转换 LoRA 模型（假设已使用 LLaMA-Factory 训练）
cd llama.cpp
python convert_lora_to_gguf.py \
    --base ~/.ollama/models/manifests/registry.ollama.ai/library/qwen2.5:7b \
    ~/LLaMA-Factory/saves/qwen2.5-7b/lora/train_xxx

# 3. 创建 Modelfile
cat > Modelfile << EOF
FROM qwen2.5:7b
ADAPTER ~/LLaMA-Factory/saves/qwen2.5-7b/lora/train_xxx/ggml-adapter-model.bin
PARAMETER temperature 0.7
SYSTEM You are a helpful assistant fine-tuned for specific tasks.
TEMPLATE """<|im_start|>system
{{ .System }}<|im_end|>
<|im_start|>user
{{ .Prompt }}<|im_end|>
<|im_start|>assistant
{{ .Response }}<|im_end|>
"""
EOF

# 4. 创建模型
ollama create my-qwen-finetuned -f Modelfile

# 5. 测试
ollama run my-qwen-finetuned
```

---

## 参考资源

- [Ollama 官方文档](https://github.com/ollama/ollama)
- [LLaMA-Factory 文档](https://github.com/hiyouga/LLaMA-Factory)
- [llama.cpp 仓库](https://github.com/ggerganov/llama.cpp)
- [Modelfile 参考](https://github.com/ollama/ollama/blob/main/docs/modelfile.md)

---

## 总结

通过以上步骤，您可以成功将 LLaMA-Factory 微调的模型部署到 Ollama，享受本地化部署的便利和隐私保护。如果在部署过程中遇到问题，请参考常见问题部分或查阅相关文档。

**提示：** 根据您的具体模型类型和微调方式，步骤可能会有所不同。建议先使用小模型进行测试，确认流程无误后再部署大模型。

