# config.py
# 硬件引脚和屏幕配置文件

from micropython import const

# --- I2C总线配置 (用于OLED显示屏) ---
# 请确保这里的引脚号与您OLED的实际接线一致
# ESP32-S3 I2C引脚配置
I2C_BUS_ID = 1      # I2C总线编号
I2C_SCL_PIN = 2     # SCL时钟线引脚
I2C_SDA_PIN = 1     # SDA数据线引脚

# OLED显示屏配置
OLED_WIDTH = const(128)   # 屏幕宽度(像素)
OLED_HEIGHT = const(64)   # 屏幕高度(像素)
OLED_ADDR = const(0x3C)   # OLED I2C地址(通常为0x3C或0x3D)