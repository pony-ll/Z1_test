import sys
import os
import time

# 将 SDK 库路径添加到 sys.path
lib_path = "/home/kaimm/code_ws/Z1/z1_sdk-master/lib"
if lib_path not in sys.path:
    sys.path.append(lib_path)

try:
    import unitree_arm_interface
except ImportError as e:
    print(f"Error: 无法导入 unitree_arm_interface 模块。{e}")
    print("\nPossible solutions:")
    print(f"1. Make sure you are using Python 3.10 (current is {sys.version.split()[0]})")
    print(f"2. Check if the .so file in {lib_path} matches your Python version.")
    sys.exit(1)

def run_demo():
    # 1. 初始化机械臂 (hasGripper=True 表示带有夹爪)
    # 控制器默认监听本地 8071/8072 端口
    arm = unitree_arm_interface.ArmInterface(hasGripper=True)
    
    # 获取状态机状态定义
    armState = unitree_arm_interface.ArmFSMState
    
    # 2. 启动后台通信循环
    print("正在启动后台通信线程...")
    arm.loopOn()
    
    # 3. 移动到预设姿态
    print("--- 移动到 'forward' 姿态 ---")
    arm.labelRun("forward")
    time.sleep(1)

    # 4. 执行 MoveJ (关节空间运动)
    print("--- 执行 MoveJ (点对点运动) ---")
    # posture = [roll, pitch, yaw, x, y, z]
    posture = [0.5, 0.1, 0.1, 0.5, -0.2, 0.5]
    gripper_pos = 0.0 # 夹爪位置 (0.0 表示关闭, -1.0 表示打开)
    jnt_speed = 1.0   # 运动速度
    arm.MoveJ(posture, gripper_pos, jnt_speed)
    time.sleep(1)

    # 5. 执行 MoveL (笛卡尔空间直线运动)
    print("--- 执行 MoveL (直线运动) ---")
    posture_l = [0, 0, 0, 0.45, -0.2, 0.2]
    gripper_pos_l = -1.0 # 打开夹爪
    cart_speed = 0.5     # 运动速度 (m/s)
    arm.MoveL(posture_l, gripper_pos_l, cart_speed)
    time.sleep(1)

    # 6. 关节空间增量控制示例
    print("--- 关节空间增量控制 (JOINTCTRL) ---")
    arm.labelRun("forward")
    arm.startTrack(armState.JOINTCTRL)
    jnt_speed_inc = 1.0
    for i in range(0, 500):
        # directions: [j1, j2, j3, j4, j5, j6, gripper]
        # -1 表示负向运动, 1 表示正向运动, 0 表示停止
        arm.jointCtrlCmd([0, 0, 0, -1, 0, 0, -1], jnt_speed_inc)
        time.sleep(arm._ctrlComp.dt)

    # 7. 回到初始位置
    print("--- 回到初始位置 (BackToStart) ---")
    arm.backToStart()

    # 8. 停止通信循环
    print("任务完成，正在关闭通信...")
    arm.loopOff()

if __name__ == "__main__":
    print("Unitree Z1 Python 控制示例程序")
    print("请确保 z1_ctrl 控制器已在后台运行！")
    try:
        run_demo()
    except KeyboardInterrupt:
        print("\n检测到用户中断，正在安全退出...")
    except Exception as e:
        print(f"\n运行过程中发生错误: {e}")
