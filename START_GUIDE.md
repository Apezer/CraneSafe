# 🎯 CraneSafe AI - Windows 一键启动指南

## 📋 快速使用

### 方式一：批处理脚本 (推荐) ⭐

**最简单** - 双击即可！

1. **进入项目目录**
   ```
   d:\Project\CraneSafe\
   ```

2. **双击运行** `StartAll.bat`

脚本会自动：
- ✓ 检查Python环境
- ✓ 安装缺失的依赖（首次运行）
- ✓ 验证配置文件(.env)
- ✓ 启动后端Flask服务 (端口5000)
- ✓ 启动前端HTTP服务器 (端口8000)
- ✓ 自动打开浏览器访问前端

**完成后的表现**：
```
[1/4] Checking Python environment...
OK - Python found

[2/4] Checking dependencies...
OK - Dependencies ready

[3/4] Checking configuration...
OK - Configuration check complete

[4/4] Starting services...
================================================
Backend service starting (http://localhost:5000)
Frontend service starting (http://localhost:8000)
...
```

---

### 方式二：PowerShell脚本

如果.bat脚本遇到权限问题，可以使用PowerShell版本：

1. **以管理员身份打开PowerShell**
   ```
   Windows + X → Windows PowerShell (管理员)
   ```

2. **运行脚本**
   ```powershell
   cd d:\Project\CraneSafe
   Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope CurrentUser
   .\StartAll.ps1
   ```

---

### 方式三：手动启动（调试模式）

**启动后端**：
```cmd
cd d:\Project\CraneSafe\backend
python app.py
```

**另开命令行启动前端**：
```cmd
cd d:\Project\CraneSafe\frontend
python -m http.server 8000
```

---

## 🔧 服务地址

启动后可访问以下地址：

| 服务 | 地址 | 用途 |
|------|------|------|
| **前端界面** | http://localhost:8000 | Web UI |
| **后端API** | http://localhost:5000 | REST API |
| **健康检查** | http://localhost:5000/api/health | 服务状态 |
| **问答API** | http://localhost:5000/api/qa/ask | 知识问答 |

---

## 🛑 停止服务

在命令行窗口按 `Ctrl+C` 停止后端服务

---

## ⚠️ 常见问题

### Q1: 双击.bat后闪退了

**原因**：可能是Python未正确安装或不在PATH中

**解决方案**：
1. 确保已安装 Python 3.9+
2. 重新安装时勾选 "Add Python to PATH"
3. 或手动运行PowerShell版本

### Q2: "Python不是内部或外部命令"

**原因**：Python未添加到系统PATH

**解决方案**：
```cmd
REM 验证Python是否可访问
python --version

REM 如果失败，找到Python安装位置
where python
REM 或者手动添加到PATH
```

### Q3: 依赖安装失败

**解决**：
```cmd
cd d:\Project\CraneSafe\backend
pip install -r requirements.txt --upgrade
```

### Q4: "Permission Denied" 错误

**解决**：以管理员身份运行PowerShell版本
```powershell
.\StartAll.ps1
```

### Q5: 端口被占用

**8000 端口被占用**（前端）：
```cmd
REM 查找进程
netstat -ano | findstr :8000

REM 使用其他端口
cd frontend
python -m http.server 9000
REM 访问 http://localhost:9000
```

**5000 端口被占用**（后端）：
修改 `backend/app.py` 最后一行：
```python
app.run(host='0.0.0.0', port=5001)  # 改为其他端口
```

### Q6: 提示缺少.env文件

**.env 不存在**：
```cmd
cd backend
copy .env.example .env
REM 或手动创建并配置
```

**配置 .env**：
```
DASHSCOPE_API_KEY=sk-xxx
GEMINI_API_KEY=AIzaSy-xxx
CHROMA_DB_PATH=./chroma_db
FLASK_ENV=development
FLASK_DEBUG=True
```

### Q7: 首次运行很慢

正常现象！首次运行会：
- 下载 embedding 模型 (~300MB)
- 初始化向量数据库
- 加载知识库索引

预计 30-60 秒，后续启动会快得多。

---

## 📝 API 测试

启动后可以测试API功能：

```cmd
REM 健康检查
curl http://localhost:5000/api/health

REM 知识问答
curl -X POST http://localhost:5000/api/qa/ask ^
  -H "Content-Type: application/json" ^
  -d "{\"question\": \"风速限制\"}"
```

**预期响应**：
```json
{
  "success": true,
  "answer": "根据规程...",
  "sources": ["文件名"],
  "confidence": 0.85,
  "response_time": 3.45
}
```

---

## 🐛 调试技巧

### 查看后端日志
启动脚本中直接显示所有日志输出

### 查看前端DOM
浏览器按 `F12` 打开开发者工具

### 检查API连接
```javascript
// 在浏览器控制台输入
fetch('http://localhost:5000/api/health')
  .then(r => r.json())
  .then(d => console.log(d))
```

---

## 💾 文件结构

```
CraneSafe/
├── StartAll.bat          ← 双击此文件启动
├── StartAll.ps1          ← PowerShell版本
├── START_GUIDE.md        ← 本文件
├── backend/
│   ├── app.py            ← 后端主程序
│   ├── rag_service.py    ← 知识问答
│   ├── .env              ← 配置密钥
│   └── requirements.txt   ← 依赖列表
└── frontend/
    ├── index.html        ← 前端界面
    ├── script.js         ← 交互逻辑
    └── styles.css        ← 样式表
```

---

## 🔐 安全建议

1. **保护.env文件**
   - 不要上传.env到Git仓库
   - 妥善保管API密钥

2. **防火墙设置**
   - 本地开发：不需要特殊配置
   - 部署上线：配置反向代理和https

3. **定期更新依赖**
   ```cmd
   pip install -r requirements.txt --upgrade
   ```

---

## 📞 技术支持

遇到问题请检查：

- [ ] Python版本 >= 3.9
- [ ] 端口8000/5000未被占用
- [ ] .env 文件配置正确
- [ ] 依赖完整安装（pip list | grep flask）
- [ ] 关闭VPN或代理后重试

---

## 🚀 下一步

启动成功后：

1. **访问前端** → http://localhost:8000
2. **尝试提问** → 在知识问答面板输入问题
3. **查看回答** → 显示AI回答、参考来源和处理时间
4. **分析日志** → 在命令行窗口查看后端运行日志

**祝您使用愉快！** 🎉



