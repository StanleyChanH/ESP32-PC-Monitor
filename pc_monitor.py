# pc_monitor.py
# 功能更丰富的PC信息发送脚本

import serial
import psutil
import time
import datetime

# --- 配置 ---
# 根据实际连接情况修改串口号
SERIAL_PORT = 'COM5'
BAUD_RATE = 115200

# --- GPU (NVIDIA) 初始化 ---
try:
    import pynvml
    pynvml.nvmlInit()
    gpu_handle = pynvml.nvmlDeviceGetHandleByIndex(0) # 假设是第一张显卡
    gpu_enabled = True
    print("NVIDIA GPU监控已启用。")
except Exception as e:
    gpu_enabled = False
    print(f"NVIDIA GPU监控未启用 (原因: {e})。")

def get_network_speed():
    """计算一秒内的网络上传和下载速度 (KB/s)"""
    last_io = psutil.net_io_counters()
    time.sleep(1)
    current_io = psutil.net_io_counters()
    
    upload_speed = (current_io.bytes_sent - last_io.bytes_sent) / 1024
    download_speed = (current_io.bytes_recv - last_io.bytes_recv) / 1024
    
    return upload_speed, download_speed

print(f"正在尝试连接到串口 {SERIAL_PORT}...")
try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE)
    print(f"成功连接到 {SERIAL_PORT}。")
    time.sleep(2)
    
    while True:
        # CPU 和 内存
        cpu_percent = psutil.cpu_percent()
        mem_percent = psutil.virtual_memory().percent
        
        # 磁盘 (C盘)
        disk_percent = psutil.disk_usage('C:/').percent
        
        # 网络速度
        up_speed, down_speed = get_network_speed()
        
        # GPU 信息
        gpu_load, gpu_temp = 0, 0
        if gpu_enabled:
            try:
                utilization = pynvml.nvmlDeviceGetUtilizationRates(gpu_handle)
                gpu_load = utilization.gpu
                gpu_temp = pynvml.nvmlDeviceGetTemperature(gpu_handle, pynvml.NVML_TEMPERATURE_GPU)
            except Exception:
                # 如果获取失败，则重置为0
                gpu_load, gpu_temp = 0, 0

        # 当前时间
        current_time = datetime.datetime.now().strftime("%H:%M")
        
        # 构建新的数据字符串，用 | 分隔
        data_parts = [
            f"CPU:{cpu_percent:.1f}",
            f"RAM:{mem_percent:.1f}",
            f"DSK:{disk_percent:.1f}",
            f"UP:{up_speed:.1f}",
            f"DN:{down_speed:.1f}",
            f"GPU_L:{gpu_load}",
            f"GPU_T:{gpu_temp}",
            f"TIME:{current_time}"
        ]
        data_string = "|".join(data_parts) + "\n"
        
        # 发送数据
        ser.write(data_string.encode('utf-8'))
        print(f"已发送: {data_string.strip()}")

except serial.SerialException as e:
    print(f"串口错误: {e}")
    print("请确保Thonny等工具已断开与COM口的连接。")
except KeyboardInterrupt:
    print("\n程序已停止。")
finally:
    if 'ser' in locals() and ser.is_open:
        ser.close()
        print("串口已关闭。")
    if gpu_enabled:
        pynvml.nvmlShutdown()