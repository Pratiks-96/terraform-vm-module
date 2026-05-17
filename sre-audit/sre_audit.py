#!/usr/bin/env python3

import os
from datetime import datetime
import paramiko
from inventory import SERVERS

REPORT_DIR = "reports"
os.makedirs(REPORT_DIR, exist_ok=True)

COMMANDS = {
    "Hostname": "hostname",
    "Current Time": "date",
    "Uptime": "uptime",
    "OS Version": "cat /etc/os-release | grep PRETTY_NAME",
    "Kernel": "uname -r",
    "CPU Load": "top -bn1 | grep 'load average'",
    "Memory Usage": "free -m",
    "Disk Usage": "df -h /",
    "Logged In Users": "who",
    "All Users": "cut -d: -f1 /etc/passwd",
    "Sudo Users": "getent group sudo",
    "SSH Authorized Keys": "cat ~/.ssh/authorized_keys 2>/dev/null || echo 'No authorized_keys file'",
    "Recent SSH Logins": "sudo grep 'Accepted publickey' /var/log/auth.log | tail -10 || journalctl -u ssh --no-pager | tail -10",
    "Nginx Status": "systemctl is-active nginx 2>/dev/null || echo 'not installed'",
    "Docker Status": "systemctl is-active docker 2>/dev/null || echo 'not installed'",
    "Kubelet Status": "systemctl is-active kubelet 2>/dev/null || echo 'not installed'",
    "SSH Status": "systemctl is-active ssh",
    "Listening Ports": "ss -tulpn | head -20",
    "Docker Containers": "docker ps --format 'table {{.Names}}\t{{.Status}}' 2>/dev/null || echo 'Docker not installed'",
    "Kubernetes Nodes": "kubectl get nodes 2>/dev/null || echo 'kubectl not installed'",
}


def run_command(ssh, command):
    stdin, stdout, stderr = ssh.exec_command(command)
    output = stdout.read().decode().strip()
    error = stderr.read().decode().strip()
    if error and not output:
        return error
    return output or "No output"



def save_report(host, content):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = os.path.join(REPORT_DIR, f"{host}_{timestamp}.txt")
    with open(filename, "w") as f:
        f.write(content)
    print(f"Report saved: {filename}")



def audit_server(server):
    host = server["host"]
    print(f"\nConnecting to {host}...")

    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        ssh.connect(
            hostname=host,
            username=server["user"],
            key_filename=server["key"],
            timeout=10,
        )

        report = []
        report.append("=" * 80)
        report.append(f"SRE AUDIT REPORT FOR {host}")
        report.append("=" * 80)
        report.append("")

        for title, command in COMMANDS.items():
            report.append(f"\n### {title}\n")
            output = run_command(ssh, command)
            report.append(output)
            report.append("-" * 80)

        save_report(host, "\n".join(report))

    except Exception as e:
        print(f"Failed to connect to {host}: {e}")

    finally:
        ssh.close()



def main():
    for server in SERVERS:
        audit_server(server)


if __name__ == "__main__":
    main()
