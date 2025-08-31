# lib/ssd1309.py
# SSD1309 OLED显示屏驱动 for MicroPython
# 基于micropython-project的ssd1306驱动修改

from micropython import const
import framebuf

# SSD1309寄存器定义
SET_CONTRAST = const(0x81)
SET_ENTIRE_ON = const(0xA4)
SET_NORM_INV = const(0xA6)
SET_DISP = const(0xAE)
SET_MEM_ADDR = const(0x20)
SET_COL_ADDR = const(0x21)
SET_PAGE_ADDR = const(0x22)
SET_DISP_START_LINE = const(0x40)
SET_SEG_REMAP = const(0xA0)
SET_MUX_RATIO = const(0xA8)
SET_COM_OUT_DIR = const(0xC0)
SET_DISP_OFFSET = const(0xD3)
SET_COM_PIN_CFG = const(0xDA)
SET_DISP_CLK_DIV = const(0xD5)
SET_PRECHARGE = const(0xD9)
SET_VCOM_DESEL = const(0xDB)
SET_CHARGE_PUMP = const(0x8D)

class SSD1309(framebuf.FrameBuffer):
    """
    SSD1309 OLED显示屏基类
    """
    
    def __init__(self, width, height, external_vcc):
        """
        初始化SSD1309显示屏
        
        参数:
        width: 屏幕宽度(像素)
        height: 屏幕高度(像素)
        external_vcc: 是否使用外部VCC供电
        """
        self.width = width
        self.height = height
        self.external_vcc = external_vcc
        self.pages = self.height // 8
        self.buffer = bytearray(self.pages * self.width)
        super().__init__(self.buffer, self.width, self.height, framebuf.MONO_VLSB)
        self.init_display()

    def init_display(self):
        """初始化显示屏设置"""
        for cmd in (
            SET_DISP | 0x00,  # 关闭显示
            # 地址设置
            SET_MEM_ADDR,
            0x00,  # 水平寻址模式
            # 分辨率和布局
            SET_DISP_START_LINE | 0x00,
            SET_SEG_REMAP | 0x01,  # 列地址127映射到SEG0
            SET_MUX_RATIO,
            self.height - 1,
            SET_COM_OUT_DIR | 0x08,  # 从COM[N-1]到COM0扫描
            SET_DISP_OFFSET,
            0x00,
            SET_COM_PIN_CFG,
            0x12 if self.height == 64 else 0x02,
            # 时序和驱动方案
            SET_DISP_CLK_DIV,
            0x80,
            SET_PRECHARGE,
            0xF1 if self.external_vcc else 0x22,
            SET_VCOM_DESEL,
            0x30,  # 0.83*Vcc
            # 显示
            SET_CONTRAST,
            0xFF,  # 最大对比度
            SET_ENTIRE_ON,  # 输出跟随RAM内容
            SET_NORM_INV,  # 非反相显示
            # 电荷泵
            SET_CHARGE_PUMP,
            0x14 if not self.external_vcc else 0x10,
            SET_DISP | 0x01,  # 开启显示
        ):
            self.write_cmd(cmd)
        self.fill(0)
        self.show()

    def poweroff(self):
        """关闭显示屏"""
        self.write_cmd(SET_DISP | 0x00)

    def poweron(self):
        """开启显示屏"""
        self.write_cmd(SET_DISP | 0x01)

    def contrast(self, contrast):
        """
        设置对比度
        
        参数:
        contrast: 对比度值 (0-255)
        """
        self.write_cmd(SET_CONTRAST)
        self.write_cmd(contrast)

    def invert(self, invert):
        """
        设置反相显示
        
        参数:
        invert: 是否反相显示 (True/False)
        """
        self.write_cmd(SET_NORM_INV | (invert & 1))

    def show(self):
        """将缓冲区内容显示到屏幕上"""
        x0 = 0
        x1 = self.width - 1
        if self.width == 64:
            # 宽度为64像素的显示屏偏移32像素
            x0 += 32
            x1 += 32
        self.write_cmd(SET_COL_ADDR)
        self.write_cmd(x0)
        self.write_cmd(x1)
        self.write_cmd(SET_PAGE_ADDR)
        self.write_cmd(0)
        self.write_cmd(self.pages - 1)
        self.write_data(self.buffer)

    def write_cmd(self, cmd):
        """
        写入命令(抽象方法，需在子类中实现)
        
        参数:
        cmd: 要写入的命令
        """
        raise NotImplementedError

    def write_data(self, buf):
        """
        写入数据(抽象方法，需在子类中实现)
        
        参数:
        buf: 要写入的数据缓冲区
        """
        raise NotImplementedError


class SSD1309_I2C(SSD1309):
    """
    SSD1309 OLED显示屏I2C接口类
    """
    
    def __init__(self, width, height, i2c, addr=0x3C, external_vcc=False):
        """
        初始化SSD1309 I2C接口
        
        参数:
        width: 屏幕宽度(像素)
        height: 屏幕高度(像素)
        i2c: I2C总线对象
        addr: 设备I2C地址，默认0x3C
        external_vcc: 是否使用外部VCC供电
        """
        self.i2c = i2c
        self.addr = addr
        self.temp = bytearray(2)
        super().__init__(width, height, external_vcc)

    def write_cmd(self, cmd):
        """
        通过I2C写入命令
        
        参数:
        cmd: 要写入的命令
        """
        self.temp[0] = 0x80  # Co=1, D/C#=0
        self.temp[1] = cmd
        self.i2c.writeto(self.addr, self.temp)

    def write_data(self, buf):
        """
        通过I2C写入数据
        
        参数:
        buf: 要写入的数据缓冲区
        """
        # 发送数据流
        data_list = [0x40] + list(buf)
        self.i2c.writeto(self.addr, bytearray(data_list))