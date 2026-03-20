from flask import Flask, render_template, redirect, url_for, request, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import json
import secrets
import string
from datetime import datetime
import os

from models import db, User, Message
from encryption import encrypt, decrypt

app = Flask(__name__)
# In a real app, the secret key should be stored in an environment variable.
# Generating a random one on startup for security.
app.config['SECRET_KEY'] = secrets.token_hex(16)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///chat.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('chat'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user_exists = User.query.filter_by(username=username).first()
        if user_exists:
            flash('Username already exists. Please choose another or login.')
            return redirect(url_for('register'))

        # Combinatorics Concept: Generating a random key for the key space
        alphabet = string.ascii_letters + string.digits
        random_key = ''.join(secrets.choice(alphabet) for i in range(16))

        new_user = User(
            username=username,
            password_hash=generate_password_hash(password, method='scrypt'),
            encryption_key=random_key
        )
        db.session.add(new_user)
        db.session.commit()

        login_user(new_user)
        return redirect(url_for('chat'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for('chat'))
        else:
            flash('Invalid username or password.')

    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/chat')
@login_required
def chat():
    # Fetch all users for recipient selection
    all_users = User.query.filter(User.id != current_user.id).all()
    return render_template('chat.html', all_users=all_users)

@app.route('/send_message', methods=['POST'])
@login_required
def send_message():
    content = request.form.get('content')
    recipient_ids = request.form.getlist('recipients[]')
    if not recipient_ids:
         recipient_ids = request.form.getlist('recipients')
    send_type = request.form.get('send_type') # 'general' or 'selected'

    if not content:
        return jsonify({'status': 'error', 'message': 'Message cannot be empty'}), 400

    # Recipient Set Logic
    target_recipients = []
    if send_type == 'general':
        # Send to ALL users, including self
        target_recipients = User.query.all()
    else:
        # Send only to selected IDs + the sender
        selected_ids = [int(rid) for rid in recipient_ids]
        if current_user.id not in selected_ids:
            selected_ids.append(current_user.id)
        target_recipients = User.query.filter(User.id.in_(selected_ids)).all()

    # Encryption Logic
    # We encrypt separately for each recipient's unique key
    encrypted_map = {}
    recipient_list = []
    for r in target_recipients:
        # Perform XOR encryption with each recipient's unique key
        cipher_text = encrypt(content, r.encryption_key)
        encrypted_map[str(r.id)] = cipher_text
        recipient_list.append(r.id)

    new_msg = Message(
        sender_id=current_user.id,
        encrypted_content=json.dumps(encrypted_map),
        recipients=json.dumps(recipient_list)
    )
    db.session.add(new_msg)
    db.session.commit()

    return jsonify({'status': 'success'})

@app.route('/get_messages')
@login_required
def get_messages():
    # Fetch messages where the current user is a recipient
    all_msgs = Message.query.order_by(Message.timestamp.asc()).all()

    visible_msgs = []
    for msg in all_msgs:
        recipients = msg.get_recipients()
        if current_user.id in recipients:
            encrypted_map = msg.get_encrypted_content()
            my_ciphertext = encrypted_map.get(str(current_user.id))

            decrypted_text = decrypt(my_ciphertext, current_user.encryption_key)

            visible_msgs.append({
                'sender': msg.sender.username,
                'content': decrypted_text,
                'timestamp': msg.timestamp.strftime('%H:%M:%S'),
                'is_sender': msg.sender_id == current_user.id
            })

    return jsonify(visible_msgs)

@app.route('/how-it-works')
def how_it_works():
    return render_template('how_it_works.html')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)
