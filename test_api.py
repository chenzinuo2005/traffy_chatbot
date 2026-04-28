import os
from dotenv import load_dotenv
load_dotenv('.env')

from openai import OpenAI

client = OpenAI(
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    base_url=os.getenv('DASHSCOPE_BASE_URL')
)

# Test 1: Simple text
print("=== Test 1: Simple text ===")
response = client.chat.completions.create(
    model='qwen3.6-plus',
    messages=[{'role': 'user', 'content': 'hello'}]
)
print(f"Result: {response.choices[0].message.content[:50] if response.choices[0].message.content else 'empty'}")

# Test 2: Structured content (LangChain style)
print("\n=== Test 2: Structured content (no image) ===")
response = client.chat.completions.create(
    model='qwen3.6-plus',
    messages=[{
        'role': 'user',
        'content': [
            {'type': 'text', 'text': 'hello'}
        ]
    }]
)
print(f"Result: {response.choices[0].message.content[:50] if response.choices[0].message.content else 'empty'}")

# Test 3: With image URL (simulate what LangChain sends)
print("\n=== Test 3: With image URL ===")
response = client.chat.completions.create(
    model='qwen3.6-plus',
    messages=[{
        'role': 'user',
        'content': [
            {'type': 'image_url', 'image_url': {'url': 'https://example.com/test.jpg'}},
            {'type': 'text', 'text': 'describe this image'}
        ]
    }]
)
print(f"Result: {response.choices[0].message.content[:50] if response.choices[0].message.content else 'empty'}")