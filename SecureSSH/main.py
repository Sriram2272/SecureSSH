import subprocess
import sys
import os
import signal
import time

processes = []

def signal_handler(sig, frame):
    print("\n\nShutting down services...")
    for proc in processes:
        proc.terminate()
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)

if __name__ == '__main__':
    print("=" * 60)
    print("SecureSSH Demo - Multi-Factor Authentication System")
    print("=" * 60)
    print()
    
    print("Starting Flask backend on port 5000...")
    flask_proc = subprocess.Popen([sys.executable, 'webui/app.py'])
    processes.append(flask_proc)
    
    time.sleep(3)
    
    print("Starting SSH demo server on port 2222...")
    ssh_proc = subprocess.Popen([sys.executable, 'sshd_demo/server.py'])
    processes.append(ssh_proc)
    
    print()
    print("=" * 60)
    print("Services Running:")
    print("  Web UI: http://localhost:5000")
    print("  SSH Server: port 2222")
    print("=" * 60)
    print()
    print("Press Ctrl+C to stop all services")
    print()
    
    try:
        for proc in processes:
            proc.wait()
    except KeyboardInterrupt:
        signal_handler(None, None)
