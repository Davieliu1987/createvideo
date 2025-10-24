# 如何查找VPN的HTTP代理端口

## 🔍 常见VPN工具查看方法

### 1. Clash / ClashX / ClashX Pro

#### ClashX
1. 点击菜单栏的Clash图标
2. 选择"配置" → "打开配置文件夹"
3. 或者直接点击"复制终端代理命令"，会显示类似：
   ```
   export http_proxy=http://127.0.0.1:7890
   export https_proxy=http://127.0.0.1:7890
   ```
   这里的 **7890** 就是HTTP代理端口

#### 或者查看设置
1. 点击Clash图标
2. 选择"设置"或"Preferences"
3. 查看"端口设置"或"Port Settings"
4. 找到"HTTP Port"（通常是7890或7891）

### 2. V2RayU / V2RayX

1. 点击菜单栏的V2Ray图标
2. 选择"偏好设置"或"Preferences"
3. 在"本地监听端口"部分查看：
   - HTTP端口（通常是1087）
   - SOCKS端口（通常是1080）

### 3. Surge

1. 打开Surge应用
2. 点击左下角的"设置"图标
3. 选择"通用"
4. 查看"HTTP代理服务器"的端口（通常是6152或8888）

### 4. Shadowsocks

1. 右键点击Shadowsocks图标
2. 选择"服务器" → "编辑服务器"
3. 查看"本地Socks5端口"（如1080）
4. 如果有HTTP端口会在同一位置显示

### 5. Qv2ray

1. 打开Qv2ray
2. 点击"首选项"
3. 选择"入站设置"
4. 查看HTTP和SOCKS的监听端口

---

## 🖥️ 使用命令行查看

### 方法1: 检查系统代理设置
```bash
scutil --proxy
```

查看输出中的：
- `HTTPProxy` 和 `HTTPPort`
- `HTTPSProxy` 和 `HTTPSPort`
- `SOCKSProxy` 和 `SOCKSPort`

### 方法2: 检查监听端口
```bash
# 查看所有监听的端口
lsof -iTCP -sTCP:LISTEN -n -P | grep -E "127.0.0.1:(7890|1087|8001|1080|6152)"
```

### 方法3: 测试常见端口
```bash
# 自动测试常见代理端口
for port in 7890 7891 1087 1080 8001 6152 8080 8118; do
  echo -n "测试端口 $port: "
  curl -x http://127.0.0.1:$port --max-time 2 -I https://www.google.com > /dev/null 2>&1 && echo "✅ 可用（HTTP代理）" || echo "❌"
done
```

---

## 📝 常见端口对照表

| VPN工具 | HTTP端口 | SOCKS端口 |
|---------|----------|-----------|
| ClashX | 7890 | 7891 |
| V2RayU | 1087 | 1080 |
| Surge | 6152 | - |
| Shadowsocks | 1087 | 1080 |
| Qv2ray | 8889 | 1080 |

---

## ✅ 找到端口后

**告诉我你的HTTP代理端口**，例如：
```
我的HTTP代理端口是: 7890
```

或者运行这个测试命令（替换端口号）：
```bash
# 测试端口是否可用
curl -x http://127.0.0.1:你的端口 https://www.google.com -I

# 如果返回 200 OK，说明端口正确！
```

---

## 🆘 如果找不到HTTP端口

某些VPN默认只开启SOCKS代理。解决方法：

### 1. 启用HTTP代理（推荐）

大多数VPN工具的设置中有"启用HTTP代理"选项：
- ClashX: 默认开启
- V2RayU: 设置→启用HTTP代理
- Shadowsocks: 偏好设置→HTTP代理

### 2. 使用转换工具

安装privoxy将SOCKS转为HTTP：
```bash
brew install privoxy

# 配置privoxy连接到SOCKS
echo "forward-socks5 / 127.0.0.1:4781 ." >> /usr/local/etc/privoxy/config

# 启动privoxy（默认HTTP端口8118）
brew services start privoxy

# 然后使用8118作为HTTP代理端口
```

---

## 🎯 下一步

1. **先查找你的VPN HTTP代理端口**
2. **运行测试命令验证**
3. **告诉我端口号**
4. **我帮你配置并切换到真实模式**

找到端口号后，只需要1分钟就能切换到真实的Google Veo视频生成！🚀

