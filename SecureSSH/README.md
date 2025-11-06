# SecureSSH Demo - Multi-Factor SSH Authentication

A comprehensive demonstration of secure SSH server implementation with multi-factor authentication combining **public key authentication** and **one-time passwords** (TOTP, Email, SMS).

## 🎯 Project Overview

This project demonstrates enterprise-grade security for SSH authentication by requiring both:
1. **Public Key Authentication** - Cryptographic key pair verification
2. **One-Time Password (OTP)** - Time-based or delivery-based second factor

### Why Multi-Factor Authentication?

Traditional SSH with public keys is secure, but if a private key is stolen or compromised, an attacker gains full access. By adding OTP verification, even a stolen private key cannot be used alone to gain access - the attacker would also need the user's OTP device or access to their email/phone.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     SecureSSH Demo System                    │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────┐      ┌──────────────┐      ┌──────────┐  │
│  │   Web UI     │◄────►│  Flask API   │◄────►│ SQLite   │  │
│  │  (Port 5000) │      │   Backend    │      │ Database │  │
│  └──────────────┘      └──────────────┘      └──────────┘  │
│                               ▲                              │
│                               │                              │
│                        ┌──────┴──────┐                       │
│                        │             │                       │
│                   ┌────▼─────┐  ┌───▼────┐                  │
│                   │   TOTP   │  │  OTP   │                  │
│                   │ Service  │  │Delivery│                  │
│                   │ (pyotp)  │  │Service │                  │
│                   └──────────┘  └────┬───┘                  │
│                                      │                       │
│                              ┌───────┴────────┐              │
│                              │                │              │
│                         ┌────▼─────┐    ┌────▼─────┐        │
│                         │  Email   │    │   SMS    │        │
│                         │  (SMTP)  │    │ (Twilio) │        │
│                         └──────────┘    └──────────┘        │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │         SSH Demo Server (AsyncSSH - Port 2222)       │   │
│  │  1. Verify Public Key                                │   │
│  │  2. Prompt for OTP                                   │   │
│  │  3. Verify OTP via API                               │   │
│  │  4. Grant or Deny Access                             │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

## 📦 Features

### Security Features
- ✅ **Public-key-only SSH** - Password authentication completely disabled
- ✅ **Multi-factor authentication** - OTP required after successful key verification
- ✅ **Three OTP delivery methods**:
  - **TOTP** - Time-based OTP via authenticator apps (Google Authenticator, Authy)
  - **Email** - OTP codes sent via SMTP
  - **SMS** - OTP codes sent via Twilio
- ✅ **Time-limited OTP codes** - 5-minute expiration for email/SMS codes
- ✅ **Comprehensive audit logging** - All authentication attempts tracked
- ✅ **Rate limiting** - Maximum 3 OTP attempts per login session

### Application Features
- ✅ **RESTful API** - Complete API for user and key management
- ✅ **Web UI** - User registration, key upload, QR code enrollment, audit logs
- ✅ **AsyncSSH demo server** - Fully functional SSH server with MFA
- ✅ **QR code generation** - Easy TOTP enrollment with authenticator apps
- ✅ **Bootstrap scripts** - Automated setup and demo data creation

## 🚀 Quick Start

### Prerequisites
- Python 3.11
- SSH client
- (Optional) Google Authenticator or Authy for TOTP
- (Optional) SMTP credentials for email OTP
- (Optional) Twilio account for SMS OTP

### Installation

1. **Clone and setup**:
```bash
# Install dependencies (already done in Replit)
# Dependencies: Flask, SQLAlchemy, pyotp, asyncssh, qrcode, twilio, etc.
```

2. **Configure environment variables** (optional for email/SMS):
```bash
cp .env.example .env
# Edit .env with your SMTP and Twilio credentials
```

3. **Initialize database and create demo users**:
```bash
bash scripts/bootstrap.sh
```

This creates three demo users:
- `demo` - TOTP method (authenticator app)
- `alice` - Email OTP method
- `bob` - SMS OTP method

4. **Start services**:
```bash
bash scripts/run.sh
```

This starts:
- Flask backend on port 5000
- SSH demo server on port 2222

### Demo Workflow

#### Method 1: Using TOTP (Authenticator App)

1. **Access web UI**: Open http://localhost:5000

2. **Register or use demo user**: Navigate to demo user dashboard at http://localhost:5000/dashboard/demo

3. **Enroll TOTP**: Click "Enroll TOTP" and scan the QR code with Google Authenticator or Authy

4. **Generate SSH key**:
```bash
ssh-keygen -t ed25519 -f demo_key -N ""
```

5. **Upload public key**: Copy contents of `demo_key.pub` and upload via web UI

6. **Connect via SSH**:
```bash
ssh -p 2222 -i demo_key demo@localhost
```

7. **Enter OTP**: When prompted, enter the 6-digit code from your authenticator app

8. **Success!** You're now logged in with multi-factor authentication

#### Method 2: Using Email OTP

1. **Register new user** with email OTP method at http://localhost:5000/register
2. **Upload SSH public key** via dashboard
3. **Connect via SSH** - OTP will be automatically sent to your email
4. **Check email** for 6-digit code
5. **Enter code** when prompted in SSH session

#### Method 3: Using SMS OTP

1. **Register new user** with SMS OTP method and valid phone number
2. **Configure Twilio credentials** in `.env` file
3. **Upload SSH public key** via dashboard
4. **Connect via SSH** - OTP will be sent via SMS
5. **Enter code** from SMS when prompted

## 📁 Project Structure

```
securessh-demo/
├── backend/
│   ├── __init__.py
│   ├── models.py          # SQLAlchemy database models
│   ├── api.py             # Flask REST API endpoints
│   └── otp_service.py     # TOTP, email, and SMS OTP services
├── sshd_demo/
│   └── server.py          # AsyncSSH demo server
├── webui/
│   ├── app.py             # Flask application
│   ├── templates/         # HTML templates
│   │   ├── base.html
│   │   ├── index.html
│   │   ├── register.html
│   │   ├── dashboard.html
│   │   ├── audit.html
│   │   └── 404.html
│   └── static/            # Static assets
├── scripts/
│   ├── bootstrap.sh       # Database initialization
│   └── run.sh             # Start all services
├── data/
│   └── securessh.db       # SQLite database (auto-created)
├── .env.example           # Environment variables template
├── .gitignore
└── README.md
```

## 🔌 API Endpoints

### User Management
- `POST /api/users` - Create new user
- `GET /api/users/<username>` - Get user information

### Public Key Management
- `POST /api/users/<username>/pubkeys` - Upload SSH public key
- `GET /api/users/<username>/pubkeys` - List user's public keys

### OTP Management
- `POST /api/users/<username>/enroll-totp` - Generate TOTP secret and QR code
- `POST /api/users/<username>/generate-otp` - Generate and send email/SMS OTP
- `POST /api/users/<username>/verify-otp` - Verify OTP code

### Audit & Health
- `GET /api/audit` - Get audit logs (optional `?username=` filter)
- `GET /api/health` - Health check endpoint

## 🗄️ Database Schema

### Users Table
- `id` - Primary key
- `username` - Unique username
- `email` - Email address
- `phone_number` - Phone number (optional)
- `otp_method` - Preferred OTP method (totp/email/sms)
- `totp_secret` - TOTP secret key
- `created_at` - Timestamp

### Public Keys Table
- `id` - Primary key
- `user_id` - Foreign key to users
- `key_data` - SSH public key data
- `key_type` - Key type (ssh-rsa, ssh-ed25519, etc.)
- `fingerprint` - MD5 fingerprint
- `created_at` - Timestamp

### OTP Codes Table
- `id` - Primary key
- `user_id` - Foreign key to users
- `code` - 6-digit OTP code
- `delivery_method` - email or sms
- `used` - Boolean flag
- `created_at` - Timestamp
- `expires_at` - Expiration timestamp

### Audit Logs Table
- `id` - Primary key
- `user_id` - Foreign key to users (nullable)
- `username` - Username
- `action` - Action type
- `details` - Action details
- `ip_address` - Client IP
- `success` - Boolean flag
- `created_at` - Timestamp

## 🎓 Viva Talking Points

### Project Overview
> "This project demonstrates multi-factor SSH authentication using public keys combined with one-time passwords. It addresses the security gap where stolen private keys can compromise systems."

### Technology Choices
> "I used AsyncSSH for the demo SSH server because it's pure Python and portable, making it perfect for demonstration. In production, this would integrate with OpenSSH via AuthorizedKeysCommand and PAM modules."

> "pyotp provides RFC 6238 compliant TOTP generation, compatible with standard authenticator apps. Email and SMS delivery use SMTP and Twilio respectively for maximum flexibility."

### Security Model
> "The threat model assumes attackers may obtain private keys through various means - malware, social engineering, or compromised developer machines. MFA ensures that key possession alone is insufficient for access."

### Implementation Details
> "The SSH server validates public keys against the database, then prompts for OTP. The OTP is verified server-side via the Flask API. All authentication attempts are logged for audit purposes."

### Production Deployment
> "For production, you'd replace the AsyncSSH demo with OpenSSH configuration using AuthorizedKeysCommand to fetch keys from the API and PAM modules to enforce OTP verification. The Flask backend would run behind nginx with proper TLS."

### Extensions & Improvements
> "Potential enhancements include: FIDO2/WebAuthn hardware key support, rate limiting with Fail2Ban integration, backup codes for account recovery, and centralized logging to SIEM systems."

## 🔧 Configuration

### Email OTP (SMTP)
Edit `.env`:
```env
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

**Gmail users**: Use App Passwords (not your regular password)

### SMS OTP (Twilio)
1. Sign up at https://www.twilio.com
2. Get your Account SID, Auth Token, and phone number
3. Edit `.env`:
```env
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your-auth-token
TWILIO_PHONE_NUMBER=+1234567890
```

## 🧪 Testing

### Test User Registration
```bash
curl -X POST http://localhost:5000/api/users \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "phone_number": "+1234567890",
    "otp_method": "totp"
  }'
```

### Test Public Key Upload
```bash
curl -X POST http://localhost:5000/api/users/testuser/pubkeys \
  -H "Content-Type: application/json" \
  -d '{
    "key_data": "ssh-ed25519 AAAAC3... user@host"
  }'
```

### Test TOTP Enrollment
```bash
curl -X POST http://localhost:5000/api/users/testuser/enroll-totp
```

## 📊 Audit Logging

All authentication events are logged:
- User creation
- Public key uploads
- TOTP enrollment
- OTP generation and delivery
- OTP verification attempts
- SSH login successes and failures

View logs via:
- Web UI: http://localhost:5000/audit
- API: `GET /api/audit?username=demo`

## 🛡️ Security Considerations

### What This Protects Against
✅ Stolen private keys - OTP still required
✅ Phishing attacks - Key + OTP both needed
✅ Brute force attacks - Rate limited OTP attempts
✅ Unauthorized key usage - Comprehensive audit trail

### What This Doesn't Protect Against
❌ Compromised user devices with both key and OTP
❌ Man-in-the-middle attacks without proper SSH host key verification
❌ Social engineering targeting OTP codes
❌ Insider threats with legitimate access

### Best Practices
- Regularly rotate SSH keys
- Use hardware security keys when possible
- Monitor audit logs for suspicious activity
- Implement session timeout and idle disconnection
- Use strong TOTP secrets (default 160 bits)
- Enable TLS for the Flask API in production

## 📝 License

This is a demonstration project for educational purposes.

## 🤝 Contributing

This project is designed for academic demonstration. Feel free to fork and extend for your own learning.

## 📧 Contact

For questions or viva presentation inquiries, contact the project maintainer.

---

**Remember**: This is a demonstration system. For production use, integrate with OpenSSH, implement proper TLS, use production-grade databases, and conduct thorough security audits.
