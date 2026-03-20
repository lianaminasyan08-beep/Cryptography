import base64

def xor_cipher(data, key):
    """
    Applies XOR cipher to bytes using the key (repeating the key as needed).
    """
    # Key must be bytes
    if isinstance(key, str):
        key = key.encode('utf-8')

    result = bytearray()
    for i in range(len(data)):
        # Modular arithmetic: Repeat key for any length of data
        result.append(data[i] ^ key[i % len(key)])
    return bytes(result)

def encrypt(text, key):
    """
    Encrypts text using XOR cipher and returns a base64 encoded string.
    """
    data = text.encode('utf-8')
    cipher_bytes = xor_cipher(data, key)
    return base64.b64encode(cipher_bytes).decode('utf-8')

def decrypt(cipher_text_b64, key):
    """
    Decrypts a base64 encoded XOR-ciphered string using the key.
    """
    try:
        cipher_bytes = base64.b64decode(cipher_text_b64)
        plain_bytes = xor_cipher(cipher_bytes, key)
        return plain_bytes.decode('utf-8')
    except Exception:
        return "[Decryption Error]"
