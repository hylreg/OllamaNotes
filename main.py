from ollama import chat

response = chat(model='qwen3:0.6B', messages=[
  {
    'role': 'user',
    'content': 'Why is the sky blue?',
  },
])
# 访问响应内容
print(response['message']['content'])
