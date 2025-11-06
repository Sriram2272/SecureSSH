from flask import Blueprint, request, jsonify
from backend.models import User, PublicKey, OTPCode, AuditLog, get_session
from backend.otp_service import otp_service
from datetime import datetime
import hashlib
import re

api = Blueprint('api', __name__)

def log_audit(session, username, action, details, success=True, ip_address=None):
    user = session.query(User).filter_by(username=username).first()
    log = AuditLog(
        user_id=user.id if user else None,
        username=username,
        action=action,
        details=details,
        success=success,
        ip_address=ip_address or request.remote_addr
    )
    session.add(log)
    session.commit()

@api.route('/users', methods=['POST'])
def create_user():
    session = get_session()
    try:
        data = request.get_json()
        username = data.get('username')
        email = data.get('email')
        phone_number = data.get('phone_number', '')
        otp_method = data.get('otp_method', 'totp')
        
        if not username or not email:
            return jsonify({'error': 'Username and email are required'}), 400
        
        if session.query(User).filter_by(username=username).first():
            return jsonify({'error': 'Username already exists'}), 400
        
        if not re.match(r'^[a-zA-Z0-9_-]+$', username):
            return jsonify({'error': 'Invalid username format'}), 400
        
        if not re.match(r'^[^@]+@[^@]+\.[^@]+$', email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        user = User(
            username=username,
            email=email,
            phone_number=phone_number,
            otp_method=otp_method
        )
        
        session.add(user)
        session.commit()
        
        log_audit(session, username, 'USER_CREATED', f'User {username} created with OTP method: {otp_method}')
        
        return jsonify({
            'message': 'User created successfully',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'otp_method': user.otp_method
            }
        }), 201
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@api.route('/users/<username>', methods=['GET'])
def get_user(username):
    session = get_session()
    try:
        user = session.query(User).filter_by(username=username).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'phone_number': user.phone_number,
            'otp_method': user.otp_method,
            'has_totp': user.totp_secret is not None,
            'created_at': user.created_at.isoformat()
        })
    finally:
        session.close()

@api.route('/users/<username>/pubkeys', methods=['POST'])
def upload_pubkey(username):
    session = get_session()
    try:
        user = session.query(User).filter_by(username=username).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        key_data = data.get('key_data', '').strip()
        
        if not key_data:
            return jsonify({'error': 'Public key data is required'}), 400
        
        parts = key_data.split()
        if len(parts) < 2:
            return jsonify({'error': 'Invalid public key format'}), 400
        
        key_type = parts[0]
        fingerprint = hashlib.md5(key_data.encode()).hexdigest()
        
        existing = session.query(PublicKey).filter_by(fingerprint=fingerprint).first()
        if existing:
            return jsonify({'error': 'This public key is already registered'}), 400
        
        pubkey = PublicKey(
            user_id=user.id,
            key_data=key_data,
            key_type=key_type,
            fingerprint=fingerprint
        )
        session.add(pubkey)
        session.commit()
        
        log_audit(session, username, 'PUBKEY_UPLOADED', f'Public key uploaded: {fingerprint}')
        
        return jsonify({
            'message': 'Public key uploaded successfully',
            'fingerprint': fingerprint
        }), 201
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@api.route('/users/<username>/pubkeys', methods=['GET'])
def get_pubkeys(username):
    session = get_session()
    try:
        user = session.query(User).filter_by(username=username).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        keys = session.query(PublicKey).filter_by(user_id=user.id).all()
        return jsonify({
            'keys': [{'key_data': k.key_data, 'fingerprint': k.fingerprint, 'created_at': k.created_at.isoformat()} for k in keys]
        })
    finally:
        session.close()

@api.route('/users/<username>/enroll-totp', methods=['POST'])
def enroll_totp(username):
    session = get_session()
    try:
        user = session.query(User).filter_by(username=username).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        secret = otp_service.generate_totp_secret()
        uri = otp_service.get_totp_uri(username, secret)
        qr_code = otp_service.generate_qr_code(uri)
        
        user.totp_secret = secret
        user.otp_method = 'totp'
        session.commit()
        
        log_audit(session, username, 'TOTP_ENROLLED', 'TOTP enrollment initiated')
        
        return jsonify({
            'secret': secret,
            'qr_code': qr_code,
            'uri': uri
        })
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@api.route('/users/<username>/generate-otp', methods=['POST'])
def generate_otp(username):
    session = get_session()
    try:
        user = session.query(User).filter_by(username=username).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json() or {}
        method = data.get('method', user.otp_method)
        
        if method == 'totp':
            if not user.totp_secret:
                return jsonify({'error': 'TOTP not enrolled'}), 400
            return jsonify({'message': 'Use your authenticator app for TOTP code'})
        
        code = otp_service.generate_numeric_otp()
        otp = OTPCode(
            user_id=user.id,
            code=code,
            delivery_method=method,
            expires_at=otp_service.get_otp_expiry()
        )
        session.add(otp)
        session.commit()
        
        if method == 'email':
            otp_service.send_email_otp(user.email, code, username)
            log_audit(session, username, 'EMAIL_OTP_SENT', f'OTP sent to {user.email}')
            return jsonify({'message': f'OTP sent to {user.email}'})
        elif method == 'sms':
            if not user.phone_number:
                return jsonify({'error': 'Phone number not configured'}), 400
            otp_service.send_sms_otp(user.phone_number, code, username)
            log_audit(session, username, 'SMS_OTP_SENT', f'OTP sent to {user.phone_number}')
            return jsonify({'message': f'OTP sent to {user.phone_number}'})
        else:
            return jsonify({'error': 'Invalid OTP method'}), 400
            
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@api.route('/users/<username>/verify-otp', methods=['POST'])
def verify_otp(username):
    session = get_session()
    try:
        user = session.query(User).filter_by(username=username).first()
        if not user:
            log_audit(session, username, 'OTP_VERIFY_FAILED', 'User not found', success=False)
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        code = data.get('code', '').strip()
        
        if not code:
            return jsonify({'error': 'OTP code is required'}), 400
        
        if user.otp_method == 'totp':
            if not user.totp_secret:
                log_audit(session, username, 'OTP_VERIFY_FAILED', 'TOTP not enrolled', success=False)
                return jsonify({'error': 'TOTP not enrolled'}), 400
            
            if otp_service.verify_totp(user.totp_secret, code):
                log_audit(session, username, 'OTP_VERIFIED', 'TOTP verification successful')
                return jsonify({'verified': True, 'message': 'OTP verified successfully'})
            else:
                log_audit(session, username, 'OTP_VERIFY_FAILED', 'Invalid TOTP code', success=False)
                return jsonify({'verified': False, 'error': 'Invalid OTP code'}), 401
        
        otp = session.query(OTPCode).filter_by(
            user_id=user.id,
            code=code,
            used=False
        ).filter(OTPCode.expires_at > datetime.utcnow()).first()
        
        if otp:
            otp.used = True
            session.commit()
            log_audit(session, username, 'OTP_VERIFIED', f'{otp.delivery_method.upper()} OTP verification successful')
            return jsonify({'verified': True, 'message': 'OTP verified successfully'})
        else:
            log_audit(session, username, 'OTP_VERIFY_FAILED', 'Invalid or expired OTP code', success=False)
            return jsonify({'verified': False, 'error': 'Invalid or expired OTP code'}), 401
            
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@api.route('/audit', methods=['GET'])
def get_audit_logs():
    session = get_session()
    try:
        limit = request.args.get('limit', 100, type=int)
        username = request.args.get('username')
        
        query = session.query(AuditLog)
        if username:
            query = query.filter_by(username=username)
        
        logs = query.order_by(AuditLog.created_at.desc()).limit(limit).all()
        
        return jsonify({
            'logs': [{
                'id': log.id,
                'username': log.username,
                'action': log.action,
                'details': log.details,
                'success': log.success,
                'ip_address': log.ip_address,
                'created_at': log.created_at.isoformat()
            } for log in logs]
        })
    finally:
        session.close()

@api.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'timestamp': datetime.utcnow().isoformat()})
