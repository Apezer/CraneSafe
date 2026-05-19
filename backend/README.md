# CraneSafe AI - 起重机安全监控平台 - 后端部署指南

## 📋 项目概述

CraneSafe AI 是一个集成了视频安全分析和RAG知识问答的起重机监控平台。

**核心功能：**
- 🎥 **视频实时安全分析**：使用Gemini Vision检测未佩戴安全帽、危险区域入侵、违规站位等
- 📚 **RAG知识问答**：基于向量数据库的智能问答系统，快速检索安全规程知识
- 🌐 **Web界面**：现代化的监控和交互界面，支持浅色/深色主题

---

## 🚀 快速开始

### 1. 环境准备

**系统要求：**
- Python 3.9+
- Node.js 14+（用于前端，实际可选）
- Git

**API密钥：**
- 申请 Google Gemini API Key（https://ai.google.dev/）

### 2. 后端部署

#### 2.1 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

#### 2.2 配置环境变量

复制示例配置文件并填入你的API密钥：

```bash
# 复制示例文件
cp .env.example .env

# 编辑 .env 文件，填入你的Gemini API Key
# 注意：GEMINI_API_KEY 不要包含引号
```

**`.env` 文件内容：**
```
GEMINI_API_KEY=你的_Gemini_API_Key
CHROMA_DB_PATH=../RAG_project/chroma_db
FLASK_ENV=development
FLASK_DEBUG=True
```

#### 2.3 启动后端服务

```bash
# 在 backend 目录下
python app.py
```

**预期输出：**
```
==================================================
CraneSafe 后端服务启动
==================================================
📍 API服务器运行在: http://localhost:5000
📍 API文档:
   - POST /api/qa/ask - 知识问答
   - POST /api/video/analyze/frame - 分析视频帧
   - POST /api/video/analyze/realtime - 实时分析
   - GET /api/health - 健康检查
==================================================
```

### 3. 前端部署

#### 3.1 直接在浏览器中打开

```bash
# 在项目根目录
open index.html
# 或用VS Code的Live Server扩展
```

#### 3.2 验证连接

打开浏览器访问 `file:///d:/Project/CraneSafe/index.html`（或使用Live Server）

检查控制台日志，应该看到：
```
✓ 后端服务已连接: {status: 'ok', ...}
🟢 后端服务已连接
```

---

## 📡 API 接口文档

### 基础URL
```
http://localhost:5000/api
```

### 1. 健康检查
```http
GET /health

Response:
{
    "status": "ok",
    "timestamp": "2024-01-01T12:00:00",
    "services": {
        "rag": "available",
        "video_analyzer": "available"
    }
}
```

### 2. RAG 知识问答
```http
POST /qa/ask
Content-Type: application/json

{
    "question": "五级大风的操作规范是什么？"
}

Response:
{
    "success": true,
    "timestamp": "2024-01-01T12:00:00",
    "question": "五级大风的操作规范是什么？",
    "answer": "根据GB/T 3811-2008...",
    "sources": ["总_crane_knowledge.txt"],
    "confidence": 0.85
}
```

### 3. 分析视频帧（文件上传）
```http
POST /video/analyze/frame
Content-Type: multipart/form-data

file: <image_file>

Response:
{
    "success": true,
    "timestamp": "2024-01-01T12:00:00",
    "safety_level": "safe|warning|danger",
    "violations": ["未佩戴安全帽"],
    "recommendations": ["立即停止作业"],
    "confidence": 0.85
}
```

### 4. 实时视频流分析
```http
POST /video/analyze/realtime
Content-Type: application/json

{
    "image": "base64编码的图像数据"
}

Response:
{
    "success": true,
    "timestamp": "2024-01-01T12:00:00",
    "safety_level": "safe|warning|danger",
    "analysis": "分析结果文字描述",
    "confidence": 0.8
}
```

### 5. 分析历史
```http
GET /video/history?limit=10

Response:
{
    "success": true,
    "count": 10,
    "history": [
        {
            "timestamp": "...",
            "safety_level": "safe",
            "violations": [],
            "confidence": 0.85
        }
    ]
}
```

### 6. 快速问答建议
```http
GET /suggestions

Response:
{
    "success": true,
    "suggestions": ["风速限制", "安全帽要求", ...]
}
```

---

## 🔧 RAG 数据库初始化

### 前置条件

确保 RAG_project 目录中的向量数据库已构建：

```bash
cd ../RAG_project
python ingest_to_db.py  # 构建向量数据库
```

### 验证数据库

```bash
python search_test.py  # 测试检索功能
```

如果后端启动时看到 `✓ RAG服務初始化成功`，说明数据库正确连接。

---

## 🐛 故障排除

### 问题1：后端服务无法启动

**错误信息：**
```
ModuleNotFoundError: No module named 'flask'
```

**解决方案：**
```bash
pip install -r requirements.txt --upgrade
```

### 问题2：Gemini API Key 无效

**错误信息：**
```
google.auth.exceptions.DefaultCredentialsError
```

**解决方案：**
1. 检查 `.env` 文件中 `GEMINI_API_KEY` 是否正确
2. 确保没有加引号
3. 前往 https://ai.google.dev/ 重新生成密钥

### 问题3：RAG 数据库未找到

**错误信息：**
```
警告：未能连接到RAG数据库，RAG功能将不可用
```

**解决方案：**
1. 检查 `CHROMA_DB_PATH` 是否正确
2. 确保 RAG_project/chroma_db 目录存在
3. 运行 `python ../RAG_project/ingest_to_db.py` 重新构建数据库

### 问题4：前端无法连接后端

**错误信息：**
```
🔴 后端服务离线，请启动: python backend/app.py
```

**解决方案：**
1. 确保后端服务已启动
2. 检查防火墙是否允许 5000 端口访问
3. 在浏览器控制台检查 CORS 错误

### 问题5：视频分析失败

**常见原因：**
- Gemini API 调用频率过高超过配额
- 图像格式不支持（需要 JPG/PNG/GIF/WEBP）

**解决方案：**
- 降低分析频率（修改 script.js 中的 setInterval 参数）
- 检查 Gemini API 配额使用情况

---

## 📊 性能优化建议

### 1. 减少视频分析频率
编辑 `script.js`，将分析间隔从 5000ms 改为更长的时间：
```javascript
setInterval(() => {
    analyzeVideoFrame();
}, 10000);  // 改为 10 秒
```

### 2. 使用更小的图像分辨率
在 `video_analyzer.py` 中压缩图像：
```python
# 在分析前压缩图像以降低API成本
image = Image.open(image_path)
image.thumbnail((640, 480))
```

### 3. 启用缓存
为相似问题实现缓存以减少API调用

---

## 🔐 安全建议

⚠️ **生产环境注意事项：**

1. **不要在代码中硬编码API密钥**
   - 始终使用 `.env` 文件
   - 将 `.env` 添加到 `.gitignore`

2. **启用身份验证**
   ```python
   from flask_httpauth import HTTPBasicAuth
   auth = HTTPBasicAuth()
   ```

3. **限制API速率**
   ```python
   from flask_limiter import Limiter
   limiter = Limiter(app, key_func=lambda: request.remote_addr)
   ```

4. **启用HTTPS**
   ```python
   from flask_talisman import Talisman
   Talisman(app)
   ```

5. **隐藏敏感错误信息**
   ```python
   app.config['PROPAGATE_EXCEPTIONS'] = False
   ```

---

## 📈 监控和日志

### 查看日志
后端启动时会输出详细的日志。生产环境建议使用日志文件：

```python
# 在 app.py 中添加
import logging
logging.basicConfig(filename='app.log', level=logging.INFO)
```

### 监控API调用
```bash
# 安装监控工具
pip install Flask-Monitoring-Dashboard

# 在 app.py 中启用
from flask_monitoringdashboard import set_up_dashboard
set_up_dashboard(app)
```

---

## 📚 相关资源

- [Gemini API 文档](https://ai.google.dev/docs)
- [Flask 文档](https://flask.palletsprojects.com/)
- [LangChain 文档](https://python.langchain.com/)
- [Chroma 向量数据库](https://www.trychroma.com/)

---

## 🤝 贡献

欢迎提交问题和改进建议！

---

## 📄 许可证

MIT License

---

## 🎯 后续功能规划

- [ ] WebSocket 实时通信（替代轮询）
- [ ] 多相机支持
- [ ] 数据库持久化分析记录
- [ ] 管理后台仪表盘
- [ ] 移动App适配
- [ ] 与现有起重机监控系统集成

