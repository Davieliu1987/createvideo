# VPN和代理配置指南

## 🔍 问题诊断

**当前状态:**
- ✅ VPN已开启
- ✅ 浏览器可以访问Google
- ✅ SOCKS代理端口: 4781
- ❌ Python gRPC无法通过SOCKS代理访问Google API

**根本原因:**
Google Generative AI SDK使用的是gRPC协议，而gRPC**不支持SOCKS代理**，只支持HTTP/HTTPS代理。

---

## 🚀 解决方案（4选1）

### 方案1: 使用VPN的HTTP代理模式（推荐）

很多VPN工具支持同时提供HTTP和SOCKS代理。

#### Clash
1. 打开Clash客户端
2. 查看"端口设置"
3. 找到HTTP代理端口（通常是7890）
4. 如果没有，启用"允许局域网连接"

#### V2RayU / V2RayX
1. 打开客户端
2. 查看"HTTP代理端口"（通常是1087或8001）
3. 记下端口号

#### 找到HTTP代理端口后

运行这个命令（替换端口号）：

```bash
# 测试HTTP代理端口
curl -x http://127.0.0.1:你的HTTP代理端口 https://www.google.com

# 如果成功，设置环境变量
export HTTP_PROXY=http://127.0.0.1:你的HTTP代理端口
export HTTPS_PROXY=http://127.0.0.1:你的HTTP代理端口

# 测试Python连接
python3 << 'EOF'
import google.generativeai as genai
genai.configure(api_key="AIzaSyD5qvMWGJBGifL4BQGpRR6hAPCnqfonaJA")
models = list(genai.list_models())
print(f"✅ 成功！模型数: {len(models)}")
EOF

# 如果成功，关闭Mock模式并重启
sed -i '' 's/USE_MOCK_PROVIDER=True/USE_MOCK_PROVIDER=False/' .env
./start.sh
```

---

### 方案2: 使用全局透明代理

如果你的VPN是TUN/TAP模式（如Surge、ClashX Pro增强模式）：

#### 2.1 确认增强模式已启用

某些VPN工具需要启用"增强模式"或"系统代理"才能让所有应用使用代理。

**ClashX**:
- 菜单 → 设置为系统代理
- 或启用"增强模式"

**Surge**:
- 启用"增强模式"
- 或在规则中添加Google域名

#### 2.2 测试
```bash
# 设置空代理（使用系统级代理）
unset HTTP_PROXY HTTPS_PROXY ALL_PROXY

# 测试curl
curl -I https://www.google.com

# 测试Python
python3 -c "import urllib.request; print(urllib.request.urlopen('https://www.google.com').getcode())"
```

如果curl和Python都能访问Google，那么问题可能是grpc的特殊性。

---

### 方案3: 使用proxychains（推荐但需要安装）

proxychains可以强制任何程序通过代理运行。

#### 安装
```bash
brew install proxychains-ng
```

#### 配置
创建 `~/.proxychains/proxychains.conf`:
```
strict_chain
proxy_dns
remote_dns_subnet 224
tcp_read_time_out 15000
tcp_connect_time_out 8000

[ProxyList]
socks5 127.0.0.1 4781
```

#### 使用
```bash
# 测试
proxychains4 curl https://www.google.com

# 启动服务
proxychains4 ./start.sh
```

---

### 方案4: 暂时继续使用Mock模式

如果以上方案都比较复杂，建议：

#### 当前优势
- ✅ Mock模式已完全正常工作
- ✅ 生成真实的MP4视频（1.9MB）
- ✅ 可以测试完整工作流程
- ✅ 视频文件可以播放

#### 工作流程
1. 在Mock模式下准备所有资产和项目
2. 编写好所有对话脚本
3. 配置好生成模式和参数
4. 将项目数据导出或部署到海外服务器
5. 在有Google API访问权限的环境中批量生成真实视频

---

## 🔍 诊断工具

### 快速诊断脚本

```bash
#!/bin/bash

echo "=== VidLang Studio 网络诊断 ==="
echo ""

# 1. 检查基本连接
echo "1. 基本网络测试:"
ping -c 1 google.com > /dev/null 2>&1 && echo "  ✅ 可以ping通google.com" || echo "  ❌ 无法ping通"

# 2. HTTP连接测试
echo "2. HTTP连接测试:"
curl -I --max-time 5 https://www.google.com > /dev/null 2>&1 && echo "  ✅ curl可以访问Google" || echo "  ❌ curl无法访问"

# 3. Python urllib测试
echo "3. Python urllib测试:"
python3 -c "import urllib.request; urllib.request.urlopen('https://www.google.com', timeout=5)" 2>/dev/null && echo "  ✅ Python urllib可以访问" || echo "  ❌ Python urllib无法访问"

# 4. 系统代理检测
echo "4. 系统代理检测:"
scutil --proxy | grep -E "HTTPProxy|HTTPPort|SOCKSPort" | grep -v ": 0"

# 5. Google API测试
echo "5. Google Generative AI测试:"
python3 -c "import google.generativeai as genai; genai.configure(api_key='AIzaSyD5qvMWGJBGifL4BQGpRR6hAPCnqfonaJA'); list(genai.list_models()); print('  ✅ Google API可访问')" 2>/dev/null || echo "  ❌ Google API无法访问"

echo ""
echo "=== 诊断完成 ==="
```

---

## 💡 我的建议

### 如果你使用的是 Clash 或类似工具

1. **打开VPN客户端**
2. **查找HTTP代理端口**（通常在设置→端口中）
3. **记下端口号**（例如7890）
4. **运行这个测试**:

```bash
# 替换7890为你的实际端口
export HTTP_PROXY=http://127.0.0.1:7890
export HTTPS_PROXY=http://127.0.0.1:7890

# 测试
curl -I https://www.google.com
```

5. 如果成功，告诉我端口号，我帮你完成配置

### 如果找不到HTTP代理端口

那就继续使用Mock模式，这样你可以：
- 完整测试所有功能
- 准备所有内容
- 将来部署到云服务器生成真实视频

---

## 📞 告诉我

**如果你知道HTTP代理端口**:
```
我的HTTP代理端口是: ____
```

**如果不确定或找不到**:
```
我先用Mock模式，稍后再配置
```

我会根据你的情况继续配置！

