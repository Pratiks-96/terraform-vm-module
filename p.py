#!/usr/bin/env python3

"""
disk_check.py

Connects to multiple Linux servers using SSH and runs `df -h /`
to check root filesystem disk usage.

Requirements:
    pip install paramiko

Run:
    python3 disk_check.py
"""

import paramiko

# -------------------------------------------------------------------
# Update these values with your actual VM IP addresses
# -------------------------------------------------------------------
servers = [
    {
        "host": "20.219.139.194",   # Replace with Server 1 IP
        "user": "azureuser",
        "key": "/home/azureuser/.ssh/id_rsa"
    },
    {
        "host": "20.193.130.4",   # Replace with Server 2 IP
        "user": "azureuser",
        "key": "/home/azureuser/.ssh/id_rsa"
    }
]

# Command to run on remote servers
command = "df -h /"


def run_command(server):
    """Connect to a server and run the command."""
    print(f"\n{'=' * 60}")
    print(f"Connecting to {server['host']}...")
    print(f"{'=' * 60}")

    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        ssh.connect(
            hostname=server["host"],
            username=server["user"],
            key_filename=server["key"],
            timeout=10
        )

        stdin, stdout, stderr = ssh.exec_command(command)

        output = stdout.read().decode().strip()
        error = stderr.read().decode().strip()

        if output:
            print(output)

        if error:
            print("\nERROR:")
            print(error)

    except Exception as e:
        print(f"Failed to connect to {server['host']}")
        print(f"Reason: {e}")

    finally:
        ssh.close()


def main():
    for server in servers:
        run_command(server)


if __name__ == "__main__":
    main()
