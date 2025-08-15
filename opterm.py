from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory
from prompt_toolkit.completion import Completer, Completion
from prompt_toolkit.shortcuts import print_formatted_text
from prompt_toolkit.formatted_text import HTML
import os
import sys
import importlib
import inspect
import re
from typing import Dict, Any, List, Optional, Tuple


class CommandRegistry:
    """命令注册表，负责动态加载和管理命令"""
    
    def __init__(self, command_dir: str = 'commands'):
        self.command_dir = command_dir
        self.commands = {}  # {class_name: {method_name: method_info}}
        self.load_commands()
    
    def load_commands(self):
        """动态加载命令目录中的所有Python文件"""
        if not os.path.exists(self.command_dir):
            os.makedirs(self.command_dir)
            # 创建示例EDFA命令文件
            self._create_sample_edfa_file()
        
        # 添加命令目录到Python路径
        if self.command_dir not in sys.path:
            sys.path.insert(0, self.command_dir)
        
        # 扫描命令目录
        for filename in os.listdir(self.command_dir):
            if filename.endswith('.py') and not filename.startswith('__'):
                module_name = filename[:-3]
                try:
                    module = importlib.import_module(module_name)
                    self._parse_module(module)
                except Exception as e:
                    print(f"加载模块 {module_name} 失败: {e}")
    
    def _create_sample_edfa_file(self):
        """创建示例EDFA命令文件"""
        edfa_content = '''class EDFA:
    def __init__(self):
        self.connected = False
        self.ip = None
        self.gain = 0
    
    def connect(self, ip, username='admin', password='Admin_123'):
        """
        连接EDFA
        :param ip: IP地址
        :param username: 用户名
        :param password: 密码
        :return: EDFA实例
        """
        self.ip = ip
        self.connected = True
        print(f"已连接到EDFA设备: {ip}")
        return self
    
    def show_edfa(self, id=None):
        """
        显示EDFA信息
        :param id: 设备ID
        :return: 设备信息
        """
        if not self.connected:
            print("设备未连接")
            return
        
        info = {
            'ip': self.ip,
            'status': 'connected',
            'gain': self.gain,
            'id': id or 'default'
        }
        print(f"EDFA信息: {info}")
        return info
    
    def set_gain(self, gain_value):
        """
        设置增益
        :param gain_value: 增益值
        :return: 设置结果
        """
        if not self.connected:
            print("设备未连接")
            return False
        
        try:
            self.gain = float(gain_value)
            print(f"增益已设置为: {self.gain}")
            return True
        except ValueError:
            print("无效的增益值")
            return False
'''
        
        with open(os.path.join(self.command_dir, 'edfa.py'), 'w', encoding='utf-8') as f:
            f.write(edfa_content)
    
    def _parse_module(self, module):
        """解析模块中的类和方法"""
        for name, obj in inspect.getmembers(module, inspect.isclass):
            if obj.__module__ == module.__name__:  # 只处理本模块定义的类
                class_name = name.lower()
                self.commands[class_name] = {
                    'class': obj,
                    'methods': {}
                }
                
                # 解析类的方法
                for method_name, method in inspect.getmembers(obj, inspect.isfunction):
                    if not method_name.startswith('_'):  # 忽略私有方法
                        signature = inspect.signature(method)
                        parameters = []
                        
                        # 解析参数信息
                        for param_name, param in signature.parameters.items():
                            if param_name != 'self':  # 跳过self参数
                                param_info = {
                                    'name': param_name,
                                    'default': param.default if param.default != inspect.Parameter.empty else None,
                                    'annotation': param.annotation if param.annotation != inspect.Parameter.empty else None,
                                    'required': param.default == inspect.Parameter.empty
                                }
                                parameters.append(param_info)
                        
                        method_info = {
                            'method': method,
                            'signature': signature,
                            'parameters': parameters,
                            'doc': inspect.getdoc(method) or ''
                        }
                        self.commands[class_name]['methods'][method_name] = method_info
    
    def get_commands(self) -> List[str]:
        """获取所有顶级命令"""
        return list(self.commands.keys())
    
    def get_methods(self, command: str) -> List[str]:
        """获取指定命令的所有方法"""
        if command in self.commands:
            return list(self.commands[command]['methods'].keys())
        return []
    
    def get_method_info(self, command: str, method: str) -> Optional[Dict]:
        """获取方法信息"""
        if command in self.commands and method in self.commands[command]['methods']:
            return self.commands[command]['methods'][method]
        return None
    
    def get_method_parameters(self, command: str, method: str) -> List[Dict]:
        """获取方法参数信息"""
        method_info = self.get_method_info(command, method)
        if method_info:
            return method_info['parameters']
        return []
    
    def get_class(self, command: str):
        """获取命令对应的类"""
        if command in self.commands:
            return self.commands[command]['class']
        return None


class InstanceManager:
    """实例管理器，管理创建的对象实例"""
    
    def __init__(self, command_registry=None):
        self.instances = {}  # {instance_name: instance_object}
        self.command_registry = command_registry
        self.instance_counters = {}  # {class_name: counter} 用于自动生成实例名
    
    def generate_instance_name(self, class_name: str) -> str:
        """为指定类自动生成实例名"""
        if class_name not in self.instance_counters:
            self.instance_counters[class_name] = 0
        
        while True:
            self.instance_counters[class_name] += 1
            instance_name = f"{class_name}{self.instance_counters[class_name]}"
            # 确保生成的名称不与现有实例冲突
            if instance_name not in self.instances:
                return instance_name
    
    def add_instance(self, name: str, instance: Any) -> bool:
        """添加实例，返回是否成功添加"""
        # 检查实例名是否包含空格
        if ' ' in name:
            return False
        # 检查实例名是否与类名冲突
        if self.command_registry and name in self.command_registry.get_commands():
            return False
        
        self.instances[name] = instance
        return True
    
    def is_valid_instance_name(self, name: str) -> bool:
        """检查实例名是否有效（不与类名冲突且不包含空格）"""
        # 检查是否包含空格
        if ' ' in name:
            return False
        # 检查是否与类名冲突
        if self.command_registry and name in self.command_registry.get_commands():
            return False
        return True
    
    def get_instance(self, name: str) -> Optional[Any]:
        """获取实例"""
        return self.instances.get(name)
    
    def remove_instance(self, name: str):
        """删除实例"""
        if name in self.instances:
            del self.instances[name]
    
    def list_instances(self) -> List[str]:
        """列出所有实例名"""
        return list(self.instances.keys())


class CommandParser:
    """命令解析器"""
    
    @staticmethod
    def parse(command_line: str) -> Dict[str, Any]:
        """解析命令行，只支持命名参数格式"""
        # 处理实例创建语法 (> instance_name)
        if '>' in command_line:
            parts = command_line.split('>')
            command_part = parts[0].strip()
            instance_name = parts[1].strip() if len(parts) > 1 else None
        else:
            command_part = command_line.strip()
            instance_name = None
        
        # 分割命令和参数
        tokens = command_part.split()
        if not tokens:
            return {'type': 'empty'}
        
        # 只解析命名参数（param_name value 格式）
        parsed_args = {}
        
        if len(tokens) > 2:  # 有参数
            args = tokens[2:]
            i = 0
            while i < len(args):
                # 必须是成对的参数名和参数值
                if i + 1 < len(args):
                    param_name = args[i]
                    param_value = args[i + 1]
                    parsed_args[param_name] = param_value
                    i += 2
                else:
                    # 奇数个参数，最后一个参数没有值，忽略或报错
                    break
        
        return {
            'type': 'command',
            'tokens': tokens,
            'command': tokens[0] if tokens else None,
            'method': tokens[1] if len(tokens) > 1 else None,
            'positional_args': [],  # 不再使用位置参数
            'named_args': parsed_args,
            'instance_name': instance_name,
            'raw': command_line
        }
    
    @staticmethod
    def _looks_like_param_name(token: str) -> bool:
        """判断token是否看起来像参数名"""
        # 简单的启发式：如果包含等号或者是已知的参数名模式
        return '=' in token or token.isalpha()


class CommandExecutor:
    """命令执行器"""
    
    def __init__(self, command_dir: str = 'commands'):
        self.registry = CommandRegistry(command_dir)
        self.instance_manager = InstanceManager(self.registry)  # 传入registry引用
    
    def execute(self, command_line: str) -> Optional[str]:
        """执行命令"""
        if not command_line.strip():
            return None
        
        # 检查是否是文档查询（以 ? 结尾）
        if command_line.strip().endswith('?'):
            return self._handle_doc_query(command_line.strip()[:-1].strip())
        
        parsed = CommandParser.parse(command_line)
        
        if parsed['type'] == 'empty':
            return None
        
        command = parsed['command']
        method = parsed['method']
        instance_name = parsed['instance_name']
        
        if not command:
            return None
        
        # 检查是否是实例方法调用
        if self.instance_manager.get_instance(command):
            return self._execute_instance_method(parsed)
        
        # 检查是否是类方法调用
        if command in self.registry.get_commands():
            return self._execute_class_method(parsed)
        
        return f"未知命令: {command}"
    
    def _handle_doc_query(self, command_line: str) -> str:
        """处理文档查询请求"""
        tokens = command_line.split()
        
        if len(tokens) < 2:
            return "文档查询格式: <命令/实例> <方法名>?"
        
        command_or_instance = tokens[0]
        method_name = tokens[1]
        
        # 检查是否是实例方法
        if self.instance_manager.get_instance(command_or_instance):
            instance = self.instance_manager.get_instance(command_or_instance)
            class_name = instance.__class__.__name__.lower()
            method_info = self.registry.get_method_info(class_name, method_name)
            
            if method_info:
                doc = method_info['doc']
                if doc:
                    return f"方法 {method_name} 文档:\n{doc}"
                else:
                    return f"方法 {method_name} 没有文档说明"
            else:
                return f"实例 {command_or_instance} 没有方法 {method_name}"
        
        # 检查是否是类方法
        elif command_or_instance in self.registry.get_commands():
            method_info = self.registry.get_method_info(command_or_instance, method_name)
            
            if method_info:
                doc = method_info['doc']
                if doc:
                    return f"方法 {method_name} 文档:\n{doc}"
                else:
                    return f"方法 {method_name} 没有文档说明"
            else:
                return f"命令 {command_or_instance} 没有方法 {method_name}"
        
        else:
            return f"未找到命令或实例: {command_or_instance}"
    
    def _execute_instance_method(self, parsed: Dict[str, Any]) -> str:
        """执行实例方法"""
        instance_name = parsed['command']
        method_name = parsed['method']
        instance = self.instance_manager.get_instance(instance_name)
        
        if not method_name:
            # 显示实例可用方法
            class_name = instance.__class__.__name__.lower()
            methods = self.registry.get_methods(class_name)
            return f"实例 {instance_name} 可用方法: {', '.join(methods)}"
        
        if hasattr(instance, method_name):
            try:
                # 获取方法参数信息
                class_name = instance.__class__.__name__.lower()
                method_info = self.registry.get_method_info(class_name, method_name)
                
                # 构建参数
                args, kwargs = self._build_method_args(method_info, parsed)
                
                method = getattr(instance, method_name)
                result = method(*args, **kwargs)
                return f"方法 {method_name} 执行完成"
            except Exception as e:
                return f"执行方法 {method_name} 时出错: {e}"
        else:
            return f"实例 {instance_name} 没有方法 {method_name}"
    
    def _execute_class_method(self, parsed: Dict[str, Any]) -> str:
        """执行类方法"""
        class_name = parsed['command']
        method_name = parsed['method']
        instance_name = parsed['instance_name']
        
        if not method_name:
            # 显示类可用方法
            methods = self.registry.get_methods(class_name)
            return f"命令 {class_name} 可用方法: {', '.join(methods)}"
        
        cls = self.registry.get_class(class_name)
        if not cls:
            return f"未找到命令: {class_name}"
        
        method_info = self.registry.get_method_info(class_name, method_name)
        if not method_info:
            return f"命令 {class_name} 没有方法 {method_name}"
        
        # 如果指定了实例名，先验证实例名是否有效
        if instance_name:
            if not self.instance_manager.is_valid_instance_name(instance_name):
                return f"错误: 实例名 '{instance_name}' 与现有类名冲突或包含空格等非法字符，请使用其他名称, 如: wss1、edfa1, m1, m2 ..."
        
        try:
            # 创建实例
            instance = cls()
            
            # 构建参数
            args, kwargs = self._build_method_args(method_info, parsed)
            
            method = getattr(instance, method_name)
            result = method(*args, **kwargs)
            
            # 检查是否需要保存实例（connect方法或指定了实例名）
            should_save_instance = instance_name is not None or method_name == 'connect'
            
            if should_save_instance:
                # 如果没有指定实例名但是connect方法，自动生成实例名
                if not instance_name and method_name == 'connect':
                    instance_name = self.instance_manager.generate_instance_name(class_name)
                
                if result and hasattr(result, '__class__'):  # 如果方法返回了实例
                    success = self.instance_manager.add_instance(instance_name, result)
                else:
                    success = self.instance_manager.add_instance(instance_name, instance)
                
                if success:
                    return f"方法 {method_name} 执行完成，实例已保存为 {instance_name}"
                else:
                    return f"错误: 无法保存实例 '{instance_name}'，名称与类名冲突"
            else:
                return f"方法 {method_name} 执行完成"
                
        except Exception as e:
            return f"执行方法 {method_name} 时出错: {e}"
    
    def _build_method_args(self, method_info: Dict, parsed: Dict) -> Tuple[List, Dict]:
        """根据方法信息和解析结果构建参数，只使用命名参数"""
        if not method_info:
            return [], parsed['named_args']
        
        parameters = method_info['parameters']
        kwargs = {}
        
        # 只处理命名参数
        for param_name, param_value in parsed['named_args'].items():
            # 查找匹配的参数
            for param in parameters:
                if param['name'] == param_name:
                    kwargs[param_name] = param_value
                    break
        
        return [], kwargs  # 不使用位置参数，只返回命名参数


class CustomCompleter(Completer):
    """增强的自动补全器，支持参数名补全"""
    
    def __init__(self, registry: CommandRegistry, instance_manager: InstanceManager):
        self.registry = registry
        self.instance_manager = instance_manager
    
    def get_completions(self, document, complete_event):
        text = document.text_before_cursor
        tokens = text.split()
        
        # 处理实例创建语法
        if '>' in text:
            # 在 > 后面，不提供补全
            return
        
        if not tokens:
            # 空输入，提示所有命令和实例
            for cmd in self.registry.get_commands():
                yield Completion(cmd, start_position=0, display_meta="命令")
            for instance in self.instance_manager.list_instances():
                yield Completion(instance, start_position=0, display_meta="实例")
        
        elif len(tokens) == 1:
            # 检查是否以空格结尾（用户已经输入完整的第一个token并敲了空格）
            if text.endswith(' '):
                first_token = tokens[0]
                # 如果是实例名，提示该实例的所有方法
                if self.instance_manager.get_instance(first_token):
                    instance = self.instance_manager.get_instance(first_token)
                    class_name = instance.__class__.__name__.lower()
                    methods = self.registry.get_methods(class_name)
                    
                    for method in methods:
                        # 获取方法的参数信息作为显示元数据
                        method_info = self.registry.get_method_info(class_name, method)
                        if method_info:
                            params = [p['name'] for p in method_info['parameters']]
                            meta = f"({', '.join(params)})"
                        else:
                            meta = "方法"
                        
                        yield Completion(method, start_position=0, display_meta=meta)
                
                # 如果是命令名，提示该命令的所有方法
                elif first_token in self.registry.get_commands():
                    methods = self.registry.get_methods(first_token)
                    
                    for method in methods:
                        # 获取方法的参数信息作为显示元数据
                        method_info = self.registry.get_method_info(first_token, method)
                        if method_info:
                            params = [p['name'] for p in method_info['parameters']]
                            meta = f"({', '.join(params)})"
                        else:
                            meta = "方法"
                        
                        yield Completion(method, start_position=0, display_meta=meta)
            else:
                # 第一个token未完成，匹配命令或实例名
                prefix = tokens[0]
                
                # 匹配命令
                for cmd in self.registry.get_commands():
                    if cmd.startswith(prefix):
                        yield Completion(cmd, start_position=-len(prefix), display_meta="命令")
                
                # 匹配实例名
                for instance in self.instance_manager.list_instances():
                    if instance.startswith(prefix):
                        yield Completion(instance, start_position=-len(prefix), display_meta="实例")
        
        elif len(tokens) == 2:
            # 检查是否以空格结尾（用户已经输入完整的方法名并敲了空格）
            if text.endswith(' '):
                # 用户已经完成方法名输入，开始提示参数名
                first_token = tokens[0]
                method_token = tokens[1]
                
                # 确定类名
                class_name = None
                if self.instance_manager.get_instance(first_token):
                    instance = self.instance_manager.get_instance(first_token)
                    class_name = instance.__class__.__name__.lower()
                elif first_token in self.registry.get_commands():
                    class_name = first_token
                
                if class_name:
                    parameters = self.registry.get_method_parameters(class_name, method_token)
                    if parameters:
                        for param in parameters:
                            param_name = param['name']
                            required = param['required']
                            default = param['default']
                            
                            meta = "必需" if required else f"可选 (默认: {default})"
                            yield Completion(param_name, start_position=0, display_meta=meta)
            else:
                # 第二个token未完成，提示方法名
                first_token = tokens[0]
                prefix = tokens[1]
                
                methods = []
                
                # 如果是实例，获取实例的方法
                if self.instance_manager.get_instance(first_token):
                    instance = self.instance_manager.get_instance(first_token)
                    class_name = instance.__class__.__name__.lower()
                    methods = self.registry.get_methods(class_name)
                
                # 如果是命令，获取命令的方法
                elif first_token in self.registry.get_commands():
                    methods = self.registry.get_methods(first_token)
                
                for method in methods:
                    if method.startswith(prefix):
                        # 获取方法的参数信息作为显示元数据
                        if self.instance_manager.get_instance(first_token):
                            instance = self.instance_manager.get_instance(first_token)
                            class_name = instance.__class__.__name__.lower()
                        else:
                            class_name = first_token
                        
                        method_info = self.registry.get_method_info(class_name, method)
                        if method_info:
                            params = [p['name'] for p in method_info['parameters']]
                            meta = f"({', '.join(params)})"
                        else:
                            meta = "方法"
                        
                        yield Completion(method, start_position=-len(prefix), display_meta=meta)
        
        else:
            # 第三个token及以后，提示参数名
            first_token = tokens[0]
            method_token = tokens[1]
            
            # 确定类名
            class_name = None
            if self.instance_manager.get_instance(first_token):
                instance = self.instance_manager.get_instance(first_token)
                class_name = instance.__class__.__name__.lower()
            elif first_token in self.registry.get_commands():
                class_name = first_token
            
            if class_name:
                parameters = self.registry.get_method_parameters(class_name, method_token)
                if parameters:
                    # 获取当前输入的前缀
                    current_prefix = tokens[-1] if text.endswith(' ') == False else ''
                    
                    # 分析已经使用的参数
                    used_params = set()
                    for i in range(2, len(tokens) - 1, 2):  # 每两个token为一组（参数名 参数值）
                        if i < len(tokens):
                            used_params.add(tokens[i])
                    
                    # 提示未使用的参数名
                    for param in parameters:
                        param_name = param['name']
                        if param_name not in used_params and param_name.startswith(current_prefix):
                            # 构建显示信息
                            meta_parts = []
                            if param['required']:
                                meta_parts.append('必需')
                            else:
                                meta_parts.append('可选')
                            
                            if param['default'] is not None:
                                meta_parts.append(f"默认: {param['default']}")
                            
                            meta = ' | '.join(meta_parts)
                            
                            yield Completion(
                                param_name,
                                start_position=-len(current_prefix),
                                display_meta=meta
                            )


def main():
    """主程序入口"""
    print_formatted_text(HTML('<ansigreen>欢迎使用增强版CLI终端程序!</ansigreen>'))
    print_formatted_text(HTML('<ansiyellow>支持参数名补全和智能提示</ansiyellow>'))
    print_formatted_text(HTML('<ansiyellow>输入 "help" 查看帮助，输入 "exit" 退出程序</ansiyellow>'))
    
    # 初始化核心组件
    executor = CommandExecutor()
    completer = CustomCompleter(executor.registry, executor.instance_manager)
    
    # 创建带历史记录的session
    session = PromptSession(
        history=FileHistory('cli_history.txt'),
        completer=completer,
        complete_while_typing=True
    )
    
    while True:
        try:
            text = session.prompt('CLI> ')
            
            if text.lower() in ['exit', 'quit']:
                print_formatted_text(HTML('<ansigreen>再见!</ansigreen>'))
                break
            
            if text.lower() == 'help':
                print_help(executor)
                continue
            
            if text.lower() == 'instances':
                instances = executor.instance_manager.list_instances()
                if instances:
                    print(f"当前实例: {', '.join(instances)}")
                else:
                    print("当前没有活动实例")
                continue
            
            # 执行命令
            result = executor.execute(text)
            if result:
                print(result)
        
        except KeyboardInterrupt:
            continue  # Ctrl+C 不退出
        except EOFError:
            break  # Ctrl+D 退出
        except Exception as e:
            print_formatted_text(HTML(f'<ansired>错误: {e}</ansired>'))


def print_help(executor: CommandExecutor):
    """打印帮助信息"""
    print_formatted_text(HTML('<ansiblue>可用命令:</ansiblue>'))
    
    for cmd in executor.registry.get_commands():
        methods = executor.registry.get_methods(cmd)
        print(f"  {cmd}: {', '.join(methods)}")
        
        # 显示每个方法的参数
        for method in methods:
            params = executor.registry.get_method_parameters(cmd, method)
            if params:
                param_strs = []
                for param in params:
                    param_str = param['name']
                    if not param['required']:
                        param_str = f"[{param_str}]"
                    if param['default'] is not None:
                        param_str += f"={param['default']}"
                    param_strs.append(param_str)
                print(f"    {method}({', '.join(param_strs)})")
    
    print_formatted_text(HTML('<ansiblue>\n特殊命令:</ansiblue>'))
    print("  help - 显示此帮助信息")
    print("  instances - 显示当前活动实例")
    print("  exit/quit - 退出程序")
    
    print_formatted_text(HTML('<ansiblue>\n使用示例:</ansiblue>'))
    print("  edfa connect ip 192.168.1.1 > edfa1        # 使用参数名")
    print("  edfa connect 192.168.1.1 admin > edfa1     # 位置参数")
    print("  edfa connect ip 192.168.1.1 username admin password mypass > edfa1  # 混合使用")
    print("  edfa1 show_edfa id 123                      # 实例方法调用")
    print("  edfa1 set_gain gain_value 15                # 带参数名的调用")


if __name__ == '__main__':
    main()