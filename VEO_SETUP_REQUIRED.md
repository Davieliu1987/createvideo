# Google Veo 设置要求

## 🔍 发现的问题

### ✅ 已成功完成
- 代理配置正确（端口4780）
- Google API连接成功
- 找到66个可用模型
- 找到7个Veo模型（包括Veo 3.1）

### ⚠️ 需要解决
Google Veo模型提示：
```
Access to this model requires billing to be enabled on the associated Google Cloud project
```

## 📋 Veo模型要求

###  1. 启用计费账户

Google Veo **不是免费服务**，需要：
- Google Cloud项目
- 启用计费（绑定信用卡）
- 启用Vertex AI API

### 2. 使用Vertex AI（而非Generative AI Studio）

Veo模型位于Vertex AI平台，需要：
- 不同的API端点
- 不同的SDK配置
- 项目ID和区域设置

---

## 🚀 解决方案（3选1）

### 方案1: 启用Veo计费账户（推荐但需付费）

#### 步骤
1. 访问 https://console.cloud.google.com
2. 创建或选择项目
3. 启用计费（绑定信用卡）
4. 启用Vertex AI API
5. 在IAM中设置API权限
6. 获取新的凭证或服务账号密钥

#### 费用
- Veo 2.0: 约$0.10-0.20/秒视频
- Veo 3.0/3.1: 价格可能更高
- 需要查看最新定价

---

### 方案2: 使用免费的Imagen 3视频模型（推荐）

Google可能有其他免费或试用的视频生成模型。

让我查询：

```python
import google.generativeai as genai
genai.configure(api_key="你的Key")

for m in genai.list_models():
    if 'video' in m.name.lower() or 'imagen' in m.name.lower():
        if 'generateContent' in m.supported_generation_methods:
            print(f"可用: {m.name}")
```

---

### 方案3: 继续使用Mock模式（免费）

#### 优点
- ✅ 完全免费
- ✅ 不需要计费账户
- ✅ 可以测试完整工作流
- ✅ 生成真实的MP4文件（1.9MB）

#### 缺点
- ❌ 视频内容是测试图案
- ❌ 不是根据prompt生成

#### 适用场景
- 开发和测试阶段
- 熟悉系统功能
- 准备内容和脚本
- 等有预算后再使用真实API

---

## 💡 我的建议

### 短期方案
**继续使用Mock模式**（当前已配置且工作完美）：
- 准备好所有角色、场景、项目
- 设计好所有对话脚本
- 测试完整工作流程
- 生成演示MP4文件

### 长期方案
**启用Google Cloud计费**（需要预算）：
1. 评估视频生成费用
2. 设置Google Cloud项目
3. 启用Vertex AI
4. 配置服务账号
5. 更新代码使用Vertex AI SDK

---

## 🔄 快速切换回Mock模式

如果你现在想继续使用Mock模式：

```bash
# 1. 修改配置
sed -i '' 's/USE_MOCK_PROVIDER=False/USE_MOCK_PROVIDER=True/' .env

# 2. 重启服务
pkill -f celery
pkill -f uvicorn
./start.sh

# 3. 提交任务
# 会生成1.9MB的演示视频
```

---

## 📊 成本对比

| 方案 | 成本 | 视频质量 | 可用性 |
|------|------|---------|--------|
| Mock模式 | 免费 | 测试图案 | ✅ 立即可用 |
| Google Veo | 付费* | AI生成 | ⚠️ 需要设置 |

*Veo定价示例（需确认最新价格）：
- 10秒视频: 约$1-2
- 30秒视频: 约$3-6

---

## 🎯 你的选择

**选项A**: 先用Mock模式，免费测试所有功能  
**选项B**: 设置Google Cloud计费，使用真实Veo（需要费用）  
**选项C**: 研究是否有其他免费的AI视频生成服务

你想选择哪个方案？

