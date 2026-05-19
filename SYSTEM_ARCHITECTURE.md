"""
CraneSafe AI 系统架构和集成指南
"""

# 系统架构概图
"""
┌─────────────────────────────────────────────────────────────┐
│                     Web 前端 (浏览器)                        │
│  ├─ index.html (HTML结构)                                   │
│  ├─ styles.css (样式 - 支持浅色/深色主题)                    │
│  └─ script.js (客户端逻辑)                                  │
│     ├─ RAG 问答集成                                        │
│     └─ 视频分析集成                                        │
└────────────┬──────────────────────────────────────────────┘
             │
             │ HTTP/REST API
             │
┌────────────▼──────────────────────────────────────────────┐
│               Flask 后端服务 (Python)                     │
│  ├─ app.py (主应用程序)                                   │
│  │  ├─ /api/qa/ask (RAG知识问答)                          │
│  │  ├─ /api/video/analyze/* (视频分析)                    │
│  │  └─ /api/health (健康检查)                             │
│  ├─ rag_service.py                                       │
│  │  └─ RAGService 类                                     │
│  └─ video_analyzer.py                                    │
│     └─ VideoAnalyzer 类                                  │
└────────────┬──────────────────────────────────────────────┘
             │
             ├─────────┬──────────────┐
             │         │              │
             ▼         ▼              ▼
        ┌────────┐ ┌────────┐  ┌──────────┐
        │Gemini  │ │Chroma  │  │本地文件  │
        │ API    │ │ Vector │  │系统      │
        │        │ │   DB   │  │          │
        │Vision  │ └────────┘  └──────────┘
        │ & Text │
        └────────┘
"""

# 数据流详解
"""
=== RAG 知识问答流程 ===

1. 用户在前端输入问题
   └─> script.js (chatForm.onsubmit)

2. 前端调用 /api/qa/ask 接口
   └─> POST /api/qa/ask
       Body: {"question": "用户问题"}

3. 后端 RAGService 处理
   └─> rag_service.py (get_answer方法)
       ├─ 步骤1：向量化用户问题
       ├─ 步骤2：在Chroma数据库中检索相似文档
       ├─ 步骤3：构建Prompt，包含检索到的上下文
       └─ 步骤4：调用Gemini API生成答案

4. Gemini API 返回答案
   └─> Google Gemini Large Language Model
       ├─ 输入：用户问题 + 检索到的参考资料
       └─ 输出：专业的安全知识答答

5. 后端返回结果给前端
   └─> Response JSON:
       {
           "answer": "根据规程...",
           "sources": ["参考文件"],
           "confidence": 0.85
       }

6. 前端显示答案和参考来源
   └─> appendMessage('bot', answer, {sources: ...})


=== 视频实时安全分析流程 ===

1. 前端定期从视频元素提取帧（每5秒一次）
   └─> analyzeVideoFrame()
       ├─ 从 <video> 元素读取当前帧
       ├─ 使用 Canvas 提取像素数据
       └─ 转换为 JPEG 并编码为 Base64

2. 前端调用分析API
   └─> POST /api/video/analyze/realtime
       Body: {"image": "base64编码数据"}

3. 后端 VideoAnalyzer 处理
   └─> video_analyzer.py (analyze_realtime_stream方法)
       ├─ 步骤1：解码 Base64 图像数据
       ├─ 步骤2：构建分析Prompt
       └─ 步骤3：调用 Gemini Vision API

4. Gemini Vision API 分析
   └─> Google Gemini Vision Model
       ├─ 输入：原始图像 + 分析指令
       ├─ 检测项：
       │  ├─ 人员安全帽佩戴情况
       │  ├─ 危险区域入侵
       │  └─ 违规站位
       └─ 输出：安全等级 (safe/warning/danger)

5. 後端返回分析结果
   └─> Response JSON:
       {
           "safety_level": "safe|warning|danger",
           "analysis": "分析描述",
           "confidence": 0.85
       }

6. 前端根据结果更新AI日志
   └─> addAiLog(type, message)
       ├─ 安全 (safe): 可能不记录
       ├─ 警告 (warning): 黄色警告
       └─ 危险 (danger): 红色紧急告警
"""

# 项目目录结构
"""
CraneSafe/
├── index.html              # 前端主页面
├── styles.css              # 样式表（支持浅/深主题）
├── script.js               # 客户端逻辑
├── video/                  # 视频文件
│   └── 车间危险作业视频.mp4
└── backend/                # 后端服务★★★
    ├── app.py              # Flask主应用
    ├── rag_service.py      # RAG服务模块
    ├── video_analyzer.py   # 视频分析模块
    ├── requirements.txt    # Python依赖
    ├── .env                # 环保变量配置（需手动创建）
    ├── .env.example        # 配置模板
    ├── README.md           # 部署指南
    ├── start.bat          # Windows启动脚本
    └── start.sh           # Linux/Mac启动脚本

RAG_project/               # 知识库项目
├── chroma_db/             # 向量数据库★关键
├── rag_gemini_final.py    # RAG实现（已集成到后端）
├── ingest_to_db.py        # 数据库构建脚本
└── data/                  # 原始数据
"""

# 关键配置说明
"""
=== 环境变量配置 (.env) ===

GEMINI_API_KEY=sk-xxx...xxx
├─ 用途：调用Google Gemini API
├─ 获取：https://ai.google.dev/
├─ 重要：不要提交到Git，添加到.gitignore

CHROMA_DB_PATH=../RAG_project/chroma_db
├─ 用途：向量数据库位置
├─ 说明：相对于backend/目录的路径
└─ 备注：必须已执行 ingest_to_db.py

FLASK_ENV=development
├─ 本地开发：development
└─ 生产环境：production

FLASK_DEBUG=True
├─ 开发时启用自动重载
└─ 生产环境改为 False
"""

# API快速参考
"""
=== 常用API调用示例 ===

1. 检查后端服务健康状态
   curl http://localhost:5000/api/health

2. 提交问题
   curl -X POST http://localhost:5000/api/qa/ask \
     -H "Content-Type: application/json" \
     -d '{"question":"五级大风操作规范"}'

3. 提交视频帧分析（Base64编码）
   curl -X POST http://localhost:5000/api/video/analyze/realtime \
     -H "Content-Type: application/json" \
     -d '{"image":"iVBORw0KGgoAAAANS..."}'

4. 获取分析历史
   curl http://localhost:5000/api/video/history?limit=20
"""

# RAG系统说明
"""
=== RAG (Retrieval-Augmented Generation) 工作原理 ===

RAG = 检索 + 生成

1. 检索阶段 (Retrieval)
   └─ 用户问题 → 向量化 → Chroma向量数据库 → 相似文档检索
      
      示例：
      用户问题："五级大风怎么办？"
      ↓ 向量化 (text2vec-base-chinese)
      向量：[0.42, 0.85, 0.12, ...]
      ↓ 检索相似文档
      结果：[
        "【起重机械安全技术规程】风速>13.8m/s时必须停止作业",
        "【安全操作手册】6级大风禁止吊装操作",
        "【事故案例】某起重机在高风速下倾覆"
      ]

2. 生成阶段 (Generation)
   └─ 检索结果 + 用户问题 → LLM → 答案生成
      
      Prompt构建：
      ├─ System: "你是起重机安全专家..."
      ├─ Context: "【参考资料】...(检索到的文档)..."
      └─ User: "用户的问题"
      ↓ Gemini API
      Output: "根据规程，风速超过13.8m/s时..."

3. 知识库来源
   └─ RAG_project/data/ 中的安全文档
      └─ 已通过 ingest_to_db.py 向量化存储
      └─ 存储在 Chroma 向量数据库中
      └─ 支持快速相似度检索

优势：
├─ ✓ 回答基于最新知识库，不会过时
├─ ✓ 可以引用参考文献，增加可信度
├─ ✓ 减少LLM幻觉（虚构信息）
└─ ✓ 成本低（减少API调用）
"""

# 故障排查速查表
"""
=== 常见问题快速解决 ===

现象：前端显示 "🔴 后端服务离线"
原因 1：后端未启动
  → 解决：python backend/app.py

原因 2：CORS 跨域错误
  → 原因：前端和后端端口不同
  → 解决：检查 script.js 中 API_URL 是否为 http://localhost:5000

原因 3：防火墙阻挡
  → 解决：允许 localhost:5000 通过防火墙

现象：RAG 回答 "知识库暂无记录"
原因 1：Chroma 数据库未初始化
  → 解决：python ../RAG_project/ingest_to_db.py

原因 2：数据库路径错误
  → 检查：.env 中 CHROMA_DB_PATH 配置
  → 确认：路径是否存在

现象：Gemini API 报错
原因 1：API Key 无效
  → 解决：使用最新 API Key
  → 验证：https://ai.google.dev/

原因 2：API 配额用完
  → 解决：等待配额重置或升级付费计划

现象：视频分析卡顿
原因：分析频率太高
  → 解决：在 script.js 中增加分析间隔
         setInterval(..., 10000)  // 改为10秒
"""

# 集成总结
"""
=== 整体集成总结 ===

✓ 已完成
├─ 前端Web界面（HTML/CSS/JS）
│  ├─ 浅色/深色主题切换
│  ├─ 视频播放
│  ├─ AI分析日志面板
│  └─ RAG问答交互界面
│
├─ 后端Flask服务
│  ├─ RAG知识问答 API
│  ├─ 视频安全分析 API
│  └─ 实时分析日志返回
│
└─ 第三方服务集成
   ├─ Google Gemini API (文本和视觉)
   ├─ Chroma 向量数据库
   └─ LangChain 向量化框架

🔄 工作流
1. 用户看到视频 + AI分析日志 + RAG问答系统
2. 提问 → RAG检索 → Gemini生成答案
3. 视频实时分析 → Gemini Vision检测 → 日志更新

📊 性能指标
├─ RAG 问答延迟：2-5秒 (取决于Gemini API)
├─ 视频分析延迟：3-8秒
└─ 支持并发：受 Gemini API 配额限制

🚀 部署步骤
1. 配置 .env (Gemini API Key)
2. 初始化 RAG 数据库
3. 启动后端服务
4. 在浏览器打开前端
5. 验证连接状态

📈 下一步扩展
├─ WebSocket 实时通信（替代轮询）
├─ 数据库持久化分析结果
├─ 管理后台仪表盘
├─ 多摄像头支持
└─ 与实际起重机系统集成
"""

