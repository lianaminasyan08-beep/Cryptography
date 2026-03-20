# Selective Secret Chat System

A Python Flask-based chat application that implements a selective secret chat system using XOR-based encryption. This project demonstrates several key concepts in discrete mathematics within a real-world software context.

## Features
- **User Authentication**: Securely register and log in to your account.
- **XOR Encryption**: Each message is encrypted separately for each recipient using their unique secret key.
- **Selective Messaging**: Choose specific recipients for each message or send a "General" message to everyone.
- **Real-Time Updates**: The chat window automatically refreshes every 3 seconds to show new messages.
- **Discrete Math Integration**: A dedicated "How it Works" section explains the math behind the system.

## Discrete Mathematics Concepts Used

### 1. Sets for Recipients
- **Concept**: A message's "recipients" list is treated as a set of user IDs.
- **Application**: The application checks whether a user's ID is a member of the message's recipient set before allowing them to see or decrypt the content. This ensures only intended users can access the secret message.

### 2. Modular Arithmetic for Encryption
- **Concept**: XOR (Exclusive OR) is equivalent to addition modulo 2 on each bit.
- **Application**: We use modular arithmetic (index i modulo the length of the key) to handle messages longer than the user's secret key. This repeats the key for the entire length of the message.
- **Encryption Equation**: `Cipher[i] = Plaintext[i] XOR Key[i mod |Key|]`

### 3. Combinatorics for Key Space
- **Concept**: The size of the set of all possible keys (key space) is calculated using the Rule of Product.
- **Application**: Each user is assigned a random 16-character key from an alphabet of 62 possible characters (uppercase, lowercase, and digits). The total number of possible keys is **62^16** (approximately 47 septillion possibilities). This large key space makes the system resistant to guessing.

## Installation and Running

1. **Clone the repository** (if applicable) or copy the files to your machine.
2. **Install dependencies**:
   ```bash
   pip install Flask Flask-SQLAlchemy Flask-Login
   ```
3. **Run the application**:
   ```bash
   python app.py
   ```
4. **Access the app**: Open your web browser and go to `http://127.0.0.1:5000`.

## Project Structure
- `app.py`: Main Flask application with routing and authentication logic.
- `models.py`: SQLAlchemy database models for Users and Messages.
- `encryption.py`: Implementation of the XOR cipher for encryption and decryption.
- `templates/`: HTML templates for the chat interface and mathematical explanations.
- `static/`: (Optional) CSS and JavaScript files for enhanced UI/UX.

## How to Test
- Open `http://127.0.0.1:5000` in multiple browser tabs or different browsers.
- Register different users (e.g., Alice, Bob, Charlie).
- Log in and try sending messages to specific recipients to see how "excluded" users cannot see the messages at all.
