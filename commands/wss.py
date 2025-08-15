from utils import print_success, print_error, print_device_info, print_status, print_warning, print_info

class WSS:
    def __init__(self):
        self.connected = False
        self.ip = None
        self.channels = {}  # {channel_id: {'wavelength': float, 'attenuation': float, 'status': str}}
        self.port_count = 8  # 默认8端口
    
    def connect(self, ip, username='admin', password='Admin_123', port_count=8):
        """
        连接WSS设备
        :param ip: IP地址
        :param username: 用户名
        :param password: 密码
        :param port_count: 端口数量
        :return: WSS实例
        """
        self.ip = ip
        self.connected = True
        self.port_count = int(port_count)
        print_status("connected", f"已连接到WSS设备: {ip}，端口数: {self.port_count}")
        return self
    
    def show_wss(self, port=None):
        """
        显示WSS设备信息
        :param port: 端口号（可选）
        :return: 设备信息
        """
        if not self.connected:
            print_error("设备未连接")
            return
        
        if port:
            # 显示特定端口信息
            port_num = int(port)
            if port_num < 1 or port_num > self.port_count:
                print_error(f"端口号无效，有效范围: 1-{self.port_count}")
                return
            
            port_info = {
                'ip': self.ip,
                'port': port_num,
                'status': 'active' if port_num in self.channels else 'inactive',
                'channels': len([ch for ch in self.channels.values() if ch.get('port') == port_num])
            }
            print_device_info(port_info)
            return port_info
        else:
            # 显示整体设备信息
            info = {
                'ip': self.ip,
                'status': 'connected',
                'port_count': self.port_count,
                'active_channels': len(self.channels),
                'total_ports': self.port_count
            }
            print_device_info(info)
            return info
    
    def add_channel(self, channel_id, wavelength, input_port=1, output_port=2, attenuation=0.0):
        """
        添加波长通道
        :param channel_id: 通道ID
        :param wavelength: 波长(nm)
        :param input_port: 输入端口
        :param output_port: 输出端口
        :param attenuation: 衰减值(dB)
        :return: 操作结果
        """
        if not self.connected:
            print_error("设备未连接")
            return False
        
        try:
            channel_id = int(channel_id)
            wavelength = float(wavelength)
            input_port = int(input_port)
            output_port = int(output_port)
            attenuation = float(attenuation)
            
            # 验证端口范围
            if input_port < 1 or input_port > self.port_count or output_port < 1 or output_port > self.port_count:
                print_error(f"端口号无效，有效范围: 1-{self.port_count}")
                return False
            
            # 验证波长范围（C波段）
            if wavelength < 1530 or wavelength > 1565:
                print_warning(f"波长 {wavelength}nm 超出C波段范围 (1530-1565nm)")
            
            self.channels[channel_id] = {
                'wavelength': wavelength,
                'input_port': input_port,
                'output_port': output_port,
                'attenuation': attenuation,
                'status': 'active'
            }
            
            print_success(f"通道 {channel_id} 已添加: {wavelength}nm, {input_port}→{output_port}, 衰减: {attenuation}dB")
            return True
            
        except ValueError as e:
            print_error(f"参数格式错误: {e}")
            return False
    
    def remove_channel(self, channel_id):
        """
        删除波长通道
        :param channel_id: 通道ID
        :return: 操作结果
        """
        if not self.connected:
            print_error("设备未连接")
            return False
        
        try:
            channel_id = int(channel_id)
            if channel_id in self.channels:
                channel_info = self.channels[channel_id]
                del self.channels[channel_id]
                print_success(f"通道 {channel_id} 已删除 (波长: {channel_info['wavelength']}nm)")
                return True
            else:
                print_warning(f"通道 {channel_id} 不存在")
                return False
                
        except ValueError:
            print_error("通道ID必须是数字")
            return False
    
    def set_attenuation(self, channel_id, attenuation):
        """
        设置通道衰减
        :param channel_id: 通道ID
        :param attenuation: 衰减值(dB)
        :return: 操作结果
        """
        if not self.connected:
            print_error("设备未连接")
            return False
        
        try:
            channel_id = int(channel_id)
            attenuation = float(attenuation)
            
            if channel_id not in self.channels:
                print_error(f"通道 {channel_id} 不存在")
                return False
            
            if attenuation < 0 or attenuation > 30:
                print_warning(f"衰减值 {attenuation}dB 超出常规范围 (0-30dB)")
            
            old_attenuation = self.channels[channel_id]['attenuation']
            self.channels[channel_id]['attenuation'] = attenuation
            
            print_success(f"通道 {channel_id} 衰减已从 {old_attenuation}dB 设置为 {attenuation}dB")
            return True
            
        except ValueError as e:
            print_error(f"参数格式错误: {e}")
            return False
    
    def list_channels(self):
        """
        列出所有通道
        :return: 通道列表
        """
        if not self.connected:
            print_error("设备未连接")
            return []
        
        if not self.channels:
            print_info("当前没有配置的通道")
            return []
        
        print_info("当前配置的通道:")
        for channel_id, channel_info in self.channels.items():
            wavelength = channel_info['wavelength']
            input_port = channel_info['input_port']
            output_port = channel_info['output_port']
            attenuation = channel_info['attenuation']
            status = channel_info['status']
            
            print(f"  通道 {channel_id}: {wavelength}nm, {input_port}→{output_port}, {attenuation}dB, {status}")
        
        return list(self.channels.keys())
    
    def switch_channel(self, channel_id, new_output_port):
        """
        切换通道输出端口
        :param channel_id: 通道ID
        :param new_output_port: 新的输出端口
        :return: 操作结果
        """
        if not self.connected:
            print_error("设备未连接")
            return False
        
        try:
            channel_id = int(channel_id)
            new_output_port = int(new_output_port)
            
            if channel_id not in self.channels:
                print_error(f"通道 {channel_id} 不存在")
                return False
            
            if new_output_port < 1 or new_output_port > self.port_count:
                print_error(f"端口号无效，有效范围: 1-{self.port_count}")
                return False
            
            old_port = self.channels[channel_id]['output_port']
            self.channels[channel_id]['output_port'] = new_output_port
            
            wavelength = self.channels[channel_id]['wavelength']
            print_success(f"通道 {channel_id} ({wavelength}nm) 已从端口 {old_port} 切换到端口 {new_output_port}")
            return True
            
        except ValueError as e:
            print_error(f"参数格式错误: {e}")
            return False
    
    def reset_all(self):
        """
        重置所有通道配置
        :return: 操作结果
        """
        if not self.connected:
            print_error("设备未连接")
            return False
        
        channel_count = len(self.channels)
        self.channels.clear()
        print_success(f"已清除所有 {channel_count} 个通道配置")
        return True