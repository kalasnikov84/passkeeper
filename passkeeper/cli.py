import click
import os
import sys
import json
import time
from pathlib import Path

from .crypto import CryptoEngine
from .storage import Vault
from .generator import PasswordGenerator

LOCK_TIMEOUT = 300
SESSION_FILE = os.path.expanduser("~/.passkeeper/.session")


MESSAGES = {
    "en": {
        "enter_master": "Enter master password: ",
        "confirm_master": "Confirm master password: ",
        "wrong_password": "Wrong master password. Try again.",
        "mismatch": "Passwords do not match.",
        "unlocked": "Vault unlocked.",
        "locked": "Vault locked.",
        "entry_added": "Entry added successfully.",
        "entry_updated": "Entry updated successfully.",
        "entry_deleted": "Entry deleted successfully.",
        "no_entries": "No entries found.",
        "select_entry": "Select entry ID: ",
        "not_found": "Entry not found.",
        "title": "Title: ",
        "username": "Username: ",
        "password": "Password: ",
        "url": "URL: ",
        "notes": "Notes: ",
        "generate_password": "Generate password? [y/N]: ",
        "show_password": "Show password? [y/N]: ",
        "exported": "Data exported to {}",
        "imported": "Data imported from {}",
        "pass_generated": "Generated password: {}",
        "passphrase_generated": "Generated passphrase: {}",
        "wrong_choice": "Invalid choice.",
        "locked_timeout": "Session locked due to inactivity.",
        "vault_init": "Initializing new vault...",
        "vault_exists": "Vault already exists.",
        "language": "Language (en/ru): ",
        "auto_lock": "Auto-lock timeout in minutes: ",
    },
    "ru": {
        "enter_master": "Введите мастер-пароль: ",
        "confirm_master": "Подтвердите мастер-пароль: ",
        "wrong_password": "Неверный мастер-пароль. Попробуйте снова.",
        "mismatch": "Пароли не совпадают.",
        "unlocked": "Хранилище разблокировано.",
        "locked": "Хранилище заблокировано.",
        "entry_added": "Запись добавлена.",
        "entry_updated": "Запись обновлена.",
        "entry_deleted": "Запись удалена.",
        "no_entries": "Записей не найдено.",
        "select_entry": "Выберите ID записи: ",
        "not_found": "Запись не найдена.",
        "title": "Название: ",
        "username": "Имя пользователя: ",
        "password": "Пароль: ",
        "url": "URL: ",
        "notes": "Заметки: ",
        "generate_password": "Сгенерировать пароль? [y/N]: ",
        "show_password": "Показать пароль? [y/N]: ",
        "exported": "Данные экспортированы в {}",
        "imported": "Данные импортированы из {}",
        "pass_generated": "Сгенерированный пароль: {}",
        "passphrase_generated": "Сгенерированная фраза: {}",
        "wrong_choice": "Неверный выбор.",
        "locked_timeout": "Сессия заблокирована из-за неактивности.",
        "vault_init": "Инициализация нового хранилища...",
        "vault_exists": "Хранилище уже существует.",
        "language": "Язык (en/ru): ",
        "auto_lock": "Автоблокировка (минуты): ",
    }
}


class SessionManager:
    def __init__(self):
        self.locked = True
        self.last_activity = 0
        self.crypto = None
        self.vault = None
        self.language = "en"
        self.timeout = LOCK_TIMEOUT
        self.salt = None
        self.password_hash = None
        self._load_session()

    def _load_session(self):
        if os.path.exists(SESSION_FILE):
            try:
                with open(SESSION_FILE, "r") as f:
                    data = json.load(f)
                    self.salt = bytes.fromhex(data["salt"])
                    self.password_hash = data["password_hash"]
                    self.language = data.get("language", "en")
                    self.timeout = data.get("timeout", LOCK_TIMEOUT)
            except:
                pass

    def _save_session(self):
        os.makedirs(os.path.dirname(SESSION_FILE), exist_ok=True)
        with open(SESSION_FILE, "w") as f:
            json.dump({
                "salt": self.salt.hex(),
                "password_hash": self.password_hash,
                "language": self.language,
                "timeout": self.timeout
            }, f)

    def _check_timeout(self):
        if not self.locked and time.time() - self.last_activity > self.timeout:
            self.locked = True
            self.crypto = None
            self.vault = None
            return True
        return False

    def _update_activity(self):
        self.last_activity = time.time()

    def reset(self):
        self.locked = True
        self.crypto = None
        self.vault = None
        if os.path.exists(SESSION_FILE):
            os.remove(SESSION_FILE)


session = SessionManager()


def t(key: str) -> str:
    return MESSAGES[session.language].get(key, key)


def get_password(prompt: str, confirm: bool = False) -> str:
    env_pass = os.environ.get("PASSKEEPER_PASSWORD")
    if env_pass:
        return env_pass
    
    if sys.stdin.isatty():
        if confirm:
            p1 = click.prompt(prompt, hide_input=True)
            p2 = click.prompt(t("confirm_master"), hide_input=True)
            if p1 != p2:
                click.echo(t("mismatch"))
                sys.exit(1)
            return p1
        return click.prompt(prompt, hide_input=True)
    
    def read_line():
        line = sys.stdin.readline()
        return line.rstrip("\n") if line else ""
    
    click.echo(prompt, nl=False)
    p1 = read_line()
    if not p1:
        click.echo("Password cannot be empty")
        sys.exit(1)
    
    if confirm:
        click.echo(t("confirm_master"), nl=False)
        p2 = read_line()
        if p1 != p2:
            click.echo(t("mismatch"))
            sys.exit(1)
    
    return p1


def setup_vault():
    vault = Vault()
    if vault.get_config("salt"):
        click.echo(t("vault_exists"))
        return False

    try:
        session.language = click.prompt(t("language"), default="en")
        timeout = click.prompt(t("auto_lock"), default=5, type=int)
        session.timeout = timeout * 60
    except:
        session.language = "en"
        session.timeout = 300

    password = get_password(t("enter_master"), confirm=True)

    session.salt = os.urandom(16)
    session.password_hash = CryptoEngine.hash_password(password, session.salt)
    session._save_session()

    session.crypto = CryptoEngine(password, session.salt)
    session.vault = Vault()

    vault.set_config("salt", session.salt.hex())
    vault.set_config("password_hash", session.password_hash)
    vault.set_config("language", session.language)
    vault.set_config("timeout", str(session.timeout))

    return True


def unlock_vault():
    vault = Vault()
    salt_hex = vault.get_config("salt")
    if not salt_hex:
        click.echo(t("vault_init"))
        return setup_vault()

    session.salt = bytes.fromhex(salt_hex)
    stored_hash = vault.get_config("password_hash")

    password = get_password(t("enter_master"))
    if CryptoEngine.verify_password(password, session.salt, stored_hash):
        session.crypto = CryptoEngine(password, session.salt)
        session.vault = vault
        session.language = vault.get_config("language") or "en"
        session.timeout = int(vault.get_config("timeout") or LOCK_TIMEOUT)
        session.locked = False
        session._update_activity()
        return True
    click.echo(t("wrong_password"))
    return False


def lock_vault():
    session.locked = True
    session.crypto = None
    session.vault = None
    click.echo(t("locked"))


def check_unlocked():
    if session.locked:
        if not unlock_vault():
            sys.exit(1)
    session._check_timeout()
    if session.locked:
        click.echo(t("locked_timeout"))
        sys.exit(1)


@click.group()
def cli():
    pass


@cli.command()
def init():
    setup_vault()
    click.echo(t("unlocked"))


@cli.command()
def unlock():
    check_unlocked()
    click.echo(t("unlocked"))


@cli.command()
def lock():
    lock_vault()


@cli.command()
def status():
    click.echo(f"Status: {'locked' if session.locked else 'unlocked'}")


@cli.command()
@click.option("-t", "--title", required=True, help="Title")
@click.option("-u", "--username", help="Username")
@click.option("-p", "--password", help="Password")
@click.option("--url", help="URL")
@click.option("-n", "--notes", help="Notes")
@click.option("-g", "--generate", is_flag=True, help="Generate password")
def add(title, username, password, url, notes, generate):
    check_unlocked()

    if generate:
        password = PasswordGenerator.generate()
        click.echo(t("pass_generated").format(password))

    if not password:
        password = click.prompt(t("password"), hide_input=True)

    encrypted = session.crypto.encrypt(password)
    session.vault.add_entry(title, encrypted, username, url, notes)
    click.echo(t("entry_added"))


@cli.command()
def list():
    check_unlocked()

    entries = session.vault.get_all_entries()
    if not entries:
        click.echo(t("no_entries"))
        return

    for entry in entries:
        click.echo(f"[{entry['id']}] {entry['title']} | {entry.get('username', '-')}")


@cli.command()
@click.option("-i", "--id", type=int, required=True, help="Entry ID")
@click.option("-s", "--show", is_flag=True, help="Show password")
def get(id, show):
    check_unlocked()

    entry = session.vault.get_entry(id)
    if not entry:
        click.echo(t("not_found"))
        return

    click.echo(f"Title: {entry['title']}")
    click.echo(f"Username: {entry.get('username', '-')}")

    if show:
        decrypted = session.crypto.decrypt(entry['password'])
        click.echo(f"Password: {decrypted}")
    else:
        click.echo(f"Password: {'*' * 8}")

    if entry.get('url'):
        click.echo(f"URL: {entry['url']}")
    if entry.get('notes'):
        click.echo(f"Notes: {entry['notes']}")


@cli.command()
@click.option("-i", "--id", type=int, required=True, help="Entry ID")
@click.option("-t", "--title", help="Title")
@click.option("-u", "--username", help="Username")
@click.option("-p", "--password", help="Password")
@click.option("--url", help="URL")
@click.option("-n", "--notes", help="Notes")
def update(id, title, username, password, url, notes):
    check_unlocked()

    encrypted = None
    if password:
        encrypted = session.crypto.encrypt(password)

    session.vault.update_entry(id, title, encrypted, username, url, notes)
    click.echo(t("entry_updated"))


@cli.command()
@click.option("-i", "--id", type=int, required=True, help="Entry ID")
def delete(id):
    check_unlocked()

    session.vault.delete_entry(id)
    click.echo(t("entry_deleted"))


@cli.command()
@click.argument("file", type=click.Path())
def export(file):
    check_unlocked()

    entries = session.vault.get_all_entries()
    decrypted_entries = []
    for entry in entries:
        decrypted = session.crypto.decrypt(entry["password"])
        decrypted_entries.append({
            "id": entry["id"],
            "title": entry["title"],
            "username": entry.get("username"),
            "password": decrypted,
            "url": entry.get("url"),
            "notes": entry.get("notes"),
            "created_at": entry["created_at"],
            "updated_at": entry["updated_at"]
        })

    with open(file, "w") as f:
        json.dump(decrypted_entries, f, indent=2, ensure_ascii=False)

    click.echo(t("exported").format(file))


@cli.command()
@click.argument("file", type=click.Path(exists=True))
def import_(file):
    check_unlocked()

    with open(file, "r") as f:
        data = json.load(f)

    for entry in data:
        encrypted = session.crypto.encrypt(entry["password"])
        session.vault.add_entry(
            title=entry["title"],
            encrypted_password=encrypted,
            username=entry.get("username"),
            url=entry.get("url"),
            notes=entry.get("notes")
        )

    click.echo(t("imported").format(file))


@cli.command()
@click.option("-l", "--length", default=16, type=int, help="Password length")
@click.option("--no-upper", is_flag=True, help="No uppercase")
@click.option("--no-lower", is_flag=True, help="No lowercase")
@click.option("--no-digits", is_flag=True, help="No digits")
@click.option("--no-special", is_flag=True, help="No special characters")
def gen(length, no_upper, no_lower, no_digits, no_special):
    password = PasswordGenerator.generate(
        length=length,
        use_upper=not no_upper,
        use_lower=not no_lower,
        use_digits=not no_digits,
        use_special=not no_special
    )
    click.echo(password)


@cli.command()
@click.option("-w", "--words", default=4, type=int, help="Number of words")
@click.option("-s", "--separator", default="-", help="Separator")
def phrase(words, separator):
    result = PasswordGenerator.generate_passphrase(words, separator)
    click.echo(result)


@cli.command()
def rm():
    session.reset()
    vault = Vault()
    os.remove(vault.db_path)
    click.echo("Vault removed.")


@cli.command()
def info():
    click.echo("""
╔══════════════════════════════════════════════════════════════╗
║                        PassKeeper                           ║
╠══════════════════════════════════════════════════════════════╣
║  Secure password manager with AES-GCM encryption             ║
║                                                              ║
║  Commands:                                                  ║
║    passkeeper init        - Create new vault                ║
║    passkeeper add -t "X"    - Add password                   ║
║    passkeeper list         - List all                        ║
║    passkeeper get -i ID    - View password                  ║
║    passkeeper lock        - Lock vault                      ║
║    passkeeper gen         - Generate password                ║
║    passkeeper rm         - Remove vault                     ║
║                                                              ║
║  For help: https://github.com/kalasnikov84/passkeeper       ║
║  Telegram: @kalasnikov_web9                                ║
╚══════════════════════════════════════════════════════════════╝
""")


if __name__ == "__main__":
    cli()
