import os
import hashlib
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend

SALT_SIZE = 16
NONCE_SIZE = 12
KEY_SIZE = 32
ITERATIONS = 100000


class CryptoEngine:
    def __init__(self, master_password: str, salt: bytes = None):
        self.salt = salt if salt else os.urandom(SALT_SIZE)
        self.key = self._derive_key(master_password)
        self.aesgcm = AESGCM(self.key)

    def _derive_key(self, password: str) -> bytes:
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=KEY_SIZE,
            salt=self.salt,
            iterations=ITERATIONS,
            backend=default_backend()
        )
        return kdf.derive(password.encode())

    def encrypt(self, data: str) -> bytes:
        nonce = os.urandom(NONCE_SIZE)
        ciphertext = self.aesgcm.encrypt(nonce, data.encode(), None)
        return nonce + ciphertext

    def decrypt(self, encrypted_data: bytes) -> str:
        nonce = encrypted_data[:NONCE_SIZE]
        ciphertext = encrypted_data[NONCE_SIZE:]
        return self.aesgcm.decrypt(nonce, ciphertext, None).decode()

    @staticmethod
    def hash_password(password: str, salt: bytes) -> str:
        return hashlib.pbkdf2_hmac(
            'sha256',
            password.encode(),
            salt,
            ITERATIONS
        ).hex()

    @staticmethod
    def verify_password(password: str, salt: bytes, expected_hash: str) -> bool:
        actual_hash = CryptoEngine.hash_password(password, salt)
        return actual_hash == expected_hash