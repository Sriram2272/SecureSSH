#!/bin/bash

set -e

echo "========================================"
echo "SecureSSH Demo - Bootstrap Script"
echo "========================================"
echo ""

cd "$(dirname "$0")/.."

echo "Initializing database..."
python3 -c "from backend.models import init_db; init_db(); print('✓ Database initialized')"

echo ""
echo "Creating demo users..."

python3 << 'PYTHON_SCRIPT'
from backend.models import get_session, User
from backend.otp_service import otp_service
import os

session = get_session()

demo_users = [
    {
        'username': 'demo',
        'email': 'demo@example.com',
        'phone_number': '+1234567890',
        'otp_method': 'totp'
    },
    {
        'username': 'alice',
        'email': 'alice@example.com',
        'phone_number': '+1987654321',
        'otp_method': 'email'
    },
    {
        'username': 'bob',
        'email': 'bob@example.com',
        'phone_number': '+1122334455',
        'otp_method': 'sms'
    }
]

for user_data in demo_users:
    existing = session.query(User).filter_by(username=user_data['username']).first()
    if existing:
        print(f"⚠ User {user_data['username']} already exists, skipping...")
        continue
    
    user = User(**user_data)
    
    if user_data['otp_method'] == 'totp':
        user.totp_secret = otp_service.generate_totp_secret()
    
    session.add(user)
    session.commit()
    
    print(f"✓ Created user: {user_data['username']} (OTP method: {user_data['otp_method']})")
    
    if user_data['otp_method'] == 'totp':
        uri = otp_service.get_totp_uri(user.username, user.totp_secret)
        print(f"  TOTP Secret: {user.totp_secret}")
        print(f"  TOTP URI: {uri}")

session.close()
print("\n✓ Demo users created successfully")
PYTHON_SCRIPT

echo ""
echo "Generating demo SSH keys..."
if [ ! -f "demo_key" ]; then
    ssh-keygen -t ed25519 -f demo_key -N "" -C "demo@securessh"
    echo "✓ SSH key pair generated: demo_key and demo_key.pub"
else
    echo "⚠ demo_key already exists, skipping..."
fi

echo ""
echo "========================================"
echo "Bootstrap Complete!"
echo "========================================"
echo ""
echo "Next steps:"
echo "1. Run: bash scripts/run.sh"
echo "2. Open web UI at http://localhost:5000"
echo "3. Upload demo_key.pub for user 'demo'"
echo "4. Connect: ssh -p 2222 -i demo_key demo@localhost"
echo ""
