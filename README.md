# CraneSafe AI - 🏗️ 起重机安全监控平台

> 利用AI和RAG技术，实现起重机实时安全分析和智能知识问答的综合监控平台

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python: 3.9+](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![Flask: Latest](https://img.shields.io/badge/Framework-Flask-green.svg)](https://flask.palletsprojects.com/)

---

## 🌟 核心特性

### 🎥 **実时视频安全分析**
- 🤖 使用 **Gemini Vision AI** 进行深度图像分析
- 🎯 实时检测：
  - ❌ 人员未佩戴安全帽
  - 🚫 危险区域入侵
  - ⚠️ 违规站位和姿态
- 📊 三级风险评估：安全 / 警告 / 危险

### 📚 **RAG知识问答系统**
- 🔍 基于向量化检索的语义搜索
- 📖 集成起重机安全规程知识库
- 🎯 快速获取相关的规范和最佳实践
- 📚 自动引用参考资料来源

### 🌓 **现代化Web界面**
- ✨ 专业的网页UI设计
- 🌗 浅色/深色主题实时切换
- 📱 响应式布局
- ⚡ 流畅的用户交互

### 🔌 **REST API 后端**
- 🚀 基于 Flask 的微服务架构
- 📡 清晰的 API 接口设计
- 🔒 完善的错误处理机制
- 📊 支持实时分析和历史查询

---

## 🛠️ 技术栈

### 💻 前端
- **HTML5** - 语义化标记
- **CSS3** - 现代样式（Tailwind CSS 框架）
- **JavaScript** - 客户端逻辑和API集成
- **Font Awesome** - 图标库

### 🐍 后端
- **Python 3.9+** - 编程语言
- **Flask** - Web框架
- **Flask-CORS** - 跨域资源共享
- **LangChain** - AI框架集成
- **Chroma** - 向量数据库
- **text2vec** - 中文向量化模型

### 🤖 AI/ML
- **Google Gemini API** - 多模态AI模型
  - Gemini 2.5 Flash (文本分析)
  - Gemini Vision (图像分析)
- **向量化** - shibing624/text2vec-base-chinese
- **RAG架构** - Retrieval-Augmented Generation

---

## 📁 项目结构

```
CraneSafe/
├── 📄 index.html                    # 前端主页面
├── 🎨 styles.css                    # 样式表（支持主题切换）
├── ⚙️ script.js                     # 客户端逻辑
├── 🎬 video/                        # 视频文件
│   └── 车间危险作业视频.mp4
├── 📚 backend/                      # 后端服务目录
│   ├── app.py                       # Flask主应用
│   ├── rag_service.py              # RAG知识问答模块
│   ├── video_analyzer.py           # 视频分析模块
│   ├── requirements.txt            # Python依赖
│   ├── .env                         # 环境变量（需自创）
│   ├── .env.example                # 配置示例
│   ├── start.bat                   # Windows启动脚本
│   ├── start.sh                    # Linux/Mac启动脚本
│   └── README.md                   # 详细部署文档
│
├── 📊 QUICKSTART.md                # 快速开始指南
├── 🏗️ SYSTEM_ARCHITECTURE.md       # 系统架构和集成说明
└── 📄 README.md                    # 本文件

RAG_project/                        # 知识库项目（关联）
├── chroma_db/                      # 向量数据库
├── data/                           # 安全规程文档
└── ingest_to_db.py                # 数据库初始化脚本
```

---

## ⚡ 快速开始

### 前置要求
- Python 3.9+
- Google Gemini API Key ([申请入口](https://ai.google.dev/))
- 已初始化的RAG知识库 (RAG_project/chroma_db)

### 📖 3分钟启动

```bash
# 1. 配置API密钥
cd backend
copy .env.example .env
# 编辑 .env，填入 GEMINI_API_KEY

# 2. 安装依赖
pip install -r requirements.txt

# 3. 启动后端
python app.py
# 看到 "http://localhost:5000" 说明成功

# 4. 在另一个终端打开前端
# 方式A：直接打开
open index.html

# 方式B：使用Live Server (VS Code)
# 右键点击 index.html → Open with Live Server
```

**详见：** [快速启动指南](./QUICKSTART.md)

---

## 🔌 API 接口速览

### RAG 知识问答
```http
POST /api/qa/ask
Content-Type: application/json

{
    "question": "五级大风操作规范"
}

# 响应
{
    "success": true,
    "answer": "根据规程...",
    "sources": ["参考文件"],
    "confidence": 0.85
}
```

### 实时视频分析
```http
POST /api/video/analyze/realtime
Content-Type: application/json

{
    "image": "base64编码的图像"
}

# 响应
{
    "safety_level": "safe|warning|danger",
    "analysis": "分析结果",
    "confidence": 0.85
}
```

**完整 API 文档：** [backends/README.md](./backend/README.md)

---

## 📊 工作流程

### RAG 知识问答流程
```
用户问题 → 向量化 → Chroma检索 → Gemini生成 → 返回答案
                                  ↓
                            引用源文献
```

### 视频安全分析流程
```
视频帧 → 提取 → Gemini Vision分析 → 安全评估 → 日志更新
               (安全帽/入侵/站位)
```

**详见架构文档：** [SYSTEM_ARCHITECTURE.md](./SYSTEM_ARCHITECTURE.md)

---

## 🌓 UI 主题

### 浅色主题 (Light)
- 清爽的白色背景
- 深蓝色主色调
- 高对比度，适合日间使用

### 深色主题 (Dark)
- 专业的深灰背景
- 靛蓝色主色调
- 护眼，适合夜间使用

**点击右上角的太阳/月亮图标切换**

---

## 🧪 功能测试

### 测试RAG问答
1. 在右侧"安全规范专家"输入框输入问题
2. 例如：`安全帽佩戴要求`
3. 等待 2-5 秒，查看答案和参考来源

### 测试视频分析
1. 视频自动播放
2. 后端每5秒自动分析一帧
3. 观察左下方的分析日志面板
4. 打开 F12 Console 查看详细日志

### 测试主题切换
1. 点击右上角的主题按钮
2. 页面立即切换主题
3. 刷新页面，主题偏好已保存

---

## 📈 优势亮点

### 🎯 精准识别
- **深度学习模型**：基于Google最新LLM技术
- **多模态分析**：同时处理文本和视觉
- **实时响应**：5-8秒内完成分析

### 📚 知识全面
- **向量化检索**：语义级别的智能搜索
- **多源参考**：自动引用规程和案例
- **持续更新**：知识库可动态扩展

### 🚀 易于集成
- **REST API**：标准的网络接口
- **模块化设计**：前后端分离清晰
- **文档齐全**：完善的部署和使用文档

### 🔒 安全可靠
- **错误处理**：完善的异常机制
- **日志记录**：详细的操作日志
- **配置隔离**：敏感信息不在代码中

---

## 🛠️ 开发和部署

### 本地开发
```bash
# 启用 debug 模式
FLASK_ENV=development python app.py

# 实时代码重载和错误页面
```

### 生产部署
```bash
# 关闭 debug 模式
FLASK_ENV=production FLASK_DEBUG=False python app.py

# 使用WSGI服务器（如Gunicorn）
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

**详地部署指南：** [backend/README.md](./backend/README.md)

---

## 📝 配置说明

### 环境变量 (.env)
```
# Google Gemini API Key
GEMINI_API_KEY=sk-xxx...

# RAG向量数据库路径
CHROMA_DB_PATH=../RAG_project/chroma_db

# Flask配置
FLASK_ENV=development
FLASK_DEBUG=True
```

### 自定义设置

**修改分析频率** (script.js)
```javascript
setInterval(() => {
    analyzeVideoFrame();
}, 10000);  // 改为 10 秒一次
```

**修改后端端口** (app.py)
```python
app.run(host='0.0.0.0', port=8888)
```

---

## 🐛 故障排除

| 问题 | 原因 | 解决方案 |
|------|------|--------|
| 🔴 后端离线 | 服务未启动 | `python backend/app.py` |
| API错误 | 密钥无效 | 更新 `.env` 中的 API Key |
| RAG无记录 | 知识库未初 | Run `ingest_to_db.py` |
| 视频卡顿 | 分析频率过高 | 增加 `setInterval` 时间 |

**详见：** [QUICKSTART.md - 故障排除](./QUICKSTART.md#-快速故障排除)

---

## 🔐 安全建议

⚠️ **生产环境必读**

- ✅ 使用 `.env` 管理敏感信息
- ✅ 添加 `.env` 到 `.gitignore`
- ✅ 启用 HTTPS 加密传输
- ✅ 实施用户身份认证
- ✅ 限制 API 调用频率
- ✅ 定期备份知识库数据

---

## 📚 详细文档

| 文档 | 内容 |
|-----|------|
| [QUICKSTART.md](./QUICKSTART.md) | 5分钟快速开始 |
| [backend/README.md](./backend/README.md) | 详细部署和API文档 |
| [SYSTEM_ARCHITECTURE.md](./SYSTEM_ARCHITECTURE.md) | 系统设计和集成说明 |
| [FAQ](./backend/README.md#-故障排除) | 常见问题解答 |

---

## 🤝 贡献指南

欢迎 Issues 和 Pull Requests！

**贡献方向：**
- 🐛 Bug 修复
- ✨ 新功能开发
- 📖 文档完善
- 🎨 UI 改进
- 🚀 性能优化

---

## 📊 项目动态

- ✅ Web UI 界面完成
- ✅ 后端 API 接口完成
- ✅ RAG 知识问答集成
- ✅ Gemini Vision 实时分析
- 🔄 加深主题适配优化中...
- ⏳ WebSocket 实时通信（计划中）
- ⏳ 管理后台仪表盘（计划中）

---

## 📞 技术支持

### 官方资源
- 📖 [Gemini API 文档](https://ai.google.dev/docs)
- 📘 [Flask 官方文档](https://flask.palletsprojects.com/)
- 📗 [LangChain 文档](https://python.langchain.com/)
- 📕 [Chroma 向量数据库](https://www.trychroma.com/)

### 获取帮助
1. 查看 [QUICKSTART.md 故障排除部分](./QUICKSTART.md#-快速故障排除)
2. 阅读 [backend/README.md FAQ](./backend/README.md#-故障排除)
3. 检查浏览器控制台错误 (F12)
4. 查看后端服务的日志输出

---

## 📄 许可证

MIT License - 详见 [LICENSE](./LICENSE)

---

## 👨‍💼 作者

维护者：CraneSafe AI 开发团队

---

## 🎯 下一步

已成功部署？🎉 

现在你可以：
1. ✅ 上传实际的起重机视频
2. ✅ 扩展知识库数据
3. ✅ 自定义安全规则
4. ✅ 集成到监控系统
5. ✅ 开发移动应用

**[详见：快速启动下一步](./QUICKSTART.md#进阶配置)**

---

**最后更新：2024年1月**

```
中文 | English (coming soon)
```

