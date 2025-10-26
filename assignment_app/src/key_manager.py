import os
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization

def generate_keys(private_key_file, public_key_file):
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )
    public_key = private_key.public_key()

    # Save the private key
    with open(private_key_file, 'wb') as private_key_file:
        private_key_file.write(
            private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            )
        )

    # Save the public key
    with open(public_key_file, 'wb') as public_key_file:
        public_key_file.write(
            public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
        )

def load_keys(private_key_file, public_key_file):
    with open(private_key_file, 'rb') as private_key_file:
        private_key = serialization.load_pem_private_key(private_key_file.read(), password=None)
    with open(public_key_file, 'rb') as public_key_file:
        public_key = serialization.load_pem_public_key(public_key_file.read())
    return private_key, public_key

# Paths to key files
private_key_path = 'private_member_key.pem'
public_key_path = 'public_member_key.pem'

# Generate keys if they don't exist
if not os.path.exists(private_key_path) or not os.path.exists(public_key_path):
    generate_keys(private_key_path, public_key_path)

# Load keys
private_key, public_key = load_keys(private_key_path, public_key_path)