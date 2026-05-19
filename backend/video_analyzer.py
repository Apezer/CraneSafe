"""
视频安全分析服务 - 使用千问Vision进行实时安全检测
"""
import base64
import os
import time
import json
from openai import OpenAI
from dotenv import load_dotenv
from datetime import datetime

# 加载环境变量
load_dotenv()
client = OpenAI(
    api_key=os.environ.get('DASHSCOPE_API_KEY'),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
)

class VideoAnalyzer:
    """视频/图像安全分析器"""
    
    def __init__(self):
        self.analysis_history = []
        self.last_analysis_time = 0
        self.min_interval = 1  # 最小分析间隔（秒）
        
    def analyze_frame(self, image_base64: str) -> dict:
        """
        分析单帧图像的安全状态 - 使用千问视觉模型
        
        Args:
            image_base64: 图像的base64编码字符串
            
        Returns:
            {
                'timestamp': 时间戳,
                'safety_level': 'safe'/'warning'/'danger',
                'analysis': 详细分析结果,
                'violations': [违规项],
                'response_time': 响应时间（秒）,
                'confidence': 置信度
            }
        """
        try:
            start_time = time.time()
            
            # 构建分析提示词 - 指导大模型简洁输出
            prompt = """你是起重作业安全分析专家。请快速分析这张图片，仅输出：

隐患检查（3点）：
1. 是否有人员未佩戴安全帽？
2. 是否有人员在吊物下方或危险区域？
3. 吊物/吊索是否倾斜或不稳定？

判断规则：
- danger：任何严重隐患（未佩戴安全帽 或 人员在吊物下方）
- warning：仅轻微隐患（吊索轻微倾斜 或 人员靠近但距离安全）
- safe：无隐患

输出格式（仅输出以下内容，无需解释过程）：

隐患：[简洁描述，如"1.人员未戴安全帽 2.吊物下方有人" 或 "无隐患"]

{"safety_level": "safe/warning/danger", "confidence": 0.85}"""
            
            # 调用大模型API
            response = client.chat.completions.create(
                model="qwen3-vl-flash",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{image_base64}"
                                }
                            },
                            {
                                "type": "text",
                                "text": prompt
                            }
                        ]
                    }
                ]
            )
            
            elapsed_time = time.time() - start_time
            response_text = response.choices[0].message.content
            
            # 解析返回结果
            analysis_result = self._parse_analysis_response(response_text)
            
            # 构建完整结果
            result = {
                'timestamp': datetime.now().isoformat(),
                'analysis': response_text.split('{')[0].strip(),  # 获取JSON前的文本
                'response_time': round(elapsed_time, 2),
                **analysis_result
            }
            
            self.analysis_history.append(result)
            self.last_analysis_time = time.time()
            
            return result
            
        except Exception as e:
            elapsed_time = time.time() - start_time
            return {
                'timestamp': datetime.now().isoformat(),
                'safety_level': 'error',
                'analysis': f'分析出错：{str(e)}',
                'violations': [],
                'response_time': round(elapsed_time, 2),
                'confidence': 0.0
            }
    
    def _parse_analysis_response(self, response_text: str) -> dict:
        """
        解析千问模型的返回结果
        期望格式：隐患：[描述]\n\n{"safety_level": "...", "confidence": ...}
        
        Args:
            response_text: 模型返回的文本
            
        Returns:
            包含安全等级等信息的字典
        """
        try:
            # 从末尾提取 {...} 中的JSON
            json_start = response_text.rfind('{')
            json_end = response_text.rfind('}') + 1
            
            if json_start != -1 and json_end > json_start:
                json_str = response_text[json_start:json_end]
                json_data = json.loads(json_str)
                
                # 提取隐患描述部分（JSON之前的文本）
                analysis_text = response_text[:json_start].strip()
                
                return self._build_result(json_data, analysis_text)
            
            # 如果找不到JSON，返回错误
            raise ValueError("响应中未找到JSON格式的安全等级数据")
                
        except (json.JSONDecodeError, ValueError) as e:
            raise ValueError(f"无法解析模型返回结果：{str(e)}")
    
    def _build_result(self, json_data: dict, analysis_text: str) -> dict:
        """构建解析结果"""
        safety_level = json_data.get('safety_level', 'warning').lower()
        confidence = float(json_data.get('confidence', 0.5))
        
        # 验证安全等级
        if safety_level not in ['safe', 'warning', 'danger']:
            safety_level = 'warning'
        
        return {
            'safety_level': safety_level,
            'confidence': confidence,
            'violations': [analysis_text] if analysis_text else ['分析完成']
        }
    
    def get_analysis_history(self) -> list:
        """获取分析历史"""
        return self.analysis_history[-10:]  # 返回最近10条记录


# 全局分析器实例
video_analyzer = VideoAnalyzer()

