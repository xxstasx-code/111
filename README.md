# Изи Чат — компактный чат стримера

Версия с компактной компоновкой по предоставленным скриншотам: тёмный фон, приветственный бейдж, пустая рабочая область, строка ввода внизу, отдельная круглая кнопка Twitch, панель платформ и подсказки slash-команд.

## Сборка установщика Windows через GitHub

1. Создайте репозиторий GitHub (можно Private).
2. Загрузите **содержимое этой папки** в корень репозитория. `package.json`, `src`, `server`, `electron`, `.github` должны лежать прямо в корне.
3. Откройте **Actions → Build Изи Чат for Windows → Run workflow → Run workflow**.
4. После успешного запуска откройте workflow run и скачайте `Izi-Chat-Windows-Installer` из Artifacts.
5. Распакуйте ZIP и запустите `Izi-Chat-Setup-1.0.0-x64.exe`.

Сборка также автоматически запускается после push в `main` или `master`.

## Локальный запуск

Требуется Node.js 22 или новее:

```bash
npm install
npm run dev
```

Веб-превью: http://localhost:5173

## Текущее состояние

Это визуальный MVP. Командные подсказки и часть команд работают локально; сообщения можно добавлять в локальный предпросмотр. Реальный мультичат Twitch/YouTube/Kick, OAuth, отправка команд на платформы, получение донатов и полноценная связка OBS требуют отдельной реализации и проверки. Не публикуйте токены и `.env` в GitHub.


## Исправление пустого окна Electron

В сборке Vite используется `base: "./"`. Это обязательно для desktop-сборки, которая открывает `dist/index.html` через `file://`: CSS и JavaScript должны загружаться по относительным путям (`./assets/...`), а не от корня диска. Если ранее была установлена старая версия, удалите её и установите свежий артефакт из GitHub Actions.


## Дополнительные настройки интерфейса
- Выпадающий список аккаунтов Twitch / YouTube / Kick; локальные профили сохраняются на устройстве.
- Раздел «Боты и рассылки» хранит имена ботов и шаблон анонса локально. Отправка рассылок требует API/OAuth соответствующей платформы.
- Выбор валюты отображения: RUB, USD, EUR, GBP, UAH, KZT, TRY. Это формат отображения, а не конвертация валют.
- Раздел DonationAlerts сохраняет ссылку на страницу/виджет. Поток донатов в реальном времени ещё требует OAuth/API и WebSocket-интеграции.
- Поле чата показывает «Сообщение в чат», пока не выбран профиль, и «Сообщение в @ник» после выбора локального профиля. Добавление профиля само по себе не авторизует аккаунт.


## Logo
The application header uses `public/izi-chat-logo.webp`. The supplied mascot artwork is included in the project.

## Build on GitHub
The workflow builds the Windows NSIS installer and uploads it as an Actions artifact. Publishing to GitHub Releases is disabled (`--publish never`).

## Current integration status
Account profiles, bot names, announcement templates, currency display preferences, and DonationAlerts URL are local UI settings. They do not by themselves authorize platform accounts or send messages. Live Twitch/YouTube/Kick chat, bot delivery, and DonationAlerts event streaming require their respective OAuth/API integrations.
