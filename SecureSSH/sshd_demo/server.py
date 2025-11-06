import asyncio
import asyncssh
import sys
import os
import requests
from rich.console import Console
from rich.panel import Panel

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend.models import User, PublicKey, get_session

console = Console()

API_BASE_URL = 'http://localhost:5000/api'

class SSHServer(asyncssh.SSHServer):
    def __init__(self):
        self._username = None
        self._otp_verified = False
    
    def connection_made(self, conn):
        self._conn = conn
        console.print(f"[blue]🔌 SSH connection from {conn.get_extra_info('peername')[0]}[/blue]")
    
    def connection_lost(self, exc):
        if exc:
            console.print(f"[red]✗ SSH connection error: {exc}[/red]")
        else:
            console.print(f"[dim]Connection closed for user: {self._username}[/dim]")
    
    def begin_auth(self, username):
        self._username = username
        console.print(f"[cyan]👤 Authentication attempt for user: {username}[/cyan]")
        return True
    
    def public_key_auth_supported(self):
        return True
    
    def validate_public_key(self, username, key):
        session = get_session()
        try:
            user = session.query(User).filter_by(username=username).first()
            if not user:
                console.print(f"[yellow]⚠ User not found: {username}[/yellow]")
                return False
            
            key_data = key.export_public_key().decode('utf-8').strip()
            
            pubkeys = session.query(PublicKey).filter_by(user_id=user.id).all()
            for pk in pubkeys:
                if pk.key_data.strip() == key_data:
                    console.print(f"[green]✓ Valid public key for {username}[/green]")
                    return True
            
            console.print(f"[red]✗ Public key not authorized for {username}[/red]")
            return False
        finally:
            session.close()
    
    def password_auth_supported(self):
        return False

class OTPSession(asyncssh.SSHServerSession):
    def __init__(self, username, api_base_url):
        self._username = username
        self._api_base_url = api_base_url
        self._otp_verified = False
    
    def connection_made(self, chan):
        self._chan = chan
    
    def shell_requested(self):
        return True
    
    def session_started(self):
        asyncio.create_task(self._handle_otp_verification())
    
    async def _handle_otp_verification(self):
        try:
            self._chan.write('\r\n')
            self._chan.write('╔══════════════════════════════════════════╗\r\n')
            self._chan.write('║   SecureSSH Multi-Factor Authentication  ║\r\n')
            self._chan.write('╚══════════════════════════════════════════╝\r\n')
            self._chan.write('\r\n')
            
            try:
                response = requests.get(f'{self._api_base_url}/users/{self._username}', timeout=5)
                if response.status_code == 200:
                    user_data = response.json()
                    otp_method = user_data.get('otp_method', 'totp')
                    
                    if otp_method in ['email', 'sms']:
                        self._chan.write(f'Sending OTP via {otp_method.upper()}...\r\n')
                        gen_response = requests.post(
                            f'{self._api_base_url}/users/{self._username}/generate-otp',
                            json={'method': otp_method},
                            timeout=5
                        )
                        if gen_response.status_code == 200:
                            self._chan.write(f"{gen_response.json().get('message', 'OTP sent')}\r\n")
                        else:
                            self._chan.write(f"Warning: Could not send OTP\r\n")
                        await asyncio.sleep(1)
            except Exception as e:
                console.print(f"[yellow]⚠ Could not fetch user info: {e}[/yellow]")
            
            self._chan.write('\r\nEnter your OTP code: ')
            
            otp_code = ''
            max_attempts = 3
            attempts = 0
            
            while attempts < max_attempts:
                char = await self._read_char()
                if char is None:
                    break
                
                if char in ['\r', '\n']:
                    self._chan.write('\r\n')
                    
                    if len(otp_code) == 6:
                        try:
                            response = requests.post(
                                f'{self._api_base_url}/users/{self._username}/verify-otp',
                                json={'code': otp_code},
                                timeout=5
                            )
                            
                            if response.status_code == 200 and response.json().get('verified'):
                                self._otp_verified = True
                                self._chan.write('\r\n')
                                self._chan.write('✓ OTP verified successfully!\r\n')
                                self._chan.write('\r\n')
                                self._chan.write('╔══════════════════════════════════════════╗\r\n')
                                self._chan.write('║        Welcome to SecureSSH Demo!        ║\r\n')
                                self._chan.write('╚══════════════════════════════════════════╝\r\n')
                                self._chan.write('\r\n')
                                self._chan.write(f'Logged in as: {self._username}\r\n')
                                self._chan.write('Multi-factor authentication successful.\r\n')
                                self._chan.write('\r\n')
                                self._chan.write('This is a demo SSH server with MFA.\r\n')
                                self._chan.write('Type "exit" to disconnect.\r\n')
                                self._chan.write('\r\n')
                                
                                console.print(f"[green]✓ OTP verified for {self._username} - Login successful[/green]")
                                
                                await self._handle_shell()
                                return
                            else:
                                attempts += 1
                                if attempts < max_attempts:
                                    self._chan.write(f'✗ Invalid OTP. {max_attempts - attempts} attempts remaining.\r\n')
                                    self._chan.write('Enter your OTP code: ')
                                    otp_code = ''
                                else:
                                    self._chan.write('✗ Maximum attempts reached. Connection closing.\r\n')
                                    console.print(f"[red]✗ OTP verification failed for {self._username}[/red]")
                                    await asyncio.sleep(1)
                                    self._chan.exit(1)
                                    return
                        except Exception as e:
                            self._chan.write(f'Error verifying OTP: {str(e)}\r\n')
                            console.print(f"[red]✗ OTP verification error: {e}[/red]")
                            await asyncio.sleep(1)
                            self._chan.exit(1)
                            return
                    else:
                        self._chan.write('Invalid OTP length. Enter 6 digits: ')
                        otp_code = ''
                
                elif char == '\x03':
                    self._chan.write('^C\r\n')
                    break
                
                elif char == '\x7f':
                    if otp_code:
                        otp_code = otp_code[:-1]
                        self._chan.write('\b \b')
                
                elif char.isprintable() and len(otp_code) < 6:
                    otp_code += char
                    self._chan.write('*')
            
            if not self._otp_verified:
                self._chan.write('\r\nAuthentication failed.\r\n')
                console.print(f"[red]✗ Authentication failed for {self._username}[/red]")
                await asyncio.sleep(1)
                self._chan.exit(1)
        
        except Exception as e:
            console.print(f"[red]✗ Session error: {e}[/red]")
            self._chan.exit(1)
    
    async def _read_char(self):
        try:
            data = await asyncio.wait_for(self._chan.stdin.read(1), timeout=120.0)
            return data.decode('utf-8') if data else None
        except asyncio.TimeoutError:
            self._chan.write('\r\nTimeout. Connection closing.\r\n')
            return None
        except:
            return None
    
    async def _handle_shell(self):
        self._chan.write('$ ')
        
        command = ''
        while True:
            char = await self._read_char()
            if char is None:
                break
            
            if char in ['\r', '\n']:
                self._chan.write('\r\n')
                
                if command.strip() in ['exit', 'quit', 'logout']:
                    self._chan.write('Goodbye!\r\n')
                    self._chan.exit(0)
                    return
                elif command.strip():
                    self._chan.write(f'Command received: {command}\r\n')
                    self._chan.write('(This is a demo shell - only "exit" works)\r\n')
                
                command = ''
                self._chan.write('$ ')
            
            elif char == '\x03':
                self._chan.write('^C\r\n')
                command = ''
                self._chan.write('$ ')
            
            elif char == '\x7f':
                if command:
                    command = command[:-1]
                    self._chan.write('\b \b')
            
            elif char.isprintable():
                command += char
                self._chan.write(char)

def session_factory(username):
    return OTPSession(username, API_BASE_URL)

async def start_ssh_server(host='0.0.0.0', port=2222):
    console.print(Panel.fit(
        "[bold cyan]SecureSSH Demo Server[/bold cyan]\n"
        f"Listening on {host}:{port}\n"
        "Public key + OTP authentication required",
        border_style="cyan"
    ))
    
    key_path = os.path.join(os.path.dirname(__file__), 'ssh_host_key')
    if not os.path.exists(key_path):
        console.print("[yellow]Generating SSH host key...[/yellow]")
        key = asyncssh.generate_private_key('ssh-rsa')
        key.write_private_key(key_path)
        console.print("[green]✓ SSH host key generated[/green]")
    
    await asyncssh.create_server(
        SSHServer,
        host,
        port,
        server_host_keys=[key_path],
        session_factory=session_factory,
        encoding='utf-8'
    )
    
    console.print(f"[green]✓ SSH server started on port {port}[/green]")
    console.print("[dim]Waiting for connections...[/dim]\n")

if __name__ == '__main__':
    try:
        loop = asyncio.get_event_loop()
        loop.run_until_complete(start_ssh_server())
        loop.run_forever()
    except KeyboardInterrupt:
        console.print("\n[yellow]Server stopped[/yellow]")
