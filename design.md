## 目标：开发一个通用的通信设备，如光模块，板卡，子系统的cli终端程序。
## 技术栈：python
## 需求：
1. 根据当前输入实时提示下一级菜单和参数帮助
2. 支持命令行历史记录
3. 支持命令行自动补全
## 要求：
1. 支持linux和windows
2. 根据读取python 类文件自动生成菜单，如：
```python
class EDFA:
    def __init__(self):
        pass

    def connet(self, ip, username='admin', password='Admin_123'):
        """
        连接EDFA
        :param ip:
        :param username:
        :param password:
        :return:    
        """
        pass

    def show_edfa(self, id):
        """
        显示EDFA信息
        :param id:
        :return:    
        """
        pass

    def set_gain(self):
        """
        设置增益
        :return:
        """
        pass    
```
以上类文件自动生成菜单，对应的命令为：
edfa
edfa connet ip 10.3.129.217 username admin password Admin_123 > edfa1
edfa1 show_edfa
edfa1 set_gain 10