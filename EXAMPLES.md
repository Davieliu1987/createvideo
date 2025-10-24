# VidLang Studio - 使用示例

本文档提供了详细的使用示例，帮助你快速掌握各种场景的使用方法。

## 目录

1. [基础示例](#基础示例)
2. [高级场景](#高级场景)
3. [API调用示例](#api调用示例)
4. [批量处理](#批量处理)

---

## 基础示例

### 示例 1: 日常问候对话（纯文本模式）

**场景**: 创建一个简单的日常英语问候对话视频

#### 步骤：

1. **创建角色**
```json
{
  "name": "Teacher Emma",
  "description": "A friendly female English teacher",
  "default_prompt": "A young female English teacher with a warm smile, wearing a blue blouse, standing in front of a classroom"
}
```

2. **创建场景**
```json
{
  "name": "Modern Classroom",
  "description": "A bright and modern classroom",
  "default_prompt": "A modern classroom with white walls, wooden desks, a whiteboard, and large windows with natural sunlight"
}
```

3. **创建项目**
- 标题: `Daily Greetings - Part 1`
- 主题: `greetings`
- 对话脚本:
```
Teacher: Good morning, everyone! How are you today?
Students: Good morning, Teacher Emma! We're fine, thank you!
Teacher: That's wonderful! Let's start with some basic greetings.
Teacher: When you meet someone in the morning, you say "Good morning."
Teacher: What do you say in the afternoon?
Students: Good afternoon!
Teacher: Excellent! And in the evening?
Students: Good evening!
Teacher: Perfect! Now let's practice together.
```

- 知识点:
```
- Good morning: 用于早晨打招呼
- Good afternoon: 用于下午打招呼
- Good evening: 用于晚上打招呼
- How are you?: 询问对方近况
- I'm fine, thank you: 标准回答
```

- 生成模式: **纯文本**

#### 预期结果：
生成一个5-10秒的视频，展示Emma老师在教室中讲解问候语的场景。

---

### 示例 2: 情景对话（基于视觉参考）

**场景**: 创建一个餐厅点餐对话，使用特定的角色表情

#### 步骤：

1. **准备参考图片**
   - 找一张服务员微笑的照片
   - 保存为 `waiter_smiling.jpg`

2. **创建项目**
- 标题: `Restaurant Ordering`
- 对话脚本:
```
Waiter: Good evening! Welcome to our restaurant. May I take your order?
Customer: Yes, please. I'd like a hamburger and a cola.
Waiter: Sure! Would you like fries with that?
Customer: Yes, please. Large fries.
Waiter: Great! Anything else?
Customer: No, that's all. Thank you.
Waiter: You're welcome! Your order will be ready in 10 minutes.
```

- 生成模式: **基于视觉参考**
- 上传参考图: `waiter_smiling.jpg`

#### 预期结果：
生成的视频中服务员的表情和姿态会与参考图保持一致。

---

### 示例 3: 语法讲解（多角色）

**场景**: 创建一个关于现在进行时的语法讲解视频

#### 资产准备：

**角色1: Teacher David**
```json
{
  "name": "Teacher David",
  "description": "Male English teacher, 30s",
  "default_prompt": "A professional male English teacher in his 30s, wearing glasses and a white shirt, standing confidently"
}
```

**角色2: Student Lily**
```json
{
  "name": "Student Lily",
  "description": "Young female student",
  "default_prompt": "A curious young female student with long hair, wearing a school uniform, sitting at a desk"
}
```

#### 项目内容：

- 标题: `Grammar Lesson: Present Continuous`
- 对话脚本:
```
Teacher: Today we're learning the Present Continuous tense.
Teacher: We use it to describe actions happening right now.
Teacher: The structure is: Subject + am/is/are + verb-ing
Student: Can you give me an example?
Teacher: Of course! "I am teaching English right now."
Teacher: "You are learning grammar."
Student: I understand! So "She is reading a book" is correct?
Teacher: Exactly! You've got it.
Student: What about negative sentences?
Teacher: Good question! We add "not" after am/is/are.
Teacher: For example: "He is not playing games."
Student: Thank you! This is very clear.
```

- 知识点:
```
Structure: Subject + am/is/are + verb-ing
Examples:
  - I am studying
  - She is working
  - They are playing

Negative: Subject + am/is/are + not + verb-ing
Questions: Am/Is/Are + subject + verb-ing?
```

---

## 高级场景

### 示例 4: 系列课程（批量创建）

**场景**: 创建一个包含10个单元的英语课程系列

#### 课程主题列表：
1. Greetings and Introductions
2. Numbers and Counting
3. Colors and Shapes
4. Family Members
5. Daily Routines
6. Food and Drinks
7. Weather and Seasons
8. Shopping and Money
9. Transportation
10. Hobbies and Interests

#### 批量创建脚本（Python）：

```python
import requests

API_BASE = "http://localhost:8000/api"

topics = [
    "greetings", "numbers", "colors", "family",
    "routines", "food", "weather", "shopping",
    "transportation", "hobbies"
]

for i, topic in enumerate(topics, 1):
    # 1. 生成脚本
    script_response = requests.post(
        f"{API_BASE}/projects/generate-script",
        json={"topic_keyword": topic}
    )
    script_data = script_response.json()
    
    # 2. 创建项目
    project_data = {
        "title": f"Lesson {i}: {topic.title()}",
        "topic_keyword": topic,
        "dialogue_script": script_data["dialogue_script"],
        "knowledge_points": script_data["knowledge_points"],
        "character_id": 1,  # Teacher Emma
        "scene_id": 1,  # Classroom
        "generation_mode": "text_only"
    }
    
    project_response = requests.post(
        f"{API_BASE}/projects",
        json=project_data
    )
    project = project_response.json()
    
    # 3. 提交生成任务
    task_response = requests.post(
        f"{API_BASE}/tasks/submit",
        json={"project_id": project["id"]}
    )
    
    print(f"✅ Lesson {i} submitted: Task ID {task_response.json()['task_id']}")
```

---

### 示例 5: A/B测试（不同视觉风格）

**场景**: 为同一脚本生成不同视觉风格的视频

#### 方案A: 卡通风格
```python
project_cartoon = {
    "title": "Greetings - Cartoon Style",
    "dialogue_script": "...",
    "generation_mode": "based_on_visual",
    "base_visual_asset_url": "./references/cartoon_teacher.png"
}
```

#### 方案B: 真实风格
```python
project_realistic = {
    "title": "Greetings - Realistic Style",
    "dialogue_script": "...",  # 相同脚本
    "generation_mode": "based_on_visual",
    "base_visual_asset_url": "./references/real_teacher.jpg"
}
```

---

## API调用示例

### 使用cURL

#### 创建角色
```bash
curl -X POST "http://localhost:8000/api/assets/characters" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Teacher John",
    "description": "Male teacher",
    "default_prompt": "A friendly male teacher"
  }'
```

#### 上传参考图
```bash
curl -X POST "http://localhost:8000/api/assets/characters/1/upload-image" \
  -F "file=@/path/to/image.jpg"
```

#### 创建项目
```bash
curl -X POST "http://localhost:8000/api/projects" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Project",
    "dialogue_script": "Hello, world!",
    "character_id": 1,
    "generation_mode": "text_only"
  }'
```

#### 提交任务
```bash
curl -X POST "http://localhost:8000/api/tasks/submit" \
  -H "Content-Type: application/json" \
  -d '{"project_id": 1}'
```

#### 查询任务状态
```bash
curl "http://localhost:8000/api/tasks/1"
```

#### 下载视频
```bash
curl "http://localhost:8000/api/tasks/1/download" -o video.mp4
```

---

### 使用Python Requests

```python
import requests
import time

API_BASE = "http://localhost:8000/api"

# 1. 创建角色
character = requests.post(f"{API_BASE}/assets/characters", json={
    "name": "AI Teacher",
    "description": "An AI-powered English teacher",
    "default_prompt": "A futuristic AI teacher with holographic display"
}).json()

print(f"✅ Character created: ID {character['id']}")

# 2. 生成脚本
script = requests.post(f"{API_BASE}/projects/generate-script", json={
    "topic_keyword": "artificial intelligence"
}).json()

print(f"✅ Script generated:\n{script['dialogue_script'][:100]}...")

# 3. 创建项目
project = requests.post(f"{API_BASE}/projects", json={
    "title": "AI in Education",
    "topic_keyword": "AI",
    "dialogue_script": script["dialogue_script"],
    "knowledge_points": script["knowledge_points"],
    "character_id": character["id"],
    "generation_mode": "text_only"
}).json()

print(f"✅ Project created: ID {project['id']}")

# 4. 提交任务
task = requests.post(f"{API_BASE}/tasks/submit", json={
    "project_id": project["id"]
}).json()

print(f"✅ Task submitted: ID {task['task_id']}")

# 5. 轮询任务状态
while True:
    status = requests.get(f"{API_BASE}/tasks/{task['task_id']}").json()
    print(f"⏳ Status: {status['status']} - Progress: {status['progress']}%")
    
    if status['status'] == 'completed':
        print(f"✅ Video ready: {status['output_video_url']}")
        
        # 下载视频
        video_response = requests.get(f"{API_BASE}/tasks/{task['task_id']}/download")
        with open("output.mp4", "wb") as f:
            f.write(video_response.content)
        print("✅ Video downloaded: output.mp4")
        break
        
    elif status['status'] == 'failed':
        print(f"❌ Task failed: {status['error_message']}")
        break
    
    time.sleep(10)
```

---

## 批量处理

### 示例 6: 词汇表视频生成器

```python
import requests
import csv

API_BASE = "http://localhost:8000/api"

# 读取词汇表
vocabulary = [
    {"word": "apple", "definition": "A round fruit with red or green skin"},
    {"word": "banana", "definition": "A long curved fruit with yellow skin"},
    {"word": "cat", "definition": "A small furry animal often kept as a pet"},
    {"word": "dog", "definition": "A common pet animal that barks"},
    {"word": "elephant", "definition": "A very large animal with a trunk"}
]

# 为每个单词生成视频
for item in vocabulary:
    word = item["word"]
    definition = item["definition"]
    
    # 构建对话脚本
    script = f"""
Teacher: Today's word is "{word}".
Teacher: {definition}
Teacher: Can you repeat after me? {word.upper()}.
Student: {word.upper()}!
Teacher: Great! Let's see it in a sentence.
Teacher: "I see a {word}."
Student: "I see a {word}."
Teacher: Excellent pronunciation!
"""
    
    # 创建项目
    project = requests.post(f"{API_BASE}/projects", json={
        "title": f"Vocabulary: {word.title()}",
        "topic_keyword": word,
        "dialogue_script": script,
        "knowledge_points": f"Word: {word}\nDefinition: {definition}",
        "character_id": 1,
        "generation_mode": "text_only"
    }).json()
    
    # 提交任务
    task = requests.post(f"{API_BASE}/tasks/submit", json={
        "project_id": project["id"]
    }).json()
    
    print(f"✅ {word}: Task {task['task_id']} submitted")

print(f"📊 Total: {len(vocabulary)} videos queued")
```

---

### 示例 7: 定时任务（每日一词）

```python
import requests
import schedule
import time
from datetime import datetime

API_BASE = "http://localhost:8000/api"

def generate_daily_word():
    """每日生成一个单词视频"""
    
    # 从词库获取今日单词（这里简化为随机）
    today_word = get_word_of_the_day()
    
    print(f"📅 {datetime.now().strftime('%Y-%m-%d')}: Generating video for '{today_word['word']}'")
    
    # 生成脚本
    script = requests.post(f"{API_BASE}/projects/generate-script", json={
        "topic_keyword": today_word["word"]
    }).json()
    
    # 创建并提交
    project = requests.post(f"{API_BASE}/projects", json={
        "title": f"Word of the Day: {today_word['word'].title()}",
        "dialogue_script": script["dialogue_script"],
        "character_id": 1,
        "generation_mode": "text_only"
    }).json()
    
    task = requests.post(f"{API_BASE}/tasks/submit", json={
        "project_id": project["id"]
    }).json()
    
    print(f"✅ Daily word video submitted: Task {task['task_id']}")

# 每天上午9点执行
schedule.every().day.at("09:00").do(generate_daily_word)

print("🕐 Daily word generator started...")
while True:
    schedule.run_pending()
    time.sleep(60)
```

---

## 最佳实践

### 1. Prompt优化技巧

**好的Prompt示例**:
```
A friendly female English teacher in her 30s, wearing a blue blouse, 
standing in a modern classroom with a warm smile, gesturing towards 
a whiteboard, natural lighting from windows, professional and clear
```

**不好的Prompt**:
```
teacher
```

### 2. 视觉参考选择

- ✅ 使用高质量图片（至少1080p）
- ✅ 清晰的主体焦点
- ✅ 良好的光线
- ❌ 避免模糊或低分辨率图片
- ❌ 避免复杂背景

### 3. 脚本编写建议

- 对话要自然流畅
- 句子长度适中
- 包含适当的停顿标记
- 突出重点知识点

### 4. 批量处理注意事项

- 控制并发任务数量（建议不超过10个同时处理）
- 监控存储空间
- 定期清理完成的任务

---

## 故障排查示例

### 检查任务失败原因

```python
import requests

API_BASE = "http://localhost:8000/api"

# 获取所有失败的任务
tasks = requests.get(f"{API_BASE}/tasks?status_filter=failed").json()

for task in tasks:
    print(f"❌ Task {task['id']} (Project {task['project_id']})")
    print(f"   Error: {task['error_message']}")
    print(f"   Created: {task['created_at']}")
    print()
```

---

**更多示例和最佳实践持续更新中...** 🚀

