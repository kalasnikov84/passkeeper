import secrets
import string
import re


class PasswordGenerator:
    DEFAULT_LENGTH = 16
    DEFAULT_CHARS = string.ascii_letters + string.digits + string.punctuation

    @classmethod
    def generate(cls, length: int = DEFAULT_LENGTH,
                  use_upper: bool = True, use_lower: bool = True,
                  use_digits: bool = True, use_special: bool = True,
                  exclude_chars: str = None) -> str:
        chars = ""
        if use_upper:
            chars += string.ascii_uppercase
        if use_lower:
            chars += string.ascii_lowercase
        if use_digits:
            chars += string.digits
        if use_special:
            chars += string.punctuation

        if not chars:
            chars = string.ascii_letters + string.digits

        if exclude_chars:
            chars = re.sub(f'[{"".join(exclude_chars)}]', '', chars)

        password = []
        if use_upper:
            password.append(secrets.choice(string.ascii_uppercase))
        if use_lower:
            password.append(secrets.choice(string.ascii_lowercase))
        if use_digits:
            password.append(secrets.choice(string.digits))
        if use_special:
            password.append(secrets.choice(string.punctuation))

        remaining_length = length - len(password)
        if remaining_length > 0:
            password.extend(secrets.choice(chars) for _ in range(remaining_length))

        secrets.SystemRandom().shuffle(password)
        return ''.join(password)

    @classmethod
    def generate_pin(cls, length: int = 4) -> str:
        return ''.join(secrets.choice(string.digits) for _ in range(length))

    @classmethod
    def generate_passphrase(cls, words: int = 4, separator: str = "-") -> str:
        wordlist = ["apple", "banana", "cherry", "dragon", "eagle", "forest",
                 "guitar", "honor", "island", "jungle", "knight", "lemon",
                 "mountain", "night", "ocean", "planet", "queen", "river",
                 "shield", "tiger", "unity", "vision", "water", "xenon",
                 "youth", "zebra"]
        selected = [secrets.choice(wordlist) for _ in range(words)]
        return separator.join(selected)