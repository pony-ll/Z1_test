import sys
import os
import termios
import tty
import select
import time

# 将 SDK 库路径添加到 sys.path
sys.path.append("/home/kaimm/code_ws/Z1/z1_sdk-master/lib")

try:
    import unitree_arm_interface
except ImportError as e:
    print(f"Error: 无法导入 unitree_arm_interface 模块。{e}")
    sys.exit(1)

def get_key(settings):
    tty.setraw(sys.stdin.fileno())
    rlist, _, _ = select.select([sys.stdin], [], [], 0.1)
    if rlist:
        key = sys.stdin.read(1)
        if key == '\x1b': # 处理方向键
            key += sys.stdin.read(2)
    else:
        key = ''
    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
    return key

def print_usage():
    print("\n" + "="*50)
    print("Z1 机械臂键盘控制程序")
    print("="*50)
    print("状态切换:")
    print("  ` : 回到初始位置 (BackToStart)")
    print("  1 : 被动模式 (Passive)")
    print("  2 : 关节空间控制 (JointCtrl)")
    print("  3 : 笛卡尔空间控制 (Cartesian)")
    print("\n增量控制 (在模式 2 或 3 下使用):")
    print("  关节 1 / X轴:  q(+) / a(-)")
    print("  关节 2 / Y轴:  w(+) / s(-)")
    print("  关节 3 / Z轴:  e(+) / d(-)")
    print("  关节 4 / RX轴: r(+) / f(-)")
    print("  关节 5 / RY轴: t(+) / g(-)")
    print("  关节 6 / RZ轴: y(+) / h(-)")
    print("  夹爪控制:      u(开) / j(关)")
    print("\n退出: ESC 或 Ctrl+C")
    print("="*50)

def main():
    arm = unitree_arm_interface.ArmInterface(hasGripper=True)
    arm_state = unitree_arm_interface.ArmFSMState
    arm.loopOn()

    settings = termios.tcgetattr(sys.stdin)
    
    print_usage()
    
    current_state = arm_state.PASSIVE
    
    joint_speed = 1.0
    cartesian_angular_vel = 0.3
    cartesian_linear_vel = 0.3

    try:
        while True:
            key = get_key(settings)
            
            if key == '\x1b': # ESC
                break
            elif key == '\x03': # Ctrl+C
                break
            
            # 状态切换
            if key == '`':
                print("切换到: BACKTOSTART")
                arm.backToStart()
            elif key == '1':
                print("切换到: PASSIVE")
                arm.setFsm(arm_state.PASSIVE)
                current_state = arm_state.PASSIVE
            elif key == '2':
                print("切换到: JOINTCTRL")
                arm.startTrack(arm_state.JOINTCTRL)
                current_state = arm_state.JOINTCTRL
            elif key == '3':
                print("切换到: CARTESIAN")
                arm.startTrack(arm_state.CARTESIAN)
                current_state = arm_state.CARTESIAN

            # 增量控制
            directions = [0, 0, 0, 0, 0, 0, 0]
            
            # 映射按键到方向
            key_map = {
                'q': (0, 1), 'a': (0, -1),
                'w': (1, 1), 's': (1, -1),
                'e': (2, 1), 'd': (2, -1),
                'r': (3, 1), 'f': (3, -1),
                't': (4, 1), 'g': (4, -1),
                'y': (5, 1), 'h': (5, -1),
                'u': (6, 1), 'j': (6, -1),
            }
            
            if key in key_map:
                idx, val = key_map[key]
                directions[idx] = val
                
                print(f"Key: {key}, Directions: {directions}, GripperQ: {arm.gripperQ:.3f}")
                
                if current_state == arm_state.JOINTCTRL:
                    arm.jointCtrlCmd(directions, joint_speed)
                elif current_state == arm_state.CARTESIAN:
                    arm.cartesianCtrlCmd(directions, cartesian_angular_vel, cartesian_linear_vel)
            else:
                # 如果没有按键按下，发送全 0 指令以停止运动
                if current_state in [arm_state.JOINTCTRL, arm_state.CARTESIAN]:
                    arm.jointCtrlCmd([0,0,0,0,0,0,0], 0)
            
            # 保持控制频率
            time.sleep(arm._ctrlComp.dt)

    except Exception as e:
        print(f"Error: {e}")
    finally:
        print("正在退出并清理...")
        arm.backToStart()
        arm.loopOff()
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)

if __name__ == '__main__':
    main()
