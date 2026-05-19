"""
RAG 知识问答服务 - 基于RAG_project的实现
"""
import os
import time

# 配置 HuggingFace 国内镜像（优先级最高）
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

from openai import OpenAI
from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

# 加载环境变量
load_dotenv()
client = OpenAI(
    api_key=os.environ.get('DASHSCOPE_API_KEY'),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
)  # 使用阿里巴巴千问大模型

class RAGService:
    def __init__(self, chroma_db_path="./chroma_db"):
        """初始化RAG服务"""
        print("正在初始化RAG服務...")
        try:
            self.embeddings = HuggingFaceEmbeddings(
                model_name="shibing624/text2vec-base-chinese"
            )
            self.vector_db = Chroma(
                persist_directory=chroma_db_path, 
                embedding_function=self.embeddings
            )
            print("✓ RAG服務初始化成功")
        except Exception as e:
            print(f"✗ RAG服務初始化失败: {e}")
            raise

    def get_answer(self, query: str) -> dict:
        """
        通过RAG获取答案
        
        Args:
            query: 用户问题
            
        Returns:
            {
                'answer': 回答文本,
                'sources': 参考来源列表,
                'confidence': 置信度,
                'response_time': 处理耗时（秒）
            }
        """
        start_time = time.time()  # 记录开始时间
        
        try:
            # 检索最相关的5条知识
            docs = self.vector_db.similarity_search(query, k=5)
            
            # 如果直接搜索无结果，尝试关键词分解
            if not docs:
                print(f"⚠️ 初始搜索无结果，尝试关键词搜索: {query}")
                # 简化查询，去除常见的前缀后缀
                keywords = query.replace("关于", "").replace("的规定有哪些？", "").replace("什么是", "").strip()
                if keywords and keywords != query and len(keywords) > 2:
                    docs = self.vector_db.similarity_search(keywords, k=5)
            
            # 如果还是没有结果，尝试单字搜索或短语搜索
            if not docs:
                print(f"⚠️ 关键词搜索无结果，尝试短语分割: {query}")
                # 尝试取前几个字
                short_query = query[:6]
                if short_query:
                    docs = self.vector_db.similarity_search(short_query, k=5)
            
            if not docs:
                elapsed_time = time.time() - start_time
                return {
                    'answer': '知识库暂无相关记录。请尝试：\n• 使用更简洁的关键词\n• 查看建议问题\n• 咨询安全管理员',
                    'sources': [],
                    'confidence': 0.0,
                    'response_time': round(elapsed_time, 2)
                }
            
            # 组合上下文（使用前3条最相关的文档）
            context_list = []
            sources = []
            for d in docs[:3]:  # 只用前3条
                source = d.metadata.get('source', '未知文件')
                sources.append(source)
                context_list.append(f"【参考来源: {source}】\n内容: {d.page_content}")
            
            context_text = "\n\n".join(context_list)
            
            # 与 rag_qwen_final.py 一致的系统提示词
            system_prompt = """你是一名专业的起重机安全工程师。请根据提供的规程和案例回答用户问题。
要求：
1. 回答必须严谨，基于参考资料。
2. 资料中如果没有，请回答"知识库暂无记录"，不要误导用户。
3. 必须在回答中指明你参考了哪个文件。"""

            user_prompt = f"""【参考资料】:
{context_text}

【用户问题】:
{query}"""
            
            # 调用千问API - 使用 system 和 user 消息角色
            response = client.chat.completions.create(
                model="qwen3.5-flash",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                top_p=0.95
            )
            
            elapsed_time = time.time() - start_time  # 计算耗时
            
            return {
                'answer': response.choices[0].message.content,
                'sources': list(set(sources)),  # 去重
                'confidence': 0.85 if docs else 0.0,
                'response_time': round(elapsed_time, 2)  # 添加响应时间
            }
            
        except Exception as e:
            elapsed_time = time.time() - start_time
            print(f"❌ RAG查询错误: {e}")
            import traceback
            traceback.print_exc()
            return {
                'answer': f'系统出错：{str(e)}',
                'sources': [],
                'confidence': 0.0,
                'response_time': round(elapsed_time, 2)
            }


# 全局RAG服务实例
try:
    rag_service = RAGService(chroma_db_path="./chroma_db")
except Exception as e:
    print(f"⚠️ 警告：未能连接到RAG数据库: {e}")
    print("   请确保 chroma_db 文件夹存在于当前目录")
    rag_service = None
