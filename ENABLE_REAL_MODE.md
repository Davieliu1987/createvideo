# 启用真实Google Veo视频生成

## 🎯 当前问题

你的Google API Key已配置，但**网络无法访问Google服务器**，导致：
- 当前使用Mock模式生成演示视频
- 视频与你的prompt无关
- 不是真正的AI生成内容

## ✅ 解决方案：配置网络代理

### 步骤1: 确保你有可用的VPN或代理

常见代理端口：
- HTTP代理: `http://127.0.0.1:7890`
- SOCKS代理: `socks5://127.0.0.1:7891`

### 步骤2: 配置代理环境变量

创建启动脚本 `start-with-proxy.sh`:

```bash
#!/bin/bash

# 配置代理（根据你的代理设置修改）
export HTTP_PROXY=http://127.0.0.1:7890
export HTTPS_PROXY=http://127.0.0.1:7890
export ALL_PROXY=socks5://127.0.0.1:7891

echo "✅ 代理已配置"
echo "HTTP_PROXY=$HTTP_PROXY"
echo "HTTPS_PROXY=$HTTPS_PROXY"
echo ""

# 测试Google连接
echo "测试Google API连接..."
python3 << 'PYEOF'
import google.generativeai as genai
genai.configure(api_key="AIzaSyD5qvMWGJBGifL4BQGpRR6hAPCnqfonaJA")
try:
    models = list(genai.list_models())
    print(f"✅ 连接成功！可用模型: {len(models)}个")
except Exception as e:
    print(f"❌ 仍然无法连接: {str(e)}")
    exit(1)
PYEOF

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Google API可访问，启动服务..."
    echo ""
    
    # 关闭Mock模式
    sed -i '' 's/USE_MOCK_PROVIDER=True/USE_MOCK_PROVIDER=False/' .env
    
    # 启动服务
    cd /Users/F-You/Coder/createvideo
    source venv/bin/activate
    
    # 启动Redis
    redis-cli ping > /dev/null || redis-server --daemonize yes
    
    # 启动Celery Worker
    celery -A app.celery_app worker --loglevel=info > logs/celery.log 2>&1 &
    echo "✅ Celery Worker started (PID: $!)"
    sleep 5
    
    # 启动FastAPI
    uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
else
    echo ""
    echo "❌ 代理配置无效，请检查代理设置"
fi
```

### 步骤3: 运行启动脚本

```bash
chmod +x start-with-proxy.sh
./start-with-proxy.sh
```

### 步骤4: 提交任务测试

在浏览器中：
1. 访问 http://localhost:8000/projects.html
2. 创建新项目
3. 提交任务
4. 等待约5-10分钟（真实生成需要更长时间）
5. 下载真实的AI生成视频

---

## 📊 真实模式 vs Mock模式

### Mock模式（当前）
```
输入Prompt: "Teacher: Good morning! ..."
          ↓
MockProvider: 忽略prompt
          ↓
ffmpeg: 生成彩色测试图案
          ↓
输出: 1.9MB测试视频（10秒彩色条纹）
```

### 真实模式（需要代理）
```
输入Prompt: "Teacher: Good morning! ..."
          ↓
VeoProvider: 使用你的API Key
          ↓
Google Veo API: 根据prompt生成
          ↓
输出: 10-50MB AI视频（真实的对话场景）
```

---

## 🔍 验证真实模式是否工作

提交任务后，查看日志：

```bash
tail -f logs/celery.log
```

**Mock模式日志:**
```
[MOCK] Using MockProvider (Test Mode)
[MOCK] Creating demo video with ffmpeg...
```

**真实模式日志:**
```
Using VeoProvider (Production Mode)
Uploading reference visual (if any)...
Starting generation with mode: Text-Only
Generation task started: operations/...
```

---

## ⚠️ 重要说明

### 为什么启用了Mock模式？

之前测试时发现：
```
Error: Timeout of 60.0s exceeded
503 failed to connect to all addresses
ipv4:142.250.196.202:443: Failed to connect
```

为了让你能体验完整工作流程，我启用了Mock模式。

### 真实模式的要求

1. **网络可访问Google服务** ⚠️ 当前不满足
2. **有效的API Key** ✅ 已配置
3. **API配额充足** ✅ 应该没问题

---

## 🛠️ 快速测试（不修改配置）

让我帮你测试如果现在切换到真实模式会发生什么：

**预期结果**: 任务会失败，错误信息显示网络超时

**要真正使用Google Veo**，你需要：
1. 配置VPN/代理
2. 或者在海外服务器上部署
3. 或者等待网络环境改善

---

## 📝 你的选择

### 选项A: 保持Mock模式（当前）
- ✅ 系统完整可用
- ✅ 可以测试所有流程
- ❌ 视频是演示内容，与prompt无关

### 选项B: 配置代理使用真实模式
- ✅ 调用真实的Google Veo API
- ✅ 根据你的prompt生成视频
- ⚠️ 需要配置VPN/代理

### 选项C: 先准备内容，稍后生成
- ✅ 在Mock模式下准备所有资产和项目
- ✅ 配置好网络后批量生成真实视频

---

## 💡 我的建议

**如果你有VPN/代理**：
```bash
# 1. 配置代理环境变量
export HTTP_PROXY=http://127.0.0.1:你的代理端口
export HTTPS_PROXY=http://127.0.0.1:你的代理端口

# 2. 测试连接
python3 -c "import google.generativeai as genai; genai.configure(api_key='你的Key'); print(list(genai.list_models())[:1])"

# 3. 如果成功，关闭Mock模式
sed -i '' 's/USE_MOCK_PROVIDER=True/USE_MOCK_PROVIDER=False/' .env

# 4. 重启服务
./start.sh
```

**如果暂时没有VPN**：
- 继续使用Mock模式熟悉系统
- 准备好所有项目和脚本
- 等配置好网络后再生成真实视频

你想要哪个方案？如果你有代理配置，告诉我端口，我帮你配置！
