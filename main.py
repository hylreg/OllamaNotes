from ollama import chat

response = chat(model='qwen3:0.6B', messages=[
  {
    'role': 'user',
    'content': '你是一个数学老师，请帮我解答一道数学题：17 × 23 = ?',
  },
])
# 访问响应内容
print(response['message']['content'])