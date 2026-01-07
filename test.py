from netmiko import ConnectHandler
import getpass

def activate_switch_port():
    # 1. 交互式获取参数
    target_ip = input("请输入交换机 IP: ")
    port_name = input("请输入要激活的端口号 (如 Gi0/1): ")
    username = input("用户名: ")
    password = getpass.getpass("密码: ") # 隐藏输入

    device = {
        'device_type': 'cisco_ios',
        'host': target_ip,
        'username': username,
        'password': password,
    }

    try:
        with ConnectHandler(**device) as net_connect:
            net_connect.enable()
            
            print(f"[*] 正在检查端口 {port_name} 的当前状态...")
            
            # 2. 检查当前配置
            # 注意：某些厂商命令不同，思科是 show running-config interface xxx
            check_command = f"show running-config interface {port_name}"
            current_config = net_connect.send_command(check_command)

            # 3. 逻辑判断：如果配置中已经包含 "description" 字样
            if "description" in current_config.lower():
                print(f"[!] 警告：端口 {port_name} 似乎已经在使用中（已有描述）。")
                print("为了安全，脚本已停止操作。")
                return

            # 4. 执行激活配置
            print(f"[*] 端口 {port_name} 为空闲状态，正在准备激活...")
            
            config_cmds = [
                f"interface {port_name}",
                "description Configured_by_Python_Script",
                "switchport mode access",
                "switchport access vlan 100",
                "spanning-tree portfast",
                "no shutdown"
            ]
            
            output = net_connect.send_config_set(config_cmds)
            print("[OK] 配置已下发：")
            print(output)

            # 5. 保存并验证
            net_connect.send_command("write memory")
            final_check = net_connect.send_command(f"show interface {port_name} status")
            print("--- 当前端口状态 ---")
            print(final_check)

    except Exception as e:
        print(f"[ERROR] 操作失败: {e}")

if __name__ == "__main__":
    activate_switch_port()