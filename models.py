from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
import json

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    encryption_key = db.Column(db.String(100), nullable=False)

    def __repr__(self):
        return f'<User {self.username}>'

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    # encrypted_content will store a JSON string: {"recipient_id": "ciphertext", ...}
    encrypted_content = db.Column(db.Text, nullable=False)
    # recipients will store a JSON list of recipient IDs: [1, 2, 3]
    recipients = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    sender = db.relationship('User', backref=db.backref('sent_messages', lazy=True))

    def get_recipients(self):
        return json.loads(self.recipients)

    def get_encrypted_content(self):
        return json.loads(self.encrypted_content)
