// ==================== 视频轮换管理 ====================
const videoPlaylist = [
    'video/车间危险作业视频.mp4',
    'video/违规作业视频2.mp4'
];
let currentVideoIndex = 0;
let currentSafetyLevel = 'safe';  // 跟踪当前安全等级

function switchVideo() {
    // 切换到下一个视频
    currentVideoIndex = (currentVideoIndex + 1) % videoPlaylist.length;
    const videoPlayer = document.getElementById('video-player');
    const sourceElement = videoPlayer.querySelector('source');
    
    sourceElement.src = videoPlaylist[currentVideoIndex];
    videoPlayer.load();
    videoPlayer.play();
    
    console.log(`✓ 已切换到视频 ${currentVideoIndex + 1}/${videoPlaylist.length}: ${videoPlaylist[currentVideoIndex]}`);
}

// 更新视频警报光圈
function updateAlertGlow(safetyLevel) {
    currentSafetyLevel = safetyLevel;
    const glowElement = document.getElementById('alert-glow');
    
    if (!glowElement) return;
    
    // 移除之前的类
    glowElement.classList.remove('alert-glow-safe', 'alert-glow-warning', 'alert-glow-danger');
    
    // 添加新的类
    switch(safetyLevel) {
        case 'safe':
            glowElement.classList.add('alert-glow-safe');
            break;
        case 'warning':
            glowElement.classList.add('alert-glow-warning');
            break;
        case 'danger':
            glowElement.classList.add('alert-glow-danger');
            break;
        default:
            glowElement.classList.add('alert-glow-safe');
    }
}

// ==================== 主题切换功能 ====================
function initTheme() {
    const savedTheme = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-theme', savedTheme);
    const themeToggle = document.getElementById('themeToggle');
    if (themeToggle) {
        themeToggle.checked = savedTheme === 'dark';
    }
}

function toggleTheme() {
    const isDark = themeToggle.checked;
    const newTheme = isDark ? 'dark' : 'light';
    
    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
}

// 初始化主题
initTheme();

// 绑定切换按钮事件
const themeToggle = document.getElementById('themeToggle');
if (themeToggle) {
    themeToggle.addEventListener('change', toggleTheme);
}

// 时间更新
function updateTime() {
    const now = new Date();
    document.getElementById('current-time').innerText = now.toLocaleString();
}
setInterval(updateTime, 1000);
updateTime();

// ==================== RAG 知识问答 ====================
const chatForm = document.getElementById('chat-form');
const chatMessages = document.getElementById('chat-messages');
const userInput = document.getElementById('user-input');

const API_URL = 'http://localhost:5000/api';
let lastQuery = null;  // 保存最后一个查询，用于重试

function appendMessage(role, text, metadata = {}) {
    const wrapper = document.createElement('div');
    wrapper.className = `flex ${role === 'user' ? 'justify-end' : 'justify-start'} message-wrapper`;
    wrapper.id = `msg-${Date.now()}`;
    
    const bubble = document.createElement('div');
    const baseClasses = `max-w-[85%] p-3 rounded-2xl text-xs leading-relaxed`;
    
    if (role === 'user') {
        bubble.className = `${baseClasses} bg-blue-600 text-white rounded-tr-none shadow-lg`;
        bubble.innerText = text;
    } else {
        // Bot 消息气泡 - 添加悬浮效果类名
        bubble.className = `${baseClasses} bg-white/5 text-gray-300 rounded-tl-none bot-message-bubble`;
        
        let content = '';
        
        // 格式化答案，支持换行、加粗、列表等
        content = text
            .replace(/【([^】]+)】/g, '<strong class="text-blue-300">【$1】</strong>')
            .replace(/（([^）]+)）/g, '<em class="text-gray-400">（$1）</em>')
            .replace(/\n/g, '<br>');
        
        let sourceHtml = '';
        if (metadata.sources && metadata.sources.length > 0) {
            sourceHtml = `
                <div class="mt-2 pt-2 border-t border-gray-500">
                    <div class="text-[10px] text-gray-400 flex items-center gap-1">
                        <i class="fas fa-book"></i> 
                        <span>参考: ${metadata.sources.join(', ')}</span>
                    </div>
                    <div class="text-[9px] text-gray-500 mt-1 flex items-center gap-2">
                        ${metadata.confidence ? `<span>可信度: ${(metadata.confidence * 100).toFixed(0)}%</span>` : ''}
                        ${metadata.response_time ? `<span class="text-blue-400">⏱️ ${metadata.response_time}s</span>` : ''}
                    </div>
                </div>
            `;
        }
        
        bubble.innerHTML = content + sourceHtml;

        // 添加按钮容器
        const copyContainer = document.createElement('div');
        copyContainer.className = 'copy-button-container';

        // 检索详情按钮
        if (metadata.retrieved_docs && metadata.retrieved_docs.length > 0) {
            const detailBtn = document.createElement('button');
            detailBtn.className = 'copy-btn';
            detailBtn.innerHTML = '<i class="fas fa-search"></i>';
            detailBtn.type = 'button';
            detailBtn.title = '查看检索内容';
            detailBtn.style.marginRight = '4px';
            detailBtn.onclick = (e) => {
                e.preventDefault();
                e.stopPropagation();
                const existing = bubble.querySelector('.retrieved-docs-panel');
                if (existing) {
                    existing.remove();
                    return;
                }
                const panel = document.createElement('div');
                panel.className = 'retrieved-docs-panel';
                panel.style.cssText = 'margin-top:8px;padding:8px;border-top:1px solid rgba(255,255,255,0.1);max-height:240px;overflow-y:auto;';
                let panelHtml = '<div style="font-size:10px;color:#a78bfa;margin-bottom:6px;font-weight:bold;"><i class="fas fa-database"></i> RAG 检索到的 5 条内容</div>';
                metadata.retrieved_docs.forEach(doc => {
                    panelHtml += `
                        <div style="margin-bottom:6px;padding:6px;background:rgba(255,255,255,0.03);border-radius:6px;border-left:2px solid rgba(139,92,246,0.5);">
                            <div style="font-size:9px;color:#818cf8;margin-bottom:2px;">[${doc.index}] ${doc.source} <span style="color:#34d399;">${doc.score ? (doc.score * 100).toFixed(1) + '%' : ''}</span></div>
                            <div style="font-size:10px;color:#9ca3af;line-height:1.4;">${doc.content.replace(/\n/g, ' ')}</div>
                        </div>`;
                });
                panel.innerHTML = panelHtml;
                bubble.appendChild(panel);
            };
            copyContainer.appendChild(detailBtn);
        }

        // 复制按钮
        const copyBtn = document.createElement('button');
        copyBtn.className = 'copy-btn';
        copyBtn.innerHTML = '<i class="fas fa-copy"></i>';
        copyBtn.type = 'button';
        copyBtn.title = '复制';
        copyBtn.onclick = (e) => {
            e.preventDefault();
            e.stopPropagation();
            
            // 提取纯文本内容（不包括HTML标签和元数据）
            const plainText = text
                .replace(/【([^】]+)】/g, '【$1】')
                .replace(/（([^）]+)）/g, '（$1）')
                .split('参考:')[0] // 去掉参考部分
                .trim();
            
            // 复制到剪贴板
            navigator.clipboard.writeText(plainText).then(() => {
                // 显示复制成功提示
                const successTip = document.createElement('div');
                successTip.className = 'copy-success-tip';
                successTip.innerHTML = '<i class="fas fa-check"></i> 已复制';
                copyContainer.appendChild(successTip);
                
                // 按钮按下效果
                copyBtn.innerHTML = '<i class="fas fa-check"></i>';
                copyBtn.style.background = 'rgba(34, 197, 94, 0.25)';
                copyBtn.style.borderColor = 'rgba(34, 197, 94, 0.5)';
                copyBtn.style.color = '#86efac';
                
                // 2秒后恢复按钮状态
                setTimeout(() => {
                    copyBtn.innerHTML = '<i class="fas fa-copy"></i>';
                    copyBtn.style.background = '';
                    copyBtn.style.borderColor = '';
                    copyBtn.style.color = '';
                    if (successTip.parentNode) {
                        successTip.remove();
                    }
                }, 2000);
            }).catch(err => {
                console.error('复制失败:', err);
                copyBtn.innerHTML = '<i class="fas fa-exclamation"></i>';
            });
        };
        
        copyContainer.appendChild(copyBtn);
        bubble.appendChild(copyContainer);
    }
    
    wrapper.appendChild(bubble);
    chatMessages.appendChild(wrapper);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    return wrapper;
}

function addLoadingMessage() {
    const wrapper = document.createElement('div');
    wrapper.className = 'flex justify-start message-wrapper loading';
    wrapper.id = 'loading-message';
    
    const bubble = document.createElement('div');
    bubble.className = 'max-w-[85%] p-3 rounded-2xl rounded-tl-none bg-white/5 text-gray-300 text-xs';
    bubble.innerHTML = `
        <div class="flex items-center gap-2">
            <span class="loading-dot"></span>
            <span class="loading-dot"></span>
            <span class="loading-dot"></span>
            <span class="text-gray-400 ml-1">正在检索知识库...</span>
        </div>
    `;
    
    wrapper.appendChild(bubble);
    chatMessages.appendChild(wrapper);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    return wrapper;
}

function removeLoadingMessage() {
    const loading = document.getElementById('loading-message');
    if (loading) loading.remove();
}

chatForm.onsubmit = async (e) => {
    e.preventDefault();
    const text = userInput.value.trim();
    if (!text) return;

    lastQuery = text;  // 保存查询
    
    // 显示用户消息
    appendMessage('user', text);
    userInput.value = '';
    userInput.focus();

    // 显示加载状态
    addLoadingMessage();
    
    try {
        // 调用RAG问答API  
        const response = await fetch(`${API_URL}/qa/ask`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ question: text }),
            timeout: 30000
        });
        
        removeLoadingMessage();
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.message || `请求失败 (${response.status})`);
        }
        
        const data = await response.json();
        
        if (data.success) {
            appendMessage('bot', data.answer, {
                sources: data.sources,
                confidence: data.confidence,
                response_time: data.response_time,
                retrieved_docs: data.retrieved_docs
            });
            // 更新AI日志
            addAiLog('normal', `✅ 已回答问题 (检索时间: ${new Date(data.timestamp).toLocaleTimeString()})`);
        } else {
            removeLoadingMessage();
            const msg = data.message || '无法获取答案';
            appendMessage('bot', `⚠️ ${msg}`);
            addAiLog('warning', `问答失败: ${msg}`);
        }
        
    } catch (error) {
        removeLoadingMessage();
        
        let errorMsg = '连接失败';
        if (error.message.includes('fetch')) {
            errorMsg = '无法连接到服务器，请确保后端已启动';
        } else if (error.message.includes('timeout')) {
            errorMsg = '请求超时，请稍后重试';
        } else {
            errorMsg = error.message;
        }
        
        const msgWrapper = appendMessage('bot', `❌ ${errorMsg}`);
        
        // 添加重试按钮
        const retryBtn = document.createElement('button');
        retryBtn.className = 'text-[9px] mt-2 bg-red-500/20 hover:bg-red-500/30 text-red-300 px-2 py-1 rounded transition-colors mr-10';
        retryBtn.innerHTML = '<i class="fas fa-redo"></i> 重试';
        retryBtn.onclick = () => {
            userInput.value = lastQuery;
            chatForm.dispatchEvent(new Event('submit'));
        };
        msgWrapper.querySelector('div:last-child').appendChild(retryBtn);
        
        console.error('RAG API错误:', error);
        addAiLog('error', `问答异常: ${errorMsg}`);
    }
};

function quickAsk(term) {
    userInput.value = "关于" + term + "的规定有哪些？";
    chatForm.dispatchEvent(new Event('submit'));
}

function clearChat() {
    // 保留欢迎消息，清除其他
    const messages = chatMessages.querySelectorAll('.message-wrapper');
    messages.forEach((msg, index) => {
        if (index > 0) msg.remove();  // 保留第一条（欢迎消息）
    });
    userInput.value = '';
    userInput.focus();
    lastQuery = null;
    addAiLog('normal', '✓ 对话历史已清空');
}

// 复制初始欢迎消息
function copyInitialMessage(event) {
    event.preventDefault();
    event.stopPropagation();
    
    const initialText = `👋 您好！我是起重机安全助手。您可以询问我关于：
• 操作规范和安全规程
• 风速、载重等限制条件
• 突发情况处理方法
• 设备维护保养知识`;
    
    navigator.clipboard.writeText(initialText).then(() => {
        // 获取复制按钮
        const copyBtn = event.target.closest('.copy-btn');
        const copyContainer = copyBtn.closest('.copy-button-container');
        
        // 显示复制成功提示
        const successTip = document.createElement('div');
        successTip.className = 'copy-success-tip';
        successTip.innerHTML = '<i class="fas fa-check"></i> 已复制';
        copyContainer.appendChild(successTip);
        
        // 按钮变色
        copyBtn.innerHTML = '<i class="fas fa-check"></i>';
        copyBtn.style.background = 'rgba(34, 197, 94, 0.25)';
        copyBtn.style.borderColor = 'rgba(34, 197, 94, 0.5)';
        copyBtn.style.color = '#86efac';
        
        // 2秒后恢复
        setTimeout(() => {
            copyBtn.innerHTML = '<i class="fas fa-copy"></i>';
            copyBtn.style.background = '';
            copyBtn.style.borderColor = '';
            copyBtn.style.color = '';
            if (successTip.parentNode) {
                successTip.remove();
            }
        }, 2000);
    }).catch(err => {
        console.error('复制失败:', err);
    });
}

// 支持 Shift+Enter 多行输入
userInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        chatForm.dispatchEvent(new Event('submit'));
    }
});

// ==================== 视频安全分析 ====================
const aiLog = document.getElementById('ai-log');
let analysisEnabled = true;
let isAnalyzing = false;  // 标记当前是否正在分析
let analysisInterval = null;

function toggleAnalysis() {
    analysisEnabled = !analysisEnabled;
    const btn = document.getElementById('pauseBtn');
    const status = document.getElementById('analysis-status');

    if (analysisEnabled) {
        btn.innerHTML = '<i class="fas fa-pause"></i> 暂停';
        btn.className = 'px-2 py-0.5 text-[10px] rounded transition-all bg-orange-500/20 text-orange-300 border border-orange-500/30 hover:bg-orange-500/40';
        status.textContent = 'qwen-vision 已启动';
        status.className = 'text-[10px] bg-purple-500/20 text-purple-300 px-2 py-0.5 rounded';
        addAiLog('normal', '▶️ 视觉分析已恢复');
    } else {
        btn.innerHTML = '<i class="fas fa-play"></i> 恢复';
        btn.className = 'px-2 py-0.5 text-[10px] rounded transition-all bg-green-500/20 text-green-300 border border-green-500/30 hover:bg-green-500/40';
        status.textContent = 'qwen-vision 已暂停';
        status.className = 'text-[10px] bg-gray-500/20 text-gray-400 px-2 py-0.5 rounded';
        addAiLog('normal', '⏸️ 视觉分析已暂停');
    }
}

function addAiLog(type, message) {
    const time = new Date().toLocaleTimeString('zh-CN', { hour12: false });
    const div = document.createElement('div');
    div.className = 'flex gap-2';
    
    let typeLabel = '📊 分析';
    let typeColor = 'text-green-400';
    
    if (type === 'warning') {
        typeLabel = '⚠️ 警告';
        typeColor = 'text-orange-400';
    } else if (type === 'danger') {
        typeLabel = '🚨 危险';
        typeColor = 'text-red-400';
    } else if (type === 'error') {
        typeLabel = '❌ 错误';
        typeColor = 'text-red-500';
    } else if (type === 'normal') {
        typeLabel = 'ℹ️ 信息';
        typeColor = 'text-blue-400';
    }
    
    div.innerHTML = `
        <span class="text-gray-500 font-mono text-[10px]">[${time}]</span>
        <p><span class="${typeColor} font-bold">${typeLabel}</span> ${message}</p>
    `;
    aiLog.appendChild(div);
    aiLog.scrollTop = aiLog.scrollHeight;
}

// 顺序分析视频帧的函数
async function analyzeVideoFrame() {
    if (!analysisEnabled) return;
    
    // 如果正在分析，跳过本次调用
    if (isAnalyzing) return;
    
    try {
        // 获取视频元素
        const videoElement = document.querySelector('video');
        if (!videoElement || videoElement.paused || videoElement.ended) {
            return;
        }
        
        // 标记正在分析
        isAnalyzing = true;
        
        // 创建canvas从视频提取帧
        const canvas = document.createElement('canvas');
        canvas.width = videoElement.videoWidth;
        canvas.height = videoElement.videoHeight;
        const ctx = canvas.getContext('2d');
        ctx.drawImage(videoElement, 0, 0);
        
        // 转换为base64并发送分析请求
        const imageBase64 = await canvasToBase64(canvas);
        
        try {
            const response = await fetch(`${API_URL}/video/analyze/realtime`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    image: imageBase64
                }),
                timeout: 30000
            });
            
            if (response.ok) {
                const data = await response.json();
                
                if (data.success) {
                    // 更新警报光圈
                    updateAlertGlow(data.safety_level || 'safe');
                    
                    // 根据安全等级添加日志
                    const safetyMsg = data.violations ? data.violations.join('; ') : '无明显隐患';
                    
                    if (data.safety_level === 'danger') {
                        addAiLog('danger', `🚨 危险: ${safetyMsg} (${data.response_time}s)`);
                    } else if (data.safety_level === 'warning') {
                        addAiLog('warning', `⚠️ 警告: ${safetyMsg} (${data.response_time}s)`);
                    }
                    // safe 级别不输出日志，避免刷屏
                }
            }
        } catch (error) {
            console.error('视频分析请求错误:', error);
            addAiLog('error', '分析请求失败: ' + error.message);
        } finally {
            // 分析完成，重置标记
            isAnalyzing = false;
        }
        
    } catch (error) {
        console.error('帧提取错误:', error);
        isAnalyzing = false;
    }
}

// Canvas转换为base64
function canvasToBase64(canvas) {
    return new Promise((resolve) => {
        canvas.toBlob((blob) => {
            const reader = new FileReader();
            reader.onloadend = () => {
                // 提取base64部分（去掉data:image/jpeg;base64,前缀）
                resolve(reader.result.split(',')[1]);
            };
            reader.readAsDataURL(blob);
        }, 'image/jpeg', 0.8);
    });
}

// ==================== 仿真启动 ====================
async function startSimulation() {
    const simBtn = document.getElementById('simBtn');
    const icon = simBtn.querySelector('i');
    const label = simBtn.querySelector('span');

    try {
        // 按钮加载状态
        icon.className = 'fas fa-spinner fa-spin';
        label.textContent = '启动中...';
        simBtn.disabled = true;

        const response = await fetch(`${API_URL}/simulation/start`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });

        const data = await response.json();

        if (data.success) {
            if (data.simulation_running && data.message === '仿真已在运行中') {
                icon.className = 'fas fa-sync-alt fa-spin';
                label.textContent = '仿真运行中';
                simBtn.className = 'flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-bold transition-all bg-yellow-600/20 text-yellow-400 border border-yellow-500/30';
                addAiLog('normal', 'ℹ️ 仿真已在运行中');
            } else {
                icon.className = 'fas fa-check';
                label.textContent = '仿真运行中';
                simBtn.className = 'flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-bold transition-all bg-yellow-600/20 text-yellow-400 border border-yellow-500/30';
                addAiLog('normal', '🚀 桥式起重机仿真已启动');
            }
        } else {
            icon.className = 'fas fa-exclamation-triangle';
            label.textContent = '启动失败';
            simBtn.className = 'flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-bold transition-all bg-red-600/20 text-red-400 border border-red-500/30';
            const errorDetail = data.error ? `\n${data.error}` : '';
            addAiLog('error', `仿真启动失败: ${data.message}${errorDetail}`);

            // 3秒后恢复按钮
            setTimeout(() => {
                icon.className = 'fas fa-play';
                label.textContent = '启动仿真';
                simBtn.className = 'flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-bold transition-all bg-emerald-600/20 text-emerald-400 border border-emerald-500/30 hover:bg-emerald-600/40 hover:border-emerald-400/60';
                simBtn.disabled = false;
            }, 3000);
        }
    } catch (error) {
        icon.className = 'fas fa-exclamation-triangle';
        label.textContent = '连接失败';
        simBtn.className = 'flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-bold transition-all bg-red-600/20 text-red-400 border border-red-500/30';
        addAiLog('error', `仿真启动失败: ${error.message}`);

        setTimeout(() => {
            icon.className = 'fas fa-play';
            label.textContent = '启动仿真';
            simBtn.className = 'flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-bold transition-all bg-emerald-600/20 text-emerald-400 border border-emerald-500/30 hover:bg-emerald-600/40 hover:border-emerald-400/60';
            simBtn.disabled = false;
        }, 3000);
    }
}

// 轮询仿真状态
async function checkSimulationStatus() {
    const simBtn = document.getElementById('simBtn');
    if (!simBtn) return;

    try {
        const response = await fetch(`${API_URL}/simulation/status`);
        const data = await response.json();

        const icon = simBtn.querySelector('i');
        const label = simBtn.querySelector('span');

        if (!data.simulation_running) {
            // 仿真已停止，重置按钮
            icon.className = 'fas fa-play';
            label.textContent = '启动仿真';
            simBtn.className = 'flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-bold transition-all bg-emerald-600/20 text-emerald-400 border border-emerald-500/30 hover:bg-emerald-600/40 hover:border-emerald-400/60';
            simBtn.disabled = false;
        }
    } catch (error) {
        // 后端不可用时忽略
    }
}

// 每5秒检查一次仿真状态
setInterval(checkSimulationStatus, 5000);

// 检查后端连接状态
async function checkBackendStatus() {
    try {
        const response = await fetch(`${API_URL}/health`);
        const data = await response.json();
        console.log('✓ 后端服务已连接:', data);
        addAiLog('normal', '🟢 后端服务已连接');
    } catch (error) {
        console.warn('✗ 后端服务未连接:', error.message);
        addAiLog('error', '🔴 后端服务离线，请启动: python backend/app.py');
        analysisEnabled = false;
    }
}

// 启动定期视频分析（每3秒检查一次，但只在未分析时执行）
// 实际分析间隔 = 检查间隔 + 分析响应时间
setInterval(() => {
    if (analysisEnabled && !isAnalyzing) {
        analyzeVideoFrame();
    }
}, 3000);

// 页面加载时检查后端状态
window.addEventListener('load', () => {
    setTimeout(checkBackendStatus, 500);
    updateAlertGlow('safe');  // 初始化光圈为安全绿色
    addAiLog('normal', '✓ 系统已初始化，等待视频播放...');
});
