# main.py
# ESP32主程序文件

import sys
import select
import time
import machine
import gc

import config
from display import OledManager

# --- 初始化 ---
# 配置I2C总线用于OLED显示屏
i2c = machine.I2C(config.I2C_BUS_ID,
                  scl=machine.Pin(config.I2C_SCL_PIN),
                  sda=machine.Pin(config.I2C_SDA_PIN))

# 初始化OLED显示屏管理器
display = OledManager(i2c, config.OLED_WIDTH, config.OLED_HEIGHT, config.OLED_ADDR)

# 配置串口数据监听
poll_obj = select.poll()
poll_obj.register(sys.stdin, select.POLLIN)

print("ESP32 Rich PC Monitor is ready.")
display.show_message("Rich Monitor", "Waiting data...")

# --- 状态变量 ---
stats = {}                              # 存储从PC接收的系统状态数据
current_screen = 0                      # 当前显示页面编号
last_screen_switch_time = time.ticks_ms()  # 上次页面切换时间
SCREEN_SWITCH_INTERVAL_MS = 5000        # 页面切换间隔(毫秒)

# --- 主循环 ---
while True:
    # 检查是否有来自PC的串口数据
    if poll_obj.poll(100):
        line = sys.stdin.readline().strip()
        if line:
            # 解析接收到的数据
            try:
                parts = line.split('|')
                for part in parts:
                    key, value = part.split(':', 1)
                    try:
                        stats[key] = float(value)
                    except ValueError:
                        stats[key] = value
            except (ValueError, IndexError):
                pass

    # 检查是否需要切换显示页面
    now = time.ticks_ms()
    if time.ticks_diff(now, last_screen_switch_time) > SCREEN_SWITCH_INTERVAL_MS:
        current_screen = (current_screen + 1) % 3
        last_screen_switch_time = now

    # 更新OLED显示屏
    display.update_screen(stats, current_screen)
    
    # 手动进行垃圾回收以释放内存
    gc.collect()
    
    time.sleep_ms(100)