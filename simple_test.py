print("Hello, this is a test!")
print("Testing Chinese characters: 你好世界")
print("Testing file structure...")

import os
files = ['web_knowledge_crawler.py', 'config.json', 'requirements.txt', 'README.md']
for file in files:
    if os.path.exists(file):
        print(f"✓ {file} exists")
    else:
        print(f"✗ {file} missing")

print("Test completed!")




