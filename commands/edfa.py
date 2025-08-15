from utils import print_success, print_error, print_device_info, print_status

class EDFA:
    def connect(self, ip, username='admin', password='Admin_123'):
        self.ip = ip
        self.connected = True
        print_status("connected", f"已连接到EDFA设备: {ip}")
        return self
    
    def show_edfa(self, id=None):
        if not self.connected:
            print_error("设备未连接")
            return
        
        info = {
            'ip': self.ip,
            'status': 'connected',
            'gain': self.gain,
            'id': id or 'default'
        }
        print_device_info(info)
        return info
    
    def set_gain(self, gain_value):
        if not self.connected:
            print_error("设备未连接")
            return False
        
        try:
            self.gain = float(gain_value)
            print_success(f"增益已设置为: {self.gain}")
            return True
        except ValueError:
            print_error("无效的增益值")
            return False