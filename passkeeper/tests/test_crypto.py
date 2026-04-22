import pytest
import os
from passkeeper.crypto import CryptoEngine


class TestCryptoEngine:
    def test_encrypt_decrypt(self):
        password = "test_password_123"
        salt = os.urandom(16)
        engine = CryptoEngine(password, salt)

        original_data = "MySecretPassword123"
        encrypted = engine.encrypt(original_data)
        decrypted = engine.decrypt(encrypted)

        assert decrypted == original_data
        assert encrypted != original_data.encode()

    def test_different_nonces(self):
        password = "test_password_123"
        salt = os.urandom(16)
        engine = CryptoEngine(password, salt)

        data = "TestData"
        encrypted1 = engine.encrypt(data)
        encrypted2 = engine.encrypt(data)

        assert encrypted1 != encrypted2
        assert engine.decrypt(encrypted1) == engine.decrypt(encrypted2) == data

    def test_wrong_password(self):
        password = "correct_password"
        wrong_password = "wrong_password"
        salt = os.urandom(16)

        engine = CryptoEngine(password, salt)
        encrypted = engine.encrypt("secret")

        engine_wrong = CryptoEngine(wrong_password, salt)
        with pytest.raises(Exception):
            engine_wrong.decrypt(encrypted)

    def test_hash_password(self):
        password = "test_password"
        salt = os.urandom(16)

        hash1 = CryptoEngine.hash_password(password, salt)
        hash2 = CryptoEngine.hash_password(password, salt)

        assert hash1 == hash2
        assert len(hash1) == 64

    def test_verify_password(self):
        password = "test_password"
        salt = os.urandom(16)
        password_hash = CryptoEngine.hash_password(password, salt)

        assert CryptoEngine.verify_password(password, salt, password_hash)
        assert not CryptoEngine.verify_password("wrong", salt, password_hash)

    def test_serialization(self):
        password = "test_password"
        salt = os.urandom(16)
        engine = CryptoEngine(password, salt)

        data = "Test data"
        encrypted = engine.encrypt(data)

        new_engine = CryptoEngine(password, salt)
        decrypted = new_engine.decrypt(encrypted)

        assert decrypted == data