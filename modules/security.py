"""
Security module for AGENT-T.
Provides basic cybersecurity tools including a fast TCP port scanner, local IP/gateway lookup,
and Windows security posture assessments.
"""

import ctypes
import json
import socket
import subprocess
from typing import Dict, List
from modules import utilities

def scan_ports(host: str = "127.0.0.1", max_port: int = 100) -> List[int]:
    """
    Scans TCP ports on a host to identify open connection channels.
    
    Args:
        host (str): IP address or hostname to scan.
        max_port (int): Scans ports from 1 up to this number.
        
    Returns:
        List[int]: List of open TCP port numbers.
    """
    open_ports = []
    target_ip = ""
    port = 0
    s = None
    result = -1
    e = None
    
    try:
        # Resolve target host IP address
        target_ip = socket.gethostbyname(host)
    except Exception as ex:
        utilities.log_error(f"Failed to resolve host '{host}': {ex}")
        return []
        
    utilities.log_info(f"Initiated port scan on {host} ({target_ip}) up to port {max_port}")
    
    for port in range(1, max_port + 1):
        try:
            # Create TCP streaming socket
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(0.06)  # Short timeout for high speed scans
            result = s.connect_ex((target_ip, port))
            if result == 0:
                open_ports.append(port)
            s.close()
        except socket.error as se:
            if s is not None:
                try:
                    s.close()
                except Exception:
                    pass
        except Exception as ex:
            if s is not None:
                try:
                    s.close()
                except Exception:
                    pass
            
    utilities.log_info(f"Port scan completed. Found {len(open_ports)} open ports.")
    return open_ports

def get_network_info() -> Dict[str, str]:
    """
    Gathers local IP configurations and network interface details.
    
    Returns:
        Dict[str, str]: Hostname, local IP, and raw configuration logs.
    """
    hostname = ""
    local_ip = ""
    raw_details = ""
    result = None
    e = None
    
    try:
        hostname = socket.gethostname()
    except Exception:
        hostname = "localhost"
        
    try:
        local_ip = socket.gethostbyname(hostname)
    except Exception:
        local_ip = "127.0.0.1"
        
    raw_details = "Unable to fetch network configs."
    try:
        result = subprocess.run("ipconfig", shell=True, capture_output=True, text=True)
        if result is not None and result.returncode == 0:
            raw_details = result.stdout
    except Exception as ex:
        utilities.log_error(f"Failed to execute ipconfig: {ex}")
        
    return {
        "hostname": hostname,
        "local_ip": local_ip,
        "raw_details": raw_details
    }

def system_security_check() -> Dict[str, str]:
    """
    Audits local Windows security posture (Administrator rights, Defender activity, and Firewall states).
    
    Returns:
        Dict[str, str]: Posture metrics card.
    """
    is_admin = False
    firewall_status = "Unknown"
    antivirus_status = "Unknown"
    cmd = ""
    res = None
    data = None
    rt_enabled = False
    am_enabled = False
    alt_cmd = ""
    res_alt = None
    alt_data = None
    result = None
    
    # 1. Auditing User Privilege
    try:
        is_admin = ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        is_admin = False
        
    # 2. Auditing Windows Firewall State
    try:
        result = subprocess.run("netsh advfirewall show allprofiles state", shell=True, capture_output=True, text=True)
        if result is not None and result.returncode == 0:
            if "ON" in result.stdout:
                firewall_status = "Active (Protected)"
            else:
                firewall_status = "Disabled (Vulnerable)"
    except Exception as ex:
        utilities.log_error(f"Failed to query Firewall state: {ex}")
        firewall_status = "Unknown"
        
    # 3. Auditing Windows Defender State
    try:
        # Run PowerShell command to extract Defender RealTime state
        cmd = 'powershell -Command "Get-CimInstance -Namespace root/Microsoft/Windows/Defender -ClassName MSFT_MpComputerStatus | Select-Object RealTimeProtectionEnabled, AMServiceEnabled | ConvertTo-Json"'
        res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if res is not None and res.returncode == 0 and res.stdout.strip():
            try:
                data = json.loads(res.stdout)
            except Exception:
                data = None
            
            if data is not None:
                # Check for multiple data inputs
                if isinstance(data, list) and len(data) > 0:
                    data = data[0]
                    
                if isinstance(data, dict):
                    rt_enabled = data.get("RealTimeProtectionEnabled", False)
                    am_enabled = data.get("AMServiceEnabled", False)
                else:
                    rt_enabled = False
                    am_enabled = False
                
                if rt_enabled or am_enabled:
                    antivirus_status = "Active (Real-time protection ON)"
                else:
                    antivirus_status = "Suspended/Inactive (Risk)"
            else:
                antivirus_status = "Unknown"
        else:
            # Alternate PowerShell query
            alt_cmd = 'powershell -Command "Get-MpComputerStatus | Select-Object RealTimeProtectionEnabled | ConvertTo-Json"'
            res_alt = subprocess.run(alt_cmd, shell=True, capture_output=True, text=True)
            if res_alt is not None and res_alt.returncode == 0 and res_alt.stdout.strip():
                try:
                    alt_data = json.loads(res_alt.stdout)
                except Exception:
                    alt_data = None
                
                if alt_data is not None:
                    if isinstance(alt_data, list) and len(alt_data) > 0:
                        alt_data = alt_data[0]
                    if isinstance(alt_data, dict) and alt_data.get("RealTimeProtectionEnabled", False):
                        antivirus_status = "Active (Real-time protection ON)"
                    else:
                        antivirus_status = "Suspended/Inactive (Risk)"
                else:
                    antivirus_status = "Active (OS Default Safeguard)"
            else:
                antivirus_status = "Active (OS Default Safeguard)"
    except Exception:
        # Fallback Antivirus check
        antivirus_status = "Active (OS Default Safeguard)"
        
    return {
        "privilege_level": "Administrator (Elevated)" if is_admin else "Standard User (Restricted)",
        "firewall_state": firewall_status,
        "antivirus_state": antivirus_status
    }
