# boot.py
# ESP32系统启动文件，在系统初始化时自动运行

# 导入必要的模块
import machine  # 提供与硬件相关的功能
import time     # 提供时间相关功能
import gc       # 垃圾回收模块
import esp      # ESP32特定功能模块
import binascii # 用于二进制和ASCII码转换的模块

# --- 1. 显示基本启动信息 ---
print("ESP32 MicroPython 启动中...")

# 获取芯片的唯一ID - 返回字节串
chip_id_bytes = machine.unique_id()
# 将字节串转换为十六进制字符串以便阅读
chip_id_hex = binascii.hexlify(chip_id_bytes).decode('utf-8')

# 显示芯片信息
print("芯片ID (十六进制):", chip_id_hex)
print("Flash大小:", esp.flash_size(), "字节")

# 执行垃圾回收，释放未使用的内存
gc.collect()
# 显示可用内存大小
print("可用内存:", gc.mem_free(), "字节")

# 打印分隔线，便于阅读
print("-" * 25)


