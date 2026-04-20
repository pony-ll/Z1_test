# Unitree Z1 机械臂 Python 使用说明

本指南介绍如何使用 Python SDK 控制 IP 为 `192.168.123.110` 的 Z1 机械臂。

## 1. 环境准备

### 网络配置
- **机械臂 IP**: `192.168.123.110`
- **电脑 IP**: 建议设置为 `192.168.123.162`
- **确保连接**: `ping 192.168.123.110` 应该有响应。

### 依赖安装
确保已安装 Python 3 和必要的库：
```bash
pip install numpy
```

---

## 2. 启动控制器 (必须首先运行)

控制器程序 `z1_ctrl` 负责与硬件进行 UDP 通信。

```bash
cd /home/kaimm/code_ws/Z1/z1_controller-master/build
./z1_ctrl
```
*启动后，该终端将保持运行，监听来自 SDK 的指令。*

---

## 3. 使用 Python SDK 控制

### 导入 SDK 路径
在你的 Python 脚本中，需要将 SDK 的库路径添加到 `sys.path`：

```python
import sys
sys.path.append("/home/kaimm/code_ws/Z1/z1_sdk-master/lib")
import unitree_arm_interface
```

### 核心控制方法

| 方法 | 说明 |
| :--- | :--- |
| `arm.labelRun("forward")` | 移动到预设的 "forward" 位置 |
| `arm.MoveJ(posture, gripper, speed)` | 关节空间点对点运动 (Posture: [r, p, y, x, y, z]) |
| `arm.MoveL(posture, gripper, speed)` | 笛卡尔空间直线运动 |
| `arm.backToStart()` | 回到初始姿态 |

---

## 4. 示例脚本 (`demo_control.py`)

你可以运行以下脚本进行简单的测试：

```python
import sys
import time
# 添加 SDK 库路径
sys.path.append("/home/kaimm/code_ws/Z1/z1_sdk-master/lib")
import unitree_arm_interface

# 初始化机械臂 (hasGripper=True 表示带有夹爪)
arm = unitree_arm_interface.ArmInterface(hasGripper=True)
arm.loopOn() # 开启后台通信线程

print("--- 移动到 forward 姿态 ---")
arm.labelRun("forward")

print("--- 执行 MoveJ 运动 ---")
# 参数: [roll, pitch, yaw, x, y, z], 夹爪位置, 速度
arm.MoveJ([0.5, 0.1, 0.1, 0.5, -0.2, 0.5], 0.0, 1.0)

print("--- 执行 MoveL 直线运动 ---")
arm.MoveL([0, 0, 0, 0.45, -0.2, 0.2], -1.0, 0.5)

print("--- 回到初始位置 ---")
arm.backToStart()

arm.loopOff() # 关闭通信
```

---

## 5. 键盘控制 (`keyboard_control.py`)

你可以使用键盘实时控制机械臂的运动。该脚本模拟了宇树官方 C++ 键盘控制的功能。

```bash
python3 keyboard_control.py
```

### 按键说明：
- **模式切换**:
    - `` ` ``: 回到初始位置 (BackToStart)
    - `1`: 被动模式 (Passive)
    - `2`: 关节空间控制 (JointCtrl)
    - `3`: 笛卡尔空间控制 (Cartesian)
- **增量控制** (在模式 2 或 3 下):
    - **关节 1 / X轴**: `q(+)` / `a(-)`
    - **关节 2 / Y轴**: `w(+)` / `s(-)`
    - **关节 3 / Z轴**: `e(+)` / `d(-)`
    - **关节 4 / RX轴**: `r(+)` / `f(-)`
    - **关节 5 / RY轴**: `t(+)` / `g(-)`
    - **关节 6 / RZ轴**: `y(+)` / `h(-)`
    - **夹爪控制**: `u(开)` / `j(关)`
- **退出**: `ESC` 或 `Ctrl+C`

---

## 6. 注意事项
1. **急停**: 在运行脚本时，请确保手边有急停开关或随时准备按 `Ctrl+C` 停止程序。
2. **控制器状态**: 如果 `z1_ctrl` 崩溃或未启动，Python 脚本将无法控制机械臂。
3. **坐标系**: `MoveJ` 和 `MoveL` 的目标位姿是相对于机械臂基座坐标系的。
