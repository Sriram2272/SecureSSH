# SecureSSH Demo - Quick Demo Guide

## 🚀 Quick Demo (5 Minutes)

This guide walks you through a complete demonstration of multi-factor SSH authentication.

### Step 1: System is Already Running ✅

The system is already running with:
- **Web UI**: http://localhost:5000 (visible in your Replit webview)
- **SSH Server**: Port 2222 (accepting connections)
- **Database**: Pre-initialized with demo users

### Step 2: Demo Users Available

Three demo users are already created:
1. **demo** - Uses TOTP (authenticator app)
   - Email: demo@example.com
   - TOTP Secret: See bootstrap output
   
2. **alice** - Uses Email OTP
   - Email: alice@example.com
   
3. **bob** - Uses SMS OTP
   - Email: bob@example.com

### Step 3: Quick Test with TOTP

#### A. View User Dashboard
1. Navigate to: `/dashboard/demo`
2. See user information and TOTP enrollment status

#### B. Upload SSH Public Key
A demo key is already generated: `demo_key` and `demo_key.pub`

```bash
# The key is already uploaded! To verify:
cat demo_key.pub
```

#### C. Connect via SSH
```bash
# In the Replit Shell:
ssh -p 2222 -i demo_key demo@localhost
```

When prompted, generate a TOTP code:
- Visit `/dashboard/demo` and click "Enroll TOTP"
- Scan QR with Google Authenticator or Authy
- Enter the 6-digit code when SSH prompts you

### Step 4: Try Different OTP Methods

#### Email OTP (User: alice)
```bash
# 1. Register a new user via web UI with email OTP
# 2. Upload SSH public key
# 3. Connect via SSH
ssh -p 2222 -i your_key alice@localhost
# 4. OTP will be "sent" via email (shown in console if SMTP not configured)
```

#### SMS OTP (User: bob)
```bash
# Similar to email, but OTP sent via SMS (Twilio)
# Requires TWILIO_* environment variables
```

### Step 5: View Audit Logs

Navigate to `/audit` to see:
- User registrations
- Public key uploads
- TOTP enrollments
- OTP verification attempts
- Login successes/failures

## 🎓 Viva Presentation Flow

### 1. Introduction (1 min)
> "I've built a secure SSH authentication system that demonstrates multi-factor authentication by combining public-key cryptography with one-time passwords."

### 2. Architecture Overview (2 min)
Show the system architecture:
- **Backend API** (Flask + SQLAlchemy)
- **OTP Services** (TOTP, Email, SMS)
- **SSH Server** (AsyncSSH)
- **Web Interface** (User management)

### 3. Live Demonstration (3 min)

**Show Web UI:**
- User registration with OTP method selection
- TOTP enrollment with QR code
- Public key upload interface
- Audit log viewer

**Show SSH Login:**
```bash
# Terminal demonstration
ssh -p 2222 -i demo_key demo@localhost
# [Enter OTP when prompted]
# [Show successful login]
```

**Show Audit Logs:**
- Navigate to audit page
- Show logged authentication attempts

### 4. Security Features (2 min)

Highlight:
- ✅ Password authentication disabled
- ✅ Mandatory OTP after public key verification
- ✅ Three OTP delivery methods
- ✅ Time-limited codes (5 minutes)
- ✅ Rate limiting (3 attempts)
- ✅ Comprehensive audit trail

### 5. Technical Discussion (2 min)

**Technology Choices:**
- Why AsyncSSH for demo vs. production OpenSSH
- pyotp for RFC 6238 compliance
- SQLite for simplicity, PostgreSQL for production

**Production Deployment:**
- OpenSSH integration via AuthorizedKeysCommand
- PAM modules for OTP enforcement
- TLS for API endpoints
- Production WSGI server

## 📊 API Endpoints (For Testing)

### User Management
```bash
# Create user
curl -X POST http://localhost:5000/api/users \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "email": "test@example.com", "otp_method": "totp"}'

# Get user info
curl http://localhost:5000/api/users/testuser
```

### Public Key Management
```bash
# Upload public key
curl -X POST http://localhost:5000/api/users/testuser/pubkeys \
  -H "Content-Type: application/json" \
  -d '{"key_data": "ssh-ed25519 AAAAC3... user@host"}'

# List keys
curl http://localhost:5000/api/users/testuser/pubkeys
```

### TOTP Enrollment
```bash
# Enroll TOTP (get QR code)
curl -X POST http://localhost:5000/api/users/testuser/enroll-totp
```

### OTP Operations
```bash
# Generate OTP (email/SMS)
curl -X POST http://localhost:5000/api/users/testuser/generate-otp \
  -H "Content-Type: application/json" \
  -d '{"method": "email"}'

# Verify OTP
curl -X POST http://localhost:5000/api/users/testuser/verify-otp \
  -H "Content-Type: application/json" \
  -d '{"code": "123456"}'
```

### Audit Logs
```bash
# Get all logs
curl http://localhost:5000/api/audit

# Filter by username
curl http://localhost:5000/api/audit?username=demo
```

## 🔧 Configuration

### Email OTP Setup
Create `.env` file:
```env
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

### SMS OTP Setup
Add to `.env`:
```env
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your-auth-token
TWILIO_PHONE_NUMBER=+1234567890
```

## 🎯 Key Talking Points

1. **Security Model**: "The threat model assumes attackers may obtain private keys. MFA ensures key possession alone is insufficient."

2. **OTP Methods**: "Three delivery methods provide flexibility - TOTP for high security, email for convenience, SMS for accessibility."

3. **Audit Trail**: "Every authentication attempt is logged with username, action, IP address, and success status for compliance."

4. **Production Path**: "This AsyncSSH demo would be replaced with OpenSSH + AuthorizedKeysCommand + PAM in production."

5. **Extensions**: "Future enhancements could include FIDO2 hardware keys, backup codes, and Fail2Ban integration."

## 📝 Common Questions & Answers

**Q: Why not just use passwords?**
A: Passwords are vulnerable to brute force, phishing, and reuse. Public keys + OTP provide cryptographic security plus time-based verification.

**Q: What if I lose my OTP device?**
A: Production systems would include backup codes or account recovery flows. This demo focuses on the core MFA mechanism.

**Q: How does this compare to commercial solutions?**
A: Systems like Duo, Okta, and AWS MFA use similar principles. This demonstrates the underlying authentication flow.

**Q: Can this work with existing SSH servers?**
A: Yes! Production deployment integrates with OpenSSH via AuthorizedKeysCommand (for keys) and PAM modules (for OTP).

## 🚦 Troubleshooting

**SSH Connection Refused:**
- Check if SSH server is running (should show in workflow logs)
- Verify port 2222 is correct

**Invalid Public Key:**
- Ensure key is uploaded via web UI or API
- Check key format (must be valid SSH public key)

**OTP Verification Failed:**
- TOTP: Check time sync on your device
- Email/SMS: Check console logs for generated code if credentials not configured

**Database Errors:**
- Run `bash scripts/bootstrap.sh` to reinitialize

## ✨ Success Criteria

Your demo is successful when you can:
- ✅ Register a new user via web UI
- ✅ Upload SSH public key
- ✅ Enroll TOTP and scan QR code
- ✅ Connect via SSH on port 2222
- ✅ Enter OTP and gain shell access
- ✅ View authentication events in audit logs

---

**Good luck with your viva! 🎓**
