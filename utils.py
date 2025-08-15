from typing import Any, Dict, List, Optional
from datetime import datetime
import json


class PrettyPrinter:
    """美化打印输出类，专门为commands模块提供格式化输出"""
    
    # 颜色代码
    COLORS = {
        'reset': '\033[0m',
        'bold': '\033[1m',
        'red': '\033[91m',
        'green': '\033[92m',
        'yellow': '\033[93m',
        'blue': '\033[94m',
        'purple': '\033[95m',
        'cyan': '\033[96m',
        'white': '\033[97m',
        'gray': '\033[90m'
    }
    
    # 符号
    SYMBOLS = {
        'success': '✓',
        'error': '✗',
        'warning': '⚠',
        'info': 'ℹ',
        'arrow': '→',
        'bullet': '•',
        'star': '★'
    }
    
    @classmethod
    def colorize(cls, text: str, color: str) -> str:
        """给文本添加颜色"""
        if color in cls.COLORS:
            return f"{cls.COLORS[color]}{text}{cls.COLORS['reset']}"
        return text
    
    @classmethod
    def print_header(cls, title: str, width: int = 60):
        """打印标题头部"""
        border = '=' * width
        print(cls.colorize(border, 'cyan'))
        centered_title = title.center(width)
        print(cls.colorize(centered_title, 'bold'))
        print(cls.colorize(border, 'cyan'))
    
    @classmethod
    def print_section(cls, title: str, width: int = 60):
        """打印章节标题"""
        border = '-' * width
        print(cls.colorize(f"\n{title}", 'yellow'))
        print(cls.colorize(border, 'gray'))
    
    @classmethod
    def print_success(cls, message: str):
        """打印成功消息"""
        symbol = cls.colorize(cls.SYMBOLS['success'], 'green')
        text = cls.colorize(message, 'green')
        print(f"{symbol} {text}")
    
    @classmethod
    def print_error(cls, message: str):
        """打印错误消息"""
        symbol = cls.colorize(cls.SYMBOLS['error'], 'red')
        text = cls.colorize(message, 'red')
        print(f"{symbol} {text}")
    
    @classmethod
    def print_warning(cls, message: str):
        """打印警告消息"""
        symbol = cls.colorize(cls.SYMBOLS['warning'], 'yellow')
        text = cls.colorize(message, 'yellow')
        print(f"{symbol} {text}")
    
    @classmethod
    def print_info(cls, message: str):
        """打印信息消息"""
        symbol = cls.colorize(cls.SYMBOLS['info'], 'blue')
        text = cls.colorize(message, 'blue')
        print(f"{symbol} {text}")
    
    @classmethod
    def print_key_value(cls, key: str, value: Any, indent: int = 0):
        """打印键值对"""
        spaces = ' ' * indent
        key_colored = cls.colorize(key, 'cyan')
        arrow = cls.colorize(cls.SYMBOLS['arrow'], 'gray')
        
        if isinstance(value, bool):
            value_colored = cls.colorize(str(value), 'green' if value else 'red')
        elif isinstance(value, (int, float)):
            value_colored = cls.colorize(str(value), 'purple')
        elif value is None:
            value_colored = cls.colorize('None', 'gray')
        else:
            value_colored = cls.colorize(str(value), 'white')
        
        print(f"{spaces}{key_colored} {arrow} {value_colored}")
    
    @classmethod
    def print_dict(cls, data: Dict[str, Any], title: str = None, indent: int = 0):
        """美化打印字典"""
        if title:
            spaces = ' ' * indent
            title_colored = cls.colorize(title, 'bold')
            print(f"{spaces}{title_colored}:")
            indent += 2
        
        for key, value in data.items():
            if isinstance(value, dict):
                cls.print_dict(value, key, indent)
            elif isinstance(value, list):
                cls.print_list(value, key, indent)
            else:
                cls.print_key_value(key, value, indent)
    
    @classmethod
    def print_list(cls, data: List[Any], title: str = None, indent: int = 0):
        """美化打印列表"""
        if title:
            spaces = ' ' * indent
            title_colored = cls.colorize(title, 'bold')
            print(f"{spaces}{title_colored}:")
            indent += 2
        
        for i, item in enumerate(data):
            spaces = ' ' * indent
            bullet = cls.colorize(cls.SYMBOLS['bullet'], 'gray')
            
            if isinstance(item, dict):
                print(f"{spaces}{bullet} 项目 {i + 1}:")
                cls.print_dict(item, indent=indent + 2)
            elif isinstance(item, list):
                print(f"{spaces}{bullet} 项目 {i + 1}:")
                cls.print_list(item, indent=indent + 2)
            else:
                item_colored = cls.colorize(str(item), 'white')
                print(f"{spaces}{bullet} {item_colored}")
    
    @classmethod
    def print_table(cls, headers: List[str], rows: List[List[Any]], title: str = None):
        """打印表格"""
        if title:
            cls.print_section(title)
        
        if not headers or not rows:
            cls.print_warning("没有数据可显示")
            return
        
        # 计算列宽
        col_widths = [len(str(header)) for header in headers]
        for row in rows:
            for i, cell in enumerate(row):
                if i < len(col_widths):
                    col_widths[i] = max(col_widths[i], len(str(cell)))
        
        # 打印表头
        header_row = ' | '.join(cls.colorize(str(headers[i]).ljust(col_widths[i]), 'bold') 
                               for i in range(len(headers)))
        print(f"| {header_row} |")
        
        # 打印分隔线
        separator = '+'.join('-' * (width + 2) for width in col_widths)
        print(f"+{separator}+")
        
        # 打印数据行
        for row in rows:
            row_cells = []
            for i in range(len(headers)):
                cell_value = str(row[i]) if i < len(row) else ''
                cell_formatted = cell_value.ljust(col_widths[i])
                row_cells.append(cell_formatted)
            
            row_str = ' | '.join(row_cells)
            print(f"| {row_str} |")
    
    @classmethod
    def print_status(cls, status: str, message: str = ""):
        """打印状态信息"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        time_colored = cls.colorize(f"[{timestamp}]", 'gray')
        
        if status.lower() in ['connected', 'success', 'ok', 'done']:
            status_colored = cls.colorize(f"[{status.upper()}]", 'green')
        elif status.lower() in ['error', 'failed', 'disconnected']:
            status_colored = cls.colorize(f"[{status.upper()}]", 'red')
        elif status.lower() in ['warning', 'pending']:
            status_colored = cls.colorize(f"[{status.upper()}]", 'yellow')
        else:
            status_colored = cls.colorize(f"[{status.upper()}]", 'blue')
        
        if message:
            print(f"{time_colored} {status_colored} {message}")
        else:
            print(f"{time_colored} {status_colored}")
    
    @classmethod
    def print_device_info(cls, device_info: Dict[str, Any]):
        """专门用于打印设备信息的格式化函数"""
        cls.print_header("设备信息")
        
        # 基本信息
        if 'ip' in device_info:
            cls.print_key_value("IP地址", device_info['ip'])
        if 'status' in device_info:
            cls.print_key_value("状态", device_info['status'])
        if 'id' in device_info:
            cls.print_key_value("设备ID", device_info['id'])
        
        # 设备特定参数
        params = {k: v for k, v in device_info.items() 
                 if k not in ['ip', 'status', 'id']}
        
        if params:
            cls.print_section("设备参数")
            for key, value in params.items():
                cls.print_key_value(key, value, indent=2)
    
    @classmethod
    def print_command_result(cls, command: str, method: str, result: Any, success: bool = True):
        """打印命令执行结果"""
        cls.print_section(f"命令执行结果: {command}.{method}")
        
        if success:
            cls.print_success("命令执行成功")
        else:
            cls.print_error("命令执行失败")
        
        if result is not None:
            if isinstance(result, dict):
                cls.print_dict(result, "返回结果")
            elif isinstance(result, list):
                cls.print_list(result, "返回结果")
            else:
                cls.print_key_value("返回值", result)


# 便捷函数
def pretty_print(data: Any, title: str = None):
    """通用美化打印函数"""
    if isinstance(data, dict):
        PrettyPrinter.print_dict(data, title)
    elif isinstance(data, list):
        PrettyPrinter.print_list(data, title)
    else:
        if title:
            PrettyPrinter.print_key_value(title, data)
        else:
            print(PrettyPrinter.colorize(str(data), 'white'))


def print_success(message: str):
    """打印成功消息"""
    PrettyPrinter.print_success(message)


def print_error(message: str):
    """打印错误消息"""
    PrettyPrinter.print_error(message)


def print_warning(message: str):
    """打印警告消息"""
    PrettyPrinter.print_warning(message)


def print_info(message: str):
    """打印信息消息"""
    PrettyPrinter.print_info(message)


def print_device_info(device_info: Dict[str, Any]):
    """打印设备信息"""
    PrettyPrinter.print_device_info(device_info)


def print_status(status: str, message: str = ""):
    """打印状态信息"""
    PrettyPrinter.print_status(status, message)