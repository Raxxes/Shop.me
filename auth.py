from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User
import random
from email_otp import send_otp_email

auth_bp = Blueprint('auth', __name__)

# Dummy storage for OTPs in-memory
otp_store = {}

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        identifier = request.form.get('identifier') # email or phone
        password = request.form.get('password')
        
        user = User.query.filter((User.email == identifier) | (User.phone == identifier)).first()
        if user and check_password_hash(user.password_hash, password):
            session['user_id'] = user.id
            session['user_role'] = user.role
            
            if user.role == 'admin':
                return redirect(url_for('admin.dashboard'))
            return redirect(url_for('index'))
        else:
            return render_template('login.html', error="Invalid Email/Phone or Password")
            
    return render_template('login.html')

@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email')
        user = User.query.filter_by(email=email).first()
        
        if user:
            otp = str(random.randint(100000, 999999))
            otp_store[user.id] = otp
            
            # Send real email
            send_otp_email(email, otp)
            
            session['reset_user_id'] = user.id
            session['reset_email'] = email
            return redirect(url_for('auth.verify_forgot_otp'))
            
        return render_template('forgot_password.html', error="No account found with that email")
        
    return render_template('forgot_password.html')

@auth_bp.route('/verify-forgot-otp', methods=['GET', 'POST'])
def verify_forgot_otp():
    if 'reset_user_id' not in session:
        return redirect(url_for('auth.forgot_password'))
        
    if request.method == 'POST':
        user_id = session['reset_user_id']
        submitted_otp = request.form.get('otp')
        
        if otp_store.get(user_id) == submitted_otp:
            # OTP verified, proceed to reset password
            otp_store.pop(user_id, None)
            session['otp_verified'] = True
            return redirect(url_for('auth.reset_password'))
        else:
            return render_template('verify_forgot_otp.html', error="Invalid OTP", email=session.get('reset_email'))
            
    return render_template('verify_forgot_otp.html', email=session.get('reset_email'))

@auth_bp.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    if 'reset_user_id' not in session or not session.get('otp_verified'):
        return redirect(url_for('auth.forgot_password'))
        
    if request.method == 'POST':
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if password != confirm_password:
            return render_template('reset_password.html', error="Passwords do not match")
            
        user_id = session['reset_user_id']
        user = User.query.get(user_id)
        
        user.password_hash = generate_password_hash(password)
        db.session.commit()
        
        # Cleanup session
        session.pop('reset_user_id', None)
        session.pop('reset_email', None)
        session.pop('otp_verified', None)
        
        return redirect(url_for('auth.login'))
        
    return render_template('reset_password.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        password = request.form.get('password')
        
        # Basic validation
        if User.query.filter_by(email=email).first() or User.query.filter_by(phone=phone).first():
            return render_template('register.html', error="Email or Phone already exists")
            
        hashed_pw = generate_password_hash(password)
        new_user = User(name=name, email=email, phone=phone, password_hash=hashed_pw)
        db.session.add(new_user)
        db.session.commit()
        
        return redirect(url_for('auth.login'))
        
    return render_template('register.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))
