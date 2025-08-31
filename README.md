# ESP32 PC Monitor

一个基于 ESP32-S3 和 MicroPython 的 PC 系统监控器，通过 OLED 显示屏实时显示 PC 的各项性能指标。

## 项目介绍

本项目包含两个部分：
1. **PC端监控程序** - 运行在PC上，收集系统信息并通过串口发送给ESP32
2. **ESP32端显示程序** - 运行在ESP32-S3上，接收PC发送的数据并通过OLED显示屏展示

监控信息包括：
- CPU 使用率
- 内存使用率
- 磁盘使用率
- 网络上传/下载速度
- GPU 使用率和温度（支持NVIDIA显卡）
- 实时时间

![系统展示效果图](链接到效果图)

## 硬件要求

### PC端
- 一台运行Windows/Linux/macOS的电脑
- Python 3.6+

### ESP32端
- ESP32-S3 开发板
- SSD1309 OLED 显示屏 (128x64)
- 连接线若干

## 软件依赖

### PC端依赖
```bash
pip install pyserial psutil
# 如果需要监控NVIDIA GPU
pip install pynvml
```

### ESP32端依赖
- MicroPython 固件 (适用于ESP32-S3)
- SSD1309 OLED 驱动 (已包含在项目中)

## 安装与使用

### 1. 配置PC端

编辑 [pc_monitor.py](pc_monitor.py) 文件，修改串口配置：
```python
SERIAL_PORT = 'COM5'  # 修改为你的ESP32串口号
BAUD_RATE = 115200
```

### 2. 配置ESP32端

编辑 [config.py](esp32/config.py) 文件，根据实际接线修改引脚配置：
```python
I2C_BUS_ID = 1
I2C_SCL_PIN = 2
I2C_SDA_PIN = 1
```

### 3. 烧录ESP32端代码

将 [esp32](esp32) 目录中的所有文件上传到ESP32-S3开发板。

### 4. 运行

1. 启动ESP32开发板
2. 运行PC端监控程序：
```bash
python pc_monitor.py
```

## 功能说明

ESP32端OLED显示屏会循环显示三个页面：
1. 主要信息页：CPU、内存、GPU使用率
2. 附加信息页：磁盘使用率、GPU温度
3. 网络信息页：上传和下载速度

页面每5秒自动切换，也可通过修改 [main.py](esp32/main.py) 中的 `SCREEN_SWITCH_INTERVAL_MS` 参数调整切换时间。

## 项目结构

```
.
├── esp32/                 # ESP32端代码
│   ├── lib/               # 第三方库
│   │   └── ssd1309.py     # OLED显示屏驱动
│   ├── boot.py            # 系统启动文件
│   ├── config.py          # 硬件配置文件
│   ├── display.py         # 显示管理模块
│   └── main.py            # 主程序文件
├── pc_monitor.py          # PC端监控程序
└── README.md              # 项目说明文件
```

## 故障排除

### 串口连接问题
- 确保没有其他程序（如Thonny）占用串口
- 检查串口号是否正确
- 确认ESP32已正确连接到电脑

### 显示屏无显示
- 检查I2C接线是否正确
- 确认OLED显示屏地址（默认0x3C）
- 检查电源连接

## 许可证

本项目基于MIT许可证发布，详情请见 [LICENSE](LICENSE) 文件。

## 作者

StanleyChanH

## 贡献

欢迎提交Issue和Pull Request来改进本项目。