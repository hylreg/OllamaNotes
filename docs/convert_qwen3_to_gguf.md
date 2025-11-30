# Qwen3 模型转换为 GGUF 格式指南

由于 Qwen3 架构不在 Ollama 支持的 Safetensors 架构列表中，需要将模型转换为 GGUF 格式才能使用。

## 方法 1: 使用 llama.cpp 转换（推荐）

### 1. 准备 llama.cpp

```bash
# 克隆 llama.cpp 仓库
git clone https://github.com/ggerganov/llama.cpp.git
cd llama.cpp

# 创建虚拟环境
python -m venv .venv
source .venv/bin/activate  # macOS/Linux
# 或 .venv\Scripts\activate  # Windows

# 安装转换依赖
pip install -r requirements/requirements-convert-hf-to-gguf.txt
```

### 2. 转换模型

```bash
# 转换 Qwen3 模型为 GGUF 格式（全精度）
python3 convert_hf_to_gguf.py \
    /Users/admin/Documents/LLaMA-Factory/Qwen3-0.6B-Thinking \
    --outfile /Users/admin/Documents/LLaMA-Factory/Qwen3-0.6B-Thinking-gguf/ \
    --outtype f32

# 或转换为量化版本（推荐，节省空间和内存）
python3 convert_hf_to_gguf.py \
    /Users/admin/Documents/LLaMA-Factory/Qwen3-0.6B-Thinking \
    --outfile /Users/admin/Documents/LLaMA-Factory/Qwen3-0.6B-Thinking-gguf/ \
    --outtype q4_0
```

**量化选项说明：**
- `f32`: 全精度（最大文件大小，最高质量）
- `q4_0`: 4位量化（推荐，平衡质量和大小）
- `q5_0`: 5位量化（更好的质量，稍大的文件）
- `q8_0`: 8位量化（接近全精度，文件较大）

### 3. 检查转换后的文件

转换完成后，检查输出目录中的 GGUF 文件名：

```bash
ls -lh /Users/admin/Documents/LLaMA-Factory/Qwen3-0.6B-Thinking-gguf/
```

通常文件名会根据模型名称自动生成，例如：`qwen3-0.6b-thinking-f32.gguf` 或类似名称。

### 4. 创建新的 Modelfile

根据实际生成的 GGUF 文件名，创建新的 Modelfile：

```dockerfile
# 指向转换后的 GGUF 文件（使用绝对路径，替换为实际文件名）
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
PARAMETER temperature 0.7
```

将 Modelfile 保存到转换后的目录（**注意：替换为实际的 GGUF 文件名**）：
```bash
# 先查看生成的文件名
ls /Users/admin/Documents/LLaMA-Factory/Qwen3-0.6B-Thinking-gguf/*.gguf

# 保存 Modelfile（替换下面的文件名为实际生成的文件名）
cat > /Users/admin/Documents/LLaMA-Factory/Qwen3-0.6B-Thinking-gguf/Modelfile << 'EOF'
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
PARAMETER temperature 0.7
EOF
```

### 5. 创建 Ollama 模型

```bash
ollama create My-Qwen3-0.6B-Thinking -f /Users/admin/Documents/LLaMA-Factory/Qwen3-0.6B-Thinking-gguf/Modelfile
```

### 6. 验证模型

```bash
# 查看模型信息
ollama show My-Qwen3-0.6B-Thinking

# 测试模型
ollama run My-Qwen3-0.6B-Thinking
```

## 方法 2: 使用其他转换工具

如果 llama.cpp 不支持 Qwen3，可以尝试：

### 使用 unsloth 或其他转换工具

```bash
# 安装 unsloth（如果支持 Qwen3）
pip install unsloth[colab-new] xformers

# 使用 unsloth 转换（如果支持）
# 具体命令请参考 unsloth 文档
```

## 注意事项

1. **文件大小**: 量化版本（q4_0）通常比全精度版本小 4-5 倍
2. **质量**: 量化会略微降低模型质量，但对于大多数用例影响不大
3. **内存**: 量化版本需要更少的内存和显存
4. **路径**: 确保使用绝对路径，避免路径问题

## 故障排除

### 如果转换脚本不存在

检查 llama.cpp 版本，可能需要更新：
```bash
cd llama.cpp
git pull
```

### 如果转换失败

1. 检查模型目录是否完整（需要 `config.json`, `model.safetensors` 等文件）
2. 确认 Python 环境和依赖已正确安装
3. 查看错误信息，可能需要安装额外的依赖

### 如果 GGUF 文件无法加载

1. 确认文件路径正确
2. 检查文件权限
3. 尝试使用不同的量化格式

