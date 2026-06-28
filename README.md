# Архивариус — автономный Google-ассистент

**Архивариус** — это автономный Python-агент для работы с Gmail и Google Calendar.
Агент умеет читать почту, искать письма, готовить и отправлять письма, управлять событиями календаря
и формировать утреннюю сводку. Построен как самостоятельный проект, который можно запустить локально
после предоставления Google OAuth credentials.

Этот репозиторий создан в качестве примера выполненной работы для портфолио.
Реальные credentials не публикуются.

---

## 🚀 Возможности

- 📧 Просмотр непрочитанных писем Gmail.
- 📄 Чтение конкретного письма с отметкой о прочтении.
- ✉️ Подготовка черновика письма (без отправки).
- ✉️ Отправка письма только с флагом `--confirm` и явным подтверждением.
- 🗑️ Удаление письма только в корзину.
- 🔍 Поиск писем по Gmail-запросам.
- 📅 События на сегодня, за конкретную дату, ближайшие дни.
- ➕ Создание и удаление событий календаря.
- ☀️ Утренняя сводка (консоль / опционально Telegram).

---

## 🏗️ Структура проекта

```
google-assistant-archivarius/
├── archivarius/
│   ├── __init__.py
│   ├── config.py          # центральная конфигурация
│   ├── shared.py          # авторизация, сервисы Google, логирование
│   ├── auth.py            # OAuth-авторизация
│   ├── gmail.py           # операции Gmail
│   ├── calendar.py        # операции Calendar
│   ├── draft.py           # создание черновика
│   ├── briefing.py        # утренняя сводка
│   └── run.py             # простой интерактивный запускатель
├── data/                  # credentials.json + token.json (не в Git)
├── logs/                  # логи работы
├── temp/                  # черновики
├── .env.example           # шаблон переменных окружения
├── .gitignore             # исключение секретов
├── requirements.txt       # зависимости
└── README.md              # этот файл
```

---

## ⚙️ Установка и запуск

### 1. Клонирование и зависимости

```bash
git clone <repo-url>
cd google-assistant-archivarius
pip install -r requirements.txt
```

### 2. Создание Google Cloud credentials

1. Перейдите в [Google Cloud Console](https://console.cloud.google.com/).
2. Создайте проект или выберите существующий.
3. Включите API:
   - **Gmail API**
   - **Google Calendar API**
4. Создайте OAuth 2.0 credentials с типом **Desktop app**.
5. Скачайте файл `client_secret_*.json`.

### 3. Размещение credentials

Переименуйте скачанный файл в `credentials.json` и положите в папку `data/`:

```
google-assistant-archivarius/
└── data/
    └── credentials.json
```

> ⚠️ Файл `data/credentials.json` и все токены исключены из Git через `.gitignore`.

### 4. Авторизация

```bash
python -m archivarius.auth
```

Откроется браузер, нужно войти в Google-аккаунт. После успешной авторизации
в папке `data/` появится `token.json`.

### 5. Настройка окружения (опционально)

Скопируйте `.env.example` в `.env` и отредактируйте при необходимости:

```bash
cp .env.example .env
```

По умолчанию таймзона: `Europe/Minsk`.

---

## 🖥️ Использование

### Интерактивный запускатель

```bash
python -m archivarius.run mail         # непрочитанные письма
python -m archivarius.run calendar     # события на сегодня
python -m archivarius.run briefing     # утренняя сводка
python -m archivarius.run auth         # авторизация
```

### Прямые команды

**Gmail:**
```bash
python -m archivarius.gmail list_unread --max 5
python -m archivarius.gmail read <msg_id>
python -m archivarius.gmail search "from:boss@example.com is:unread"
python -m archivarius.draft user@example.com "Тема" "Текст письма"
python -m archivarius.gmail send --confirm user@example.com "Тема" "Текст письма"
python -m archivarius.gmail trash <msg_id>
```

**Calendar:**
```bash
python -m archivarius.calendar today
python -m archivarius.calendar date 2026-06-26
python -m archivarius.calendar upcoming --days 3
python -m archivarius.calendar create "Встреча" "2026-06-28T15:00:00" "2026-06-28T16:00:00"
python -m archivarius.calendar delete <event_id>
```

**Daily briefing:**
```bash
python -m archivarius.briefing
python -m archivarius.briefing --telegram   # если настроен Telegram
```

---

## 🛡️ Safety и ограничения

1. **Отправка письма** возможна только с флагом `--confirm` — защита от случайной отправки.
2. **Подготовка черновика** (`archivarius.draft`) не отправляет письмо.
3. **Удаление писем** работает только в корзину (`trash`).
4. **Удаление события** — перманентное, используется только после подтверждения.
5. Поддерживается только primary календарь.
6. Письма — plain text, без вложений и HTML.

---

## 🔐 Безопасность

- `data/credentials.json` и `data/token.json` никогда не попадают в Git.
- Переноси секреты через менеджер паролей или зашифрованный архив.
- В `.env` можно указать токен Telegram, но он тоже исключён из Git.

---

## 🧰 Стек

- Python 3.10+
- `google-api-python-client`
- `google-auth-oauthlib`
- `python-dotenv`
- `tzdata` (для корректной работы таймзон на Windows)

---

## 👤 Автор

Игорь — пример реализации автономного AI-ассистента для портфолио.

---

**Статус:** проект готов к запуску, но в данном репозитории credentials не предоставлены.
Для работы необходимо создать собственные Google Cloud credentials и пройти OAuth-авторизацию.
