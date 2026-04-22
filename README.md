# PassKeeper

Secure password manager with CLI interface and AES-GCM encryption.

[English](#english) | [Русский](#russian)

---

## English

### Features

- AES-GCM encryption for all stored passwords
- Master password (never stored)
- SQLite database storage
- Auto-lock after N minutes of inactivity
- Export/Import in JSON format (with decryption)
- Strong password generator
- Bilingual interface (English/Russian)

### Installation

```bash
git clone https://github.com/kalasnikovweb/passkeeper.git
cd passkeeper
pip install -r requirements.txt
pip install -e .
```

Or use uv:

```bash
uv venv
uv pip install -r requirements.txt
uv pip install -e .
```

### Quick Start

1. **Initialize vault:**
   ```bash
   passkeeper init
   ```
   - Select language (en/ru)
   - Set auto-lock timeout (minutes)
   - Create master password

2. **Add password:**
   ```bash
   passkeeper add -t "Gmail" -u "myemail@gmail.com" -p "mypassword"
   # or generate random:
   passkeeper add -t "Gmail" -u "myemail@gmail.com" -g
   ```

3. **List entries:**
   ```bash
   passkeeper list
   ```

4. **View password:**
   ```bash
   passkeeper get -i 1 -s   # show password
   passkeeper get -i 1       # hide password
   ```

### All Commands

| Command | Description |
|---------|-------------|
| `passkeeper init` | Initialize new vault |
| `passkeeper unlock` | Unlock vault |
| `passkeeper lock` | Lock vault |
| `passkeeper status` | Show lock status |
| `passkeeper add -t "Title" -u "user" -p "pass"` | Add new entry |
| `passkeeper add -t "Title" -g` | Generate random password |
| `passkeeper list` | List all entries |
| `passkeeper get -i ID -s` | View entry with password |
| `passkeeper update -i ID -p "pass"` | Update password |
| `passkeeper delete -i ID` | Delete entry |
| `passkeeper export file.json` | Export to JSON |
| `passkeeper import file.json` | Import from JSON |
| `passkeeper gen` | Generate password (16 chars) |
| `passkeeper gen -l 24` | Generate password (24 chars) |
| `passkeeper gen --no-special` | Without special chars |
| `passkeeper phrase` | Generate passphrase (4 words) |
| `passkeeper phrase -w 6` | Generate passphrase (6 words) |
| `passkeeper rm` | Remove vault |
| `passkeeper info` | Show help & contact |

### Options for `add`

| Option | Description |
|--------|-------------|
| `-t, --title` | Entry title (required) |
| `-u, --username` | Username |
| `-p, --password` | Password |
| `--url` | Website URL |
| `-n, --notes` | Notes |
| `-g, --generate` | Generate random password |

### Options for `gen`

| Option | Description | Default |
|--------|-------------|---------|
| `-l, --length` | Password length | 16 |
| `--no-upper` | Without uppercase | - |
| `--no-lower` | Without lowercase | - |
| `--no-digits` | Without digits | - |
| `--no-special` | Without special chars | - |

### For Scripts

Use environment variable `PASSKEEPER_PASSWORD`:

```bash
PASSKEEPER_PASSWORD="mysecret" passkeeper list
PASSKEEPER_PASSWORD="mysecret" passkeeper add -t "Site" -u "user" -g
```

### Security

- AES-256-GCM encryption
- PBKDF2 with 100,000 iterations for key derivation
- Random salt per vault
- Nonce is generated for each encryption
- Master password is NEVER stored

### License

MIT

---

### Связь / Contact

Telegram: @kalasnikov_web9

---

## Russian

### Возможности

- Шифрование AES-GCM для всех паролей
- Мастер-п��роль (не сохраняется)
- База данных SQLite
- Автоблокировка через N минут бездействия
- Экспорт/Импорт в JSON
- Генератор сложных паролей
- Двуязычный интерфейс (Английский/Русский)

### Установка

```bash
git clone https://github.com/kalasnikovweb/passkeeper.git
cd passkeeper
pip install -r requirements.txt
pip install -e .
```

### Быстрый старт

1. **Создать хранилище:**
   ```bash
   passkeeper init
   ```
   - Выбрать язык (ru/en)
   - Установить автоблокировку (минуты)
   - Придумать мастер-пароль

2. **Добавить пароль:**
   ```bash
   passkeeper add -t "Gmail" -u "myemail@gmail.com" -p "mypassword"
   # или сгенерировать:
   passkeeper add -t "Gmail" -u "myemail@gmail.com" -g
   ```

3. **Список:**
   ```bash
   passkeeper list
   ```

4. **Посмотреть пароль:**
   ```bash
   passkeeper get -i 1 -s   # показать
   passkeeper get -i 1       # скрыть
   ```

### Все команды

| Команда | Описание |
|---------|----------|
| `passkeeper init` | Создать хранилище |
| `passkeeper unlock` | Разблокировать |
| `passkeeper lock` | Заблокировать |
| `passkeeper status` | Статус |
| `passkeeper add -t "Название" -u "пользователь" -p "пароль"` | Добавить |
| `passkeeper add -t "Название" -g` | Сгенерировать пароль |
| `passkeeper list` | Список всех записей |
| `passkeeper get -i ID -s` | Показать с паролем |
| `passkeeper update -i ID -p "пароль"` | Изменить пароль |
| `passkeeper delete -i ID` | Удалить запись |
| `passkeeper export файл.json` | Экспорт в JSON |
| `passkeeper import файл.json` | Импорт из JSON |
| `passkeeper gen` | Сгенерировать пароль (16 символов) |
| `passkeeper gen -l 24` | Сгенерировать (24 символа) |
| `passkeeper gen --no-special` | Без спецсимволов |
| `passkeeper phrase` | Мнемоническая фраза (4 слова) |
| `passkeeper phrase -w 6` | Мнемоническая фраза (6 слов) |
| `passkeeper rm` | Удалить хранилище |
| `passkeeper info` | Помощь и контакты |

### Опции add

| Опция | Описание |
|-------|----------|
| `-t, --title` | Название (обязательно) |
| `-u, --username` | Имя пользователя |
| `-p, --password` | Пароль |
| `--url` | Сайт |
| `-n, --notes` | Заметки |
| `-g, --generate` | Сгенерировать пароль |

### Опции gen

| Опция | Описание | По умолчанию |
|--------|-------------|-------------|
| `-l, --length` | Длина пароля | 16 |
| `--no-upper` | Без заглавных | - |
| `--no-lower` | Без строчных | - |
| `--no-digits` | Без цифр | - |
| `--no-special` | Без спецсимволов | - |

### Для скриптов

Используйте переменную `PASSKEEPER_PASSWORD`:

```bash
PASSKEEPER_PASSWORD="мойсекрет" passkeeper list
PASSKEEPER_PASSWORD="мойсекрет" passkeeper add -t "Site" -u "user" -g
```

### Безопасность

- Шифрование AES-256-GCM
- PBKDF2 со 100 000 итераций
- Соль уникальна для каждого хранилища
- Nonce генерируется для каждого шифрования
- Мастер-паро��ь Н��КОГДА не сохраняется

### Лицензия

MIT