"""
桥式起重机 PyBullet 仿真 - crane5模型
通过PyBullet加载URDF模型，进行位置控制仿真

功能：
- 加载桥式起重机URDF模型
- 创建吊绳和重物物理模型
- 支持手动/自动模式控制
- 实时显示位置、速度、吊绳角度信息
"""

import pybullet as p
import pybullet_data
import time
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import math
import os
from dataclasses import dataclass
from typing import Optional, Tuple

# ============== 配置常量 ==============
@dataclass
class SimConfig:
    """仿真配置参数"""
    # 物理参数
    GRAVITY: float = -9.81
    SIM_FREQ: int = 240  # 仿真频率 Hz
    GUI_UPDATE_FREQ: int = 10  # GUI更新频率（每N帧更新一次）
    
    # 吊绳参数
    ROPE_RADIUS: float = 0.01  # 半径 1cm
    ROPE_HEIGHT: float = 2.0   # 长度 2m
    ROPE_MASS: float = 10.0    # 质量 kg
    ROPE_COLOR: Tuple[float, ...] = (0.5, 0.3, 0.1, 1)  # 褐色
    
    # 重物参数
    BALL_HALF_SIZE: float = 0.25  # 边长的一半 (0.5m/2)
    BALL_MASS: float = 100.0      # 质量 kg
    BALL_COLOR: Tuple[float, ...] = (1, 0, 0, 1)  # 红色
    
    # 控制参数
    MOTOR_FORCE: float = 100000  # 电机力 N
    MAX_VELOCITY: float = 10.0   # 最大速度 m/s
    DEFAULT_AUTO_SPEED: float = 0.1  # 默认自动模式速度 m/s
    
    # 相机参数
    CAMERA_DISTANCE: float = 15
    CAMERA_YAW: float = 45
    CAMERA_PITCH: float = -40
    CAMERA_TARGET: Tuple[float, ...] = (0, 0, 3)
    
    # URDF路径 (通过脚本目录自动计算)
    URDF_PATH: str = ""


_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_DEFAULT_URDF = os.path.join(_SCRIPT_DIR, "crane5", "urdf", "crane5.urdf")

CONFIG = SimConfig()
CONFIG.URDF_PATH = _DEFAULT_URDF

# ============== 全局状态 ==============
@dataclass
class SimState:
    """仿真状态"""
    crane_id: Optional[int] = None
    rope_id: Optional[int] = None
    ball_id: Optional[int] = None
    client: Optional[int] = None
    running: bool = True
    auto_mode: bool = False
    auto_speed_x: float = CONFIG.DEFAULT_AUTO_SPEED
    auto_speed_y: float = CONFIG.DEFAULT_AUTO_SPEED
    auto_paused: bool = False
    auto_mode_start_time: float = 0
    auto_mode_start_x: float = 0
    auto_mode_start_y: float = 0
    # 速度控制方向：1=正向，-1=反向
    direction_x: int = 1
    direction_y: int = 1


state = SimState()
root = None


# ============== 辅助函数 ==============
def calculate_periodic_position(ratio: float, start_pos: float, min_dist: float) -> float:
    """
    计算周期性往返运动的目标位置
    
    Args:
        ratio: 当前在周期中的位置 (0-1)
        start_pos: 起始位置
        min_dist: 最小运动距离
    
    Returns:
        目标位置
    """
    if ratio < 0.25:
        # 向下限运动
        return start_pos - (ratio / 0.25) * min_dist
    elif ratio < 0.5:
        # 从下限回到中间
        return start_pos - ((0.5 - ratio) / 0.25) * min_dist
    elif ratio < 0.75:
        # 向上限运动
        return start_pos + ((ratio - 0.5) / 0.25) * min_dist
    else:
        # 从上限回到中间
        return start_pos + ((1.0 - ratio) / 0.25) * min_dist


def calculate_rope_angle(small_car_pos: Tuple[float, ...], ball_pos: Tuple[float, ...]) -> float:
    """
    计算吊绳与竖直方向的夹角
    
    Args:
        small_car_pos: 小车位置 (x, y, z)
        ball_pos: 重物位置 (x, y, z)
    
    Returns:
        夹角（度数），失败返回 0
    """
    # 计算从小车到重物的向量
    rope_vec = [
        ball_pos[0] - small_car_pos[0],
        ball_pos[1] - small_car_pos[1],
        ball_pos[2] - small_car_pos[2]
    ]
    
    # 计算向量长度
    rope_length = math.sqrt(rope_vec[0]**2 + rope_vec[1]**2 + rope_vec[2]**2)
    
    if rope_length <= 0:
        return 0.0
    
    # 竖直方向是 [0, 0, -1]，计算点积
    dot_product = rope_vec[2] * (-1)
    
    # 计算夹角 cos(angle) = dot_product / rope_length
    cos_angle = max(-1, min(1, dot_product / rope_length))
    
    # 转换为角度
    return math.degrees(math.acos(cos_angle))


def setup_collision_groups():
    """设置碰撞组，避免穿模"""
    # 吊绳属于碰撞组1
    if state.rope_id is not None:
        p.setCollisionFilterGroupMask(state.rope_id, -1, 1, 1)
    
    # 重物属于碰撞组1，只与地面碰撞
    if state.ball_id is not None:
        p.setCollisionFilterGroupMask(state.ball_id, -1, 1, 1)
    
    # 起重机的所有link属于碰撞组2
    if state.crane_id is not None:
        p.setCollisionFilterGroupMask(state.crane_id, -1, 2, 2)
        num_joints = p.getNumJoints(state.crane_id)
        for i in range(num_joints):
            p.setCollisionFilterGroupMask(state.crane_id, i, 2, 2)


def create_rope() -> Optional[int]:
    """创建吊绳"""
    rope_shape = p.createCollisionShape(
        p.GEOM_CYLINDER, 
        radius=CONFIG.ROPE_RADIUS, 
        height=CONFIG.ROPE_HEIGHT
    )
    rope_visual = p.createVisualShape(
        p.GEOM_CYLINDER, 
        radius=CONFIG.ROPE_RADIUS, 
        length=CONFIG.ROPE_HEIGHT, 
        rgbaColor=CONFIG.ROPE_COLOR
    )
    return p.createMultiBody(
        baseMass=CONFIG.ROPE_MASS, 
        baseCollisionShapeIndex=rope_shape, 
        baseVisualShapeIndex=rope_visual, 
        basePosition=[0, 0, 0.5]
    )


def create_ball() -> Optional[int]:
    """创建重物（正方体）"""
    half_size = CONFIG.BALL_HALF_SIZE
    ball_shape = p.createCollisionShape(
        p.GEOM_BOX, 
        halfExtents=[half_size, half_size, half_size]
    )
    ball_visual = p.createVisualShape(
        p.GEOM_BOX, 
        halfExtents=[half_size, half_size, half_size], 
        rgbaColor=CONFIG.BALL_COLOR
    )
    return p.createMultiBody(
        baseMass=CONFIG.BALL_MASS, 
        baseCollisionShapeIndex=ball_shape, 
        baseVisualShapeIndex=ball_visual, 
        basePosition=[0, 0, -1.5]
    )


def create_constraints():
    """创建吊绳和重物之间的约束"""
    if state.rope_id is None or state.ball_id is None:
        return
    
    # 连接吊绳上端到小车
    p.createConstraint(
        parentBodyUniqueId=state.crane_id,
        parentLinkIndex=1,
        childBodyUniqueId=state.rope_id,
        childLinkIndex=-1,
        jointType=p.JOINT_POINT2POINT,
        jointAxis=[0, 0, 0],
        parentFramePosition=[0, 0, -0.5],
        childFramePosition=[0, 0, CONFIG.ROPE_HEIGHT / 2]
    )
    
    # 连接吊绳下端到重物
    p.createConstraint(
        parentBodyUniqueId=state.rope_id,
        parentLinkIndex=-1,
        childBodyUniqueId=state.ball_id,
        childLinkIndex=-1,
        jointType=p.JOINT_POINT2POINT,
        jointAxis=[0, 0, 0],
        parentFramePosition=[0, 0, -CONFIG.ROPE_HEIGHT / 2],
        childFramePosition=[0, 0, CONFIG.BALL_HALF_SIZE]
    )


# ============== 仿真主函数 ==============
def run_simulation():
    """仿真线程函数"""
    global state
    
    try:
        # 连接物理引擎（GUI模式用于可视化）
        state.client = p.connect(p.GUI)
        
        # 设置重力
        p.setAdditionalSearchPath(pybullet_data.getDataPath())
        p.setGravity(0, 0, CONFIG.GRAVITY)
        
        # 加载地面
        p.loadURDF("plane.urdf")
        
        # 检查URDF文件是否存在
        if not os.path.exists(CONFIG.URDF_PATH):
            raise FileNotFoundError(f"URDF文件不存在: {CONFIG.URDF_PATH}")
        
        # 加载起重机URDF
        state.crane_id = p.loadURDF(CONFIG.URDF_PATH, basePosition=[0, 0, 0], useFixedBase=True)
        num_joints = p.getNumJoints(state.crane_id)
        
        if num_joints < 2:
            raise ValueError(f"起重机模型关节数不足，期望至少2个，实际: {num_joints}")
        
        # 设置零件颜色
        p.changeVisualShape(state.crane_id, -1, rgbaColor=[1, 1, 0, 1])  # 基座黄色
        p.changeVisualShape(state.crane_id, 0, rgbaColor=[0, 0, 1, 1])   # 大车蓝色
        p.changeVisualShape(state.crane_id, 1, rgbaColor=[0, 1, 0, 1])   # 小车绿色
        
        # 创建吊绳和重物
        try:
            state.rope_id = create_rope()
        except Exception as e:
            print(f"[警告] 创建吊绳失败: {e}")
            state.rope_id = None
        
        try:
            state.ball_id = create_ball()
        except Exception as e:
            print(f"[警告] 创建重物失败: {e}")
            state.ball_id = None
        
        # 设置碰撞组
        setup_collision_groups()
        
        # 获取小车初始位置并调整吊绳和重物位置
        small_car_state = p.getLinkState(state.crane_id, 1)
        small_car_x, small_car_y, small_car_z = small_car_state[0]
        
        if state.rope_id is not None:
            p.resetBasePositionAndOrientation(
                state.rope_id, 
                [small_car_x, small_car_y, small_car_z - 1.0], 
                [0, 0, 0, 1]
            )
        if state.ball_id is not None:
            p.resetBasePositionAndOrientation(
                state.ball_id, 
                [small_car_x, small_car_y, small_car_z - 3.0], 
                [0, 0, 0, 1]
            )
        
        # 创建约束
        try:
            create_constraints()
        except Exception as e:
            print(f"[警告] 创建约束失败: {e}")
        
        # 设置相机
        p.resetDebugVisualizerCamera(
            cameraDistance=CONFIG.CAMERA_DISTANCE,
            cameraYaw=CONFIG.CAMERA_YAW,
            cameraPitch=CONFIG.CAMERA_PITCH,
            cameraTargetPosition=CONFIG.CAMERA_TARGET
        )
        
        # 获取关节信息
        joint0_info = p.getJointInfo(state.crane_id, 0)
        joint1_info = p.getJointInfo(state.crane_id, 1)
        
        x_lower, x_upper = joint0_info[8], joint0_info[9]
        y_lower, y_upper = joint1_info[8], joint1_info[9]

        # 打印关节限位信息
        print(f"[关节限位信息]")
        print(f"  大车 (X方向): 下限 = {x_lower:.4f} m, 上限 = {x_upper:.4f} m, 行程 = {x_upper - x_lower:.4f} m")
        print(f"  小车 (Y方向): 下限 = {y_lower:.4f} m, 上限 = {y_upper:.4f} m, 行程 = {y_upper - y_lower:.4f} m")
               
        # 获取当前关节位置作为滑块初始值
        x_init = p.getJointState(state.crane_id, 0)[0]
        y_init = p.getJointState(state.crane_id, 1)[0]
        
        # 创建PyBullet滑块
        x_slider = p.addUserDebugParameter("    X", x_lower, x_upper, x_init)
        y_slider = p.addUserDebugParameter("    Y", y_lower, y_upper, y_init)
        
        # 仿真主循环
        frame_count = 0
        dt = 1.0 / CONFIG.SIM_FREQ
        
        while state.running and p.isConnected():
            frame_count += 1
            
            # 获取当前关节位置
            current_x = p.getJointState(state.crane_id, 0)[0]
            current_y = p.getJointState(state.crane_id, 1)[0]
            
            if state.auto_mode and not state.auto_paused:
                # 自动模式：使用速度控制
                
                # 检查X方向是否到达限位，切换方向
                if current_x >= x_upper - 0.05:  # 接近上限位
                    state.direction_x = -1
                elif current_x <= x_lower + 0.05:  # 接近下限位
                    state.direction_x = 1
                
                # 检查Y方向是否到达限位，切换方向
                if current_y >= y_upper - 0.05:  # 接近上限位
                    state.direction_y = -1
                elif current_y <= y_lower + 0.05:  # 接近下限位
                    state.direction_y = 1
                
                # 计算目标速度
                vel_x = state.auto_speed_x * state.direction_x
                vel_y = state.auto_speed_y * state.direction_y
                
                # 使用速度控制
                p.setJointMotorControl2(
                    state.crane_id, 0,
                    p.VELOCITY_CONTROL,
                    targetVelocity=vel_x,
                    force=CONFIG.MOTOR_FORCE
                )
                
                p.setJointMotorControl2(
                    state.crane_id, 1,
                    p.VELOCITY_CONTROL,
                    targetVelocity=vel_y,
                    force=CONFIG.MOTOR_FORCE
                )
                
                x_target = current_x  # 用于GUI显示
                y_target = current_y
                
            elif state.auto_mode and state.auto_paused:
                # 自动模式暂停：速度设为0
                p.setJointMotorControl2(
                    state.crane_id, 0,
                    p.VELOCITY_CONTROL,
                    targetVelocity=0,
                    force=CONFIG.MOTOR_FORCE
                )
                p.setJointMotorControl2(
                    state.crane_id, 1,
                    p.VELOCITY_CONTROL,
                    targetVelocity=0,
                    force=CONFIG.MOTOR_FORCE
                )
                x_target = current_x
                y_target = current_y
                
            else:
                # 手动模式：使用位置控制
                x_target = p.readUserDebugParameter(x_slider)
                y_target = p.readUserDebugParameter(y_slider)
                
                p.setJointMotorControl2(
                    state.crane_id, 0,
                    p.POSITION_CONTROL,
                    targetPosition=x_target,
                    force=CONFIG.MOTOR_FORCE,
                    maxVelocity=CONFIG.MAX_VELOCITY
                )
                
                p.setJointMotorControl2(
                    state.crane_id, 1,
                    p.POSITION_CONTROL,
                    targetPosition=y_target,
                    force=CONFIG.MOTOR_FORCE,
                    maxVelocity=CONFIG.MAX_VELOCITY
                )
            
            # 更新GUI信息
            if frame_count % CONFIG.GUI_UPDATE_FREQ == 0:
                joint0_state = p.getJointState(state.crane_id, 0)
                joint1_state = p.getJointState(state.crane_id, 1)
                ball_state = None
                if state.ball_id is not None:
                    ball_state = p.getBasePositionAndOrientation(state.ball_id)
                update_gui_info(joint0_state, joint1_state, x_target, y_target, ball_state)
            
            p.stepSimulation()
            time.sleep(dt)
            
    except FileNotFoundError as e:
        print(f"[错误] {e}")
        if root:
            root.after(0, lambda: messagebox.showerror("错误", str(e)))
    except Exception as e:
        print(f"[错误] 仿真异常: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if p.isConnected():
            p.disconnect()


def calculate_auto_targets(x_lower: float, x_upper: float, 
                           y_lower: float, y_upper: float) -> Tuple[float, float]:
    """
    计算自动模式下的目标位置
    
    Returns:
        (x_target, y_target) 元组
    """
    speed_x = max(state.auto_speed_x, 0.01)
    speed_y = max(state.auto_speed_y, 0.01)
    
    # 计算运动范围
    x_dist_to_lower = state.auto_mode_start_x - x_lower
    x_dist_to_upper = x_upper - state.auto_mode_start_x
    y_dist_to_lower = state.auto_mode_start_y - y_lower
    y_dist_to_upper = y_upper - state.auto_mode_start_y
    
    x_min_dist = min(x_dist_to_lower, x_dist_to_upper)
    y_min_dist = min(y_dist_to_lower, y_dist_to_upper)
    
    # 计算周期
    x_period = x_min_dist / speed_x * 2 if x_min_dist > 0 else 1
    y_period = y_min_dist / speed_y * 2 if y_min_dist > 0 else 1
    
    # 计算当前在周期中的位置
    x_ratio = (state.auto_mode_start_time % x_period) / x_period
    y_ratio = (state.auto_mode_start_time % y_period) / y_period
    
    # 计算目标位置
    x_target = calculate_periodic_position(x_ratio, state.auto_mode_start_x, x_min_dist)
    y_target = calculate_periodic_position(y_ratio, state.auto_mode_start_y, y_min_dist)
    
    return x_target, y_target

def update_gui_info(joint0_state, joint1_state, x_target, y_target, ball_state):
    """更新GUI中的位置信息"""
    if not root:
        return
    
    x_pos, x_vel = joint0_state[0], joint0_state[1]
    y_pos, y_vel = joint1_state[0], joint1_state[1]
    
    root.x_pos_var.set(f"实际位置: {x_pos:.4f} m")
    root.x_target_var.set(f"目标位置: {x_target:.4f} m")
    root.x_vel_var.set(f"速度: {x_vel:.4f} m/s")
    
    root.y_pos_var.set(f"实际位置: {y_pos:.4f} m")
    root.y_target_var.set(f"目标位置: {y_target:.4f} m")
    root.y_vel_var.set(f"速度: {y_vel:.4f} m/s")
    
    if ball_state is not None:
        ball_pos, _ = ball_state
        root.ball_x_var.set(f"X: {ball_pos[0]:.4f} m")
        root.ball_y_var.set(f"Y: {ball_pos[1]:.4f} m")
        root.ball_z_var.set(f"Z: {ball_pos[2]:.4f} m")
        
        # 计算吊绳与竖直方向的夹角
        try:
            small_car_state = p.getLinkState(state.crane_id, 1)
            small_car_pos = small_car_state[0]
            angle_deg = calculate_rope_angle(small_car_pos, ball_pos)
            root.rope_angle_var.set(f"吊绳角度: {angle_deg:.2f}°")
        except Exception:
            root.rope_angle_var.set("吊绳角度: N/A")


def on_closing():
    """关闭窗口时的处理"""
    global state
    state.running = False
    if root:
        root.destroy()


def toggle_auto_mode():
    """切换自动/手动模式"""
    global state
    state.auto_mode = not state.auto_mode
    state.auto_paused = False  # 切换模式时重置暂停状态
    
    if state.auto_mode:
        # 进入自动模式：初始化运动方向为正向
        state.direction_x = 1
        state.direction_y = 1
        if state.crane_id is not None and p.isConnected():
            joint0_state = p.getJointState(state.crane_id, 0)
            joint1_state = p.getJointState(state.crane_id, 1)
            state.auto_mode_start_x = joint0_state[0]
            state.auto_mode_start_y = joint1_state[0]
        state.auto_mode_start_time = 0
        mode_btn.config(text="模式: 自动", bg="#90EE90")
        pause_btn.config(state="normal")
    else:
        mode_btn.config(text="模式: 手动", bg="#87CEEB")
        pause_btn.config(state="disabled")
        pause_btn.config(text="暂停", bg="#FFB6C1")


def toggle_auto_pause():
    """切换自动模式暂停状态"""
    global state
    state.auto_paused = not state.auto_paused
    if state.auto_paused:
        pause_btn.config(text="继续", bg="#FFA500")
    else:
        pause_btn.config(text="暂停", bg="#FFB6C1")

# 创建Tkinter窗口
root = tk.Tk()
root.title("桥式起重机 crane5 - 信息显示窗口")
root.geometry("500x750")
root.configure(bg="#f0f0f0")

# 标题
title_label = tk.Label(root, text="桥式起重机 crane5 仿真", font=("Arial", 14, "bold"), bg="#f0f0f0")
title_label.pack(pady=15)

# 关节0信息框
frame_joint0 = tk.LabelFrame(root, text="关节 0 (大车) 信息", font=("Arial", 11, "bold"), padx=15, pady=8, bg="#f0f0f0")
frame_joint0.pack(padx=15, pady=5, fill="x")

# 大车实际位置和目标位置
frame_x_info = tk.Frame(frame_joint0, bg="#f0f0f0")
frame_x_info.pack(fill="x", pady=3)
root.x_pos_var = tk.StringVar(value="实际位置: 0.0000 m")
tk.Label(frame_x_info, textvariable=root.x_pos_var, font=("Arial", 10), bg="#f0f0f0", fg="blue", justify="left").pack(side="left", padx=5)
root.x_target_var = tk.StringVar(value="目标位置: 0.0000 m")
tk.Label(frame_x_info, textvariable=root.x_target_var, font=("Arial", 10), bg="#f0f0f0", fg="green", justify="left").pack(side="left", padx=5)

root.x_vel_var = tk.StringVar(value="速度: 0.0000 m/s")
tk.Label(frame_joint0, textvariable=root.x_vel_var, font=("Arial", 10), bg="#f0f0f0", fg="orange", justify="left").pack(anchor="w", pady=3)

# 关节1信息框
frame_joint1 = tk.LabelFrame(root, text="关节 1 (小车) 信息", font=("Arial", 11, "bold"), padx=15, pady=8, bg="#f0f0f0")
frame_joint1.pack(padx=15, pady=5, fill="x")

# 小车实际位置和目标位置
frame_y_info = tk.Frame(frame_joint1, bg="#f0f0f0")
frame_y_info.pack(fill="x", pady=3)
root.y_pos_var = tk.StringVar(value="实际位置: 0.0000 m")
tk.Label(frame_y_info, textvariable=root.y_pos_var, font=("Arial", 10), bg="#f0f0f0", fg="blue", justify="left").pack(side="left", padx=5)
root.y_target_var = tk.StringVar(value="目标位置: 0.0000 m")
tk.Label(frame_y_info, textvariable=root.y_target_var, font=("Arial", 10), bg="#f0f0f0", fg="green", justify="left").pack(side="left", padx=5)

root.y_vel_var = tk.StringVar(value="速度: 0.0000 m/s")
tk.Label(frame_joint1, textvariable=root.y_vel_var, font=("Arial", 10), bg="#f0f0f0", fg="orange", justify="left").pack(anchor="w", pady=3)

# 重物信息框
frame_ball = tk.LabelFrame(root, text="重物 (100kg立方体) 信息", font=("Arial", 11, "bold"), padx=15, pady=8, bg="#f0f0f0")
frame_ball.pack(padx=15, pady=5, fill="x")

# 重物位置信息
frame_ball_pos = tk.Frame(frame_ball, bg="#f0f0f0")
frame_ball_pos.pack(fill="x", pady=2)
root.ball_x_var = tk.StringVar(value="X: 0.0000 m")
tk.Label(frame_ball_pos, textvariable=root.ball_x_var, font=("Arial", 10), bg="#f0f0f0", fg="red", justify="left").pack(side="left", padx=15)
root.ball_y_var = tk.StringVar(value="Y: 0.0000 m")
tk.Label(frame_ball_pos, textvariable=root.ball_y_var, font=("Arial", 10), bg="#f0f0f0", fg="red", justify="left").pack(side="left", padx=15)
root.ball_z_var = tk.StringVar(value="Z: 0.0000 m")
tk.Label(frame_ball_pos, textvariable=root.ball_z_var, font=("Arial", 10), bg="#f0f0f0", fg="red", justify="left").pack(side="left", padx=15)

root.rope_angle_var = tk.StringVar(value="吊绳角度: 0.00°")
tk.Label(frame_ball, textvariable=root.rope_angle_var, font=("Arial", 10), bg="#f0f0f0", fg="purple", justify="left").pack(anchor="w", pady=2)

# 自动/手动切换按钮和暂停按钮框
frame_buttons = tk.Frame(root, bg="#f0f0f0")
frame_buttons.pack(pady=10)

mode_btn = tk.Button(frame_buttons, text="模式: 手动", command=toggle_auto_mode, font=("Arial", 11, "bold"), bg="#87CEEB", fg="white", padx=20, pady=10)
mode_btn.pack(side="left", padx=5)

pause_btn = tk.Button(frame_buttons, text="暂停", command=toggle_auto_pause, font=("Arial", 11, "bold"), bg="#FFB6C1", fg="white", padx=20, pady=10, state="disabled")
pause_btn.pack(side="left", padx=5)

# 自动速度调节框
frame_speed = tk.LabelFrame(root, text="自动模式速度调节", font=("Arial", 10, "bold"), padx=15, pady=10, bg="#f0f0f0")
frame_speed.pack(padx=15, pady=10, fill="x")

root.speed_var = tk.DoubleVar(value=0.1)
root.speed_display = tk.StringVar(value="速度: 0.1 m/s")
root.speed_x_var = tk.DoubleVar(value=CONFIG.DEFAULT_AUTO_SPEED)
root.speed_x_display = tk.StringVar(value=f"大车速度: {CONFIG.DEFAULT_AUTO_SPEED:.2f} m/s")
root.speed_y_var = tk.DoubleVar(value=CONFIG.DEFAULT_AUTO_SPEED)
root.speed_y_display = tk.StringVar(value=f"小车速度: {CONFIG.DEFAULT_AUTO_SPEED:.2f} m/s")

def on_speed_x_change(value):
    """大车速度改变时的回调"""
    global state
    state.auto_speed_x = float(value)
    root.speed_x_display.set(f"大车速度: {state.auto_speed_x:.2f} m/s")

def on_speed_y_change(value):
    """小车速度改变时的回调"""
    global state
    state.auto_speed_y = float(value)
    root.speed_y_display.set(f"小车速度: {state.auto_speed_y:.2f} m/s")

# 大车速度调节
tk.Label(frame_speed, text="大车 (X方向)", font=("Arial", 9), bg="#f0f0f0").pack()
speed_x_scale = tk.Scale(frame_speed, from_=0.01, to=1.0, resolution=0.01, orient=tk.HORIZONTAL, 
                         variable=root.speed_x_var, command=on_speed_x_change, bg="#f0f0f0", fg="black")
speed_x_scale.pack(fill="x", pady=5)
tk.Label(frame_speed, textvariable=root.speed_x_display, font=("Arial", 9), bg="#f0f0f0").pack()

# 小车速度调节
tk.Label(frame_speed, text="小车 (Y方向)", font=("Arial", 9), bg="#f0f0f0").pack(pady=(10, 0))
speed_y_scale = tk.Scale(frame_speed, from_=0.01, to=1.0, resolution=0.01, orient=tk.HORIZONTAL, 
                         variable=root.speed_y_var, command=on_speed_y_change, bg="#f0f0f0", fg="black")
speed_y_scale.pack(fill="x", pady=5)
tk.Label(frame_speed, textvariable=root.speed_y_display, font=("Arial", 9), bg="#f0f0f0").pack()

# 启动仿真线程
sim_thread = threading.Thread(target=run_simulation, daemon=True)
sim_thread.start()

# 关闭窗口处理
root.protocol("WM_DELETE_WINDOW", on_closing)

# 运行Tkinter主循环
root.mainloop()
