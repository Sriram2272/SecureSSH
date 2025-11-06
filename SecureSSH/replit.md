# SecureSSH Demo Project

## Overview
A Python-based secure SSH server demonstration implementing multi-factor authentication with public-key + OTP (TOTP/Email/SMS). Built for academic viva presentation.

## Purpose
Demonstrate enterprise-grade SSH security by requiring both:
1. Public key cryptographic authentication
2. One-time password verification (TOTP, Email OTP, or SMS OTP)

## Current State
Fully functional multi-factor SSH authentication system with:
- Flask backend API (port 5000)
- AsyncSSH demo server (port 2222)
- Web UI for user management and key enrollment
- Three OTP delivery methods: TOTP, Email, SMS
- Comprehensive audit logging
- Bootstrap scripts for quick demo setup

## Recent Changes
- Initial project creation (2024)
- Implemented complete backend with SQLAlchemy models
- Created REST API for user/key/OTP management
- Built AsyncSSH server with MFA integration
- Developed web UI with Tailwind CSS
- Added bootstrap and run scripts
- Created comprehensive documentation

## Project Architecture

### Backend (`backend/`)
- `models.py` - SQLAlchemy models: User, PublicKey, OTPCode, AuditLog
- `api.py` - Flask REST API endpoints
- `otp_service.py` - TOTP, Email, and SMS OTP delivery services

### SSH Demo Server (`sshd_demo/`)
- `server.py` - AsyncSSH server with public key + OTP verification

### Web UI (`webui/`)
- `app.py` - Flask application
- `templates/` - HTML templates with Tailwind CSS
- User registration, dashboard, key upload, audit logs

### Scripts (`scripts/`)
- `bootstrap.sh` - Initialize database and create demo users
- `run.sh` - Start Flask backend and SSH server

### Database
- SQLite database in `data/securessh.db`
- Tables: users, public_keys, otp_codes, audit_logs

## Dependencies
- Python 3.11
- Flask, SQLAlchemy
- pyotp (TOTP generation)
- asyncssh (SSH server)
- qrcode, Pillow (QR code generation)
- twilio (SMS delivery)
- rich (terminal formatting)

## Usage

### Quick Start
```bash
# Initialize database and create demo users
bash scripts/bootstrap.sh

# Start services
python main.py
```

### Access Points
- Web UI: http://localhost:5000
- SSH Server: port 2222

### Demo Flow
1. Register user or use demo user
2. Enroll TOTP (scan QR) or configure email/SMS
3. Upload SSH public key
4. Connect: `ssh -p 2222 -i demo_key demo@localhost`
5. Enter OTP code when prompted

## User Preferences
- Target audience: Academic viva presentation
- Focus on security demonstration and educational value
- Clean, professional UI with clear explanations
- Comprehensive documentation for viva talking points

## Viva Talking Points
- Multi-factor SSH authentication combining public keys and OTP
- Protection against stolen private key attacks
- Three OTP delivery methods for flexibility
- AsyncSSH for portable demo, production uses OpenSSH integration
- Comprehensive audit logging for security compliance
- Time-based OTP with 5-minute expiration for email/SMS

## Environment Variables
Optional configuration in `.env`:
- SMTP credentials for email OTP
- Twilio credentials for SMS OTP
- SESSION_SECRET for Flask sessions

## Security Features
- Password authentication disabled
- Mandatory OTP after public key verification
- Rate limiting (3 attempts per session)
- Time-limited OTP codes
- Comprehensive audit trail
- Public key fingerprint verification
