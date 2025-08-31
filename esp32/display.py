# display.py
# OLED显示屏管理模块

from lib.ssd1309 import SSD1309_I2C

class OledManager:
    """OLED显示屏管理器"""
    
    def __init__(self, i2c, width, height, addr):
        """
        初始化OLED显示屏
        
        参数:
        i2c: I2C总线对象
        width: 屏幕宽度
        height: 屏幕高度
        addr: OLED设备地址
        """
        self.width = width
        self.height = height
        try:
            self.oled = SSD1309_I2C(width, height, i2c, addr)
            self.is_active = True
            self.clear()
        except OSError:
            self.is_active = False

    def clear(self):
        """清空屏幕显示"""
        if self.is_active: 
            self.oled.fill(0)
            self.oled.show()

    def draw_bar(self, x, y, width, height, value):
        """
        绘制进度条
        
        参数:
        x, y: 进度条左上角坐标
        width, height: 进度条尺寸
        value: 进度值(0-100)
        """
        value = max(0, min(100, value))
        bar_width = int(width * (value / 100))
        self.oled.rect(x, y, width, height, 1)
        if bar_width > 0: 
            self.oled.fill_rect(x, y, bar_width, height, 1)

    def show_message(self, line1, line2=""):
        """
        显示消息文本
        
        参数:
        line1: 第一行文本
        line2: 第二行文本(可选)
        """
        if not self.is_active: 
            return
        self.oled.fill(0)
        self.oled.text(line1, 0, 8)
        self.oled.text(line2, 0, 24)
        self.oled.show()

    def _draw_screen_main(self, stats):
        """
        绘制主信息页面 (CPU, RAM, GPU)
        
        参数:
        stats: 系统状态数据字典
        """
        self.oled.text("CPU", 0, 0)
        self.oled.text(f"{stats.get('CPU', 0):.1f}%", 90, 0)
        self.draw_bar(28, 0, 58, 8, stats.get('CPU', 0))

        self.oled.text("RAM", 0, 16)
        self.oled.text(f"{stats.get('RAM', 0):.1f}%", 90, 16)
        self.draw_bar(28, 16, 58, 8, stats.get('RAM', 0))
        
        self.oled.text("GPU", 0, 32)
        self.oled.text(f"{stats.get('GPU_L', 0)}%", 90, 32)
        self.draw_bar(28, 32, 58, 8, stats.get('GPU_L', 0))

    def _draw_screen_extra(self, stats):
        """
        绘制附加信息页面 (Disk, GPU Temp)
        
        参数:
        stats: 系统状态数据字典
        """
        self.oled.text("DSK", 0, 0)
        self.oled.text(f"{stats.get('DSK', 0):.1f}%", 90, 0)
        self.draw_bar(28, 0, 58, 8, stats.get('DSK', 0))

        self.oled.text("GPU T", 0, 16)
        self.oled.text(f"{stats.get('GPU_T', 0)} C", 82, 16)
        # 温度条可以自定义范围，比如0-100度
        self.draw_bar(40, 16, 38, 8, stats.get('GPU_T', 0))

    def _draw_screen_network(self, stats):
        """
        绘制网络信息页面
        
        参数:
        stats: 系统状态数据字典
        """
        # Upload Icon (Up Arrow)
        self.oled.text("UP", 0, 8)
        self.oled.line(18, 16, 22, 0, 1)
        self.oled.line(26, 16, 22, 0, 1)
        up_speed = stats.get('UP', 0)
        unit = "KB/s"
        if up_speed > 1024:
            up_speed /= 1024
            unit = "MB/s"
        self.oled.text(f"{up_speed:.1f} {unit}", 32, 8)

        # Download Icon (Down Arrow)
        self.oled.text("DN", 0, 40)
        self.oled.line(18, 32, 22, 48, 1)
        self.oled.line(26, 32, 22, 48, 1)
        down_speed = stats.get('DN', 0)
        unit = "KB/s"
        if down_speed > 1024:
            down_speed /= 1024
            unit = "MB/s"
        self.oled.text(f"{down_speed:.1f} {unit}", 32, 40)

    def update_screen(self, stats, screen_num):
        """
        根据页面编号，绘制不同的屏幕内容
        
        参数:
        stats: 系统状态数据字典
        screen_num: 屏幕编号 (0-2)
        """
        if not self.is_active: 
            return
        self.oled.fill(0)

        # 绘制底部通用元素
        self.oled.text(stats.get('TIME', '00:00'), 0, 56) # 左下角显示时间
        # 绘制页面指示器
        for i in range(3):
            if i == screen_num:
                self.oled.fill_rect(self.width - 20 + i*7, 58, 5, 5, 1)
            else:
                self.oled.rect(self.width - 20 + i*7, 58, 5, 5, 1)

        # 根据screen_num调用不同的绘制函数
        if screen_num == 0:
            self._draw_screen_main(stats)
        elif screen_num == 1:
            self._draw_screen_extra(stats)
        elif screen_num == 2:
            self._draw_screen_network(stats)
            
        # 更新显示
        self.oled.show()