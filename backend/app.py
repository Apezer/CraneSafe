"""
CraneSafe 后端服务
集成视频安全分析和RAG知识问答
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import subprocess
import time
from datetime import datetime
from rag_service import rag_service
from video_analyzer import video_analyzer

# 初始化Flask应用
app = Flask(__name__)
CORS(app)

# 配置
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size

# 仿真进程管理
SIMULATION_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'Crane_simulation'))
simulation_process = None

# ==================== 健康检查 ====================
@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查端点"""
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.now().isoformat(),
        'services': {
            'rag': 'available' if rag_service else 'unavailable',
            'video_analyzer': 'available'
        }
    })

# ==================== RAG 知识问答 ====================
@app.route('/api/qa/ask', methods=['POST'])
def ask_question():
    """处理用户问题 - RAG知识问答"""
    try:
        data = request.json
        question = data.get('question', '').strip()
        
        if not question:
            return jsonify({
                'success': False,
                'message': '问题不能为空'
            }), 400
        
        if not rag_service:
            return jsonify({
                'success': False,
                'message': 'RAG服务暂不可用'
            }), 503
        
        # 获取RAG答案
        result = rag_service.get_answer(question)
        
        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'question': question,
            'answer': result['answer'],
            'sources': result['sources'],
            'confidence': result['confidence'],
            'response_time': result.get('response_time', 0),
            'retrieved_docs': result.get('retrieved_docs', [])
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

# ==================== 视频分析 ====================
@app.route('/api/video/analyze/frame', methods=['POST'])
def analyze_video_frame():
    """分析视频帧图像的安全状态"""
    try:
        # 获取上传的图像文件
        if 'file' not in request.files:
            return jsonify({
                'success': False,
                'message': '没有上传文件'
            }), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({
                'success': False,
                'message': '文件名为空'
            }), 400
        
        # 保存临时文件
        temp_dir = './temp_frames'
        os.makedirs(temp_dir, exist_ok=True)
        temp_path = os.path.join(temp_dir, file.filename)
        file.save(temp_path)
        
        try:
            # 进行安全分析
            analysis_result = video_analyzer.analyze_frame(temp_path)
            
            return jsonify({
                'success': True,
                'timestamp': analysis_result['timestamp'],
                'safety_level': analysis_result['safety_level'],
                'violations': analysis_result['violations'],
                'recommendations': analysis_result['recommendations'],
                'confidence': analysis_result['confidence']
            })
            
        finally:
            # 清理临时文件
            if os.path.exists(temp_path):
                os.remove(temp_path)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@app.route('/api/video/analyze/realtime', methods=['POST'])
def analyze_realtime_frame():
    """实时分析来自视频流的帧"""
    try:
        # 获取base64编码的图像数据
        data = request.json
        image_data = data.get('image', '').strip()
        
        if not image_data:
            return jsonify({
                'success': False,
                'message': '图像数据为空'
            }), 400
        
        # 直接将base64发送到分析器（不需要解码再编码）
        analysis_result = video_analyzer.analyze_frame(image_data)
        
        return jsonify({
            'success': True,
            'timestamp': analysis_result['timestamp'],
            'safety_level': analysis_result['safety_level'],
            'analysis': analysis_result['analysis'],
            'violations': analysis_result['violations'],
            'response_time': analysis_result['response_time'],
            'confidence': analysis_result['confidence']
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@app.route('/api/video/history', methods=['GET'])
def get_analysis_history():
    """获取视频分析历史"""
    try:
        limit = request.args.get('limit', 10, type=int)
        history = video_analyzer.get_history(limit=limit)
        
        return jsonify({
            'success': True,
            'count': len(history),
            'history': history
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

# ==================== 辅助端点 ====================
@app.route('/api/suggestions', methods=['GET'])
def get_quick_suggestions():
    """获取快速问答建议"""
    suggestions = [
        '风速限制',
        '安全帽要求',
        '危险区域定义',
        '起吊姿态',
        '紧急制动',
        '载重表',
        '五级大风规范',
        '人员进场要求'
    ]
    return jsonify({
        'success': True,
        'suggestions': suggestions
    })

# ==================== 仿真控制 ====================
@app.route('/api/simulation/start', methods=['POST'])
def start_simulation():
    """启动桥式起重机仿真"""
    global simulation_process

    # 检查是否已有仿真在运行
    if simulation_process is not None and simulation_process.poll() is None:
        return jsonify({
            'success': True,
            'message': '仿真已在运行中',
            'simulation_running': True
        })

    # 检查仿真目录是否存在
    if not os.path.isdir(SIMULATION_DIR):
        return jsonify({
            'success': False,
            'message': f'仿真目录不存在: {SIMULATION_DIR}',
            'simulation_running': False
        }), 500

    sim_script = os.path.join(SIMULATION_DIR, 'simulation.py')
    if not os.path.isfile(sim_script):
        return jsonify({
            'success': False,
            'message': 'simulation.py 不存在',
            'simulation_running': False
        }), 500

    try:
        simulation_process = subprocess.Popen(
            ['conda', 'run', '-n', 'rag_env', 'python', 'simulation.py'],
            cwd=SIMULATION_DIR,
            creationflags=subprocess.CREATE_NEW_CONSOLE
        )

        # 等待几秒，检查进程是否存活
        time.sleep(3)
        exit_code = simulation_process.poll()

        if exit_code is not None:
            simulation_process = None
            return jsonify({
                'success': False,
                'message': f'仿真启动后立即退出 (exit code: {exit_code})',
                'simulation_running': False
            }), 500

        return jsonify({
            'success': True,
            'message': '仿真已启动',
            'simulation_running': True
        })
    except Exception as e:
        simulation_process = None
        return jsonify({
            'success': False,
            'message': f'启动仿真失败: {str(e)}',
            'simulation_running': False
        }), 500

@app.route('/api/simulation/status', methods=['GET'])
def simulation_status():
    """检查仿真进程是否在运行"""
    global simulation_process
    running = simulation_process is not None and simulation_process.poll() is None
    if not running:
        simulation_process = None
    return jsonify({
        'success': True,
        'simulation_running': running
    })

# ==================== 错误处理 ====================
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'message': '端点不存在'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'success': False,
        'message': '服务器内部错误'
    }), 500

# ==================== 启动应用 ====================
if __name__ == '__main__':
    print("=" * 50)
    print("CraneSafe 后端服务启动")
    print("=" * 50)
    print("📍 API服务器运行在: http://localhost:5000")
    print("📍 API文档:")
    print("   - POST /api/qa/ask - 知识问答")
    print("   - POST /api/video/analyze/frame - 分析视频帧")
    print("   - POST /api/video/analyze/realtime - 实时分析")
    print("   - GET /api/health - 健康检查")
    print("=" * 50)
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        threaded=True
    )
