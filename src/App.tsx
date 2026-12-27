import { useEffect, useMemo, useRef, useState } from "react";
import { Activity, AudioLines, Bell, Check, ChevronDown, CircleHelp, Eye, Gamepad2, HandCoins, Headphones, MessageCircle, Mic2, MoreHorizontal, Music2, PanelLeft, Pin, Radio, Settings, Shield, SlidersHorizontal, Sparkles, Twitch, Volume2, Wifi, X, Youtube, Send, Command, MonitorUp, Keyboard, Globe, Palette, Video, Wallet, Megaphone, LayoutDashboard, Minus, Square, Plus, Bot, Link2 } from "lucide-react";

type Platform = "Twitch" | "YouTube" | "Kick";
type ChatMessage = { id: number; platform: Platform; user: string; text: string; time: string; color: string };
const platformMeta: Record<Platform, { short: string; color: string }> = {
  Twitch: { short: "TW", color: "#a970ff" },
  YouTube: { short: "YT", color: "#ff4545" },
  Kick: { short: "K", color: "#53d769" }
};
const initialMessages: ChatMessage[] = [];
const settingsGroups = [
  { title: "Трансляция", items: [{ id: "streams", label: "Трансляции и чаты", icon: Video }, { id: "donations", label: "Донаты и уведомления", icon: HandCoins }, { id: "donationalerts", label: "DonationAlerts", icon: Wallet }, { id: "announcements", label: "Анонсы эфира", icon: Megaphone }, { id: "bots", label: "Боты и рассылки", icon: Bot }] },
  { title: "Чат и виджеты", items: [{ id: "chatwidget", label: "Виджет чата", icon: MessageCircle }, { id: "dock", label: "Док-панель чата", icon: PanelLeft }, { id: "tts", label: "Озвучка сообщений", icon: AudioLines }, { id: "fundraising", label: "Сбор средств", icon: Wallet }, { id: "online", label: "Виджет онлайна", icon: Eye }] },
  { title: "Приложение", items: [{ id: "appearance", label: "Внешний вид", icon: Palette }, { id: "language", label: "Язык, время и валюта", icon: Globe }, { id: "sound", label: "Звук и уведомления", icon: Bell }, { id: "game", label: "Игровой режим", icon: Gamepad2 }, { id: "hotkeys", label: "Горячие клавиши", icon: Keyboard }, { id: "help", label: "Помощь и поддержка", icon: CircleHelp }] }
];
const commandList = [
  ["/clear", "Очистить историю чата"], ["/slow", "Ограничить частоту сообщений"], ["/slowoff", "Выключить медленный режим"],
  ["/followers", "Чат только для подписчиков"], ["/followersoff", "Выключить режим подписчиков"],
  ["/subscribers", "Чат только для платных подписчиков"], ["/subscribersoff", "Выключить режим подписчиков"],
  ["/emoteonly", "Чат только из эмодзи"], ["/emoteonlyoff", "Выключить режим эмодзи"],
  ["/uniquechat", "Запретить повторяющиеся сообщения"], ["/uniquechatoff", "Разрешить повторяющиеся сообщения"],
  ["/shield", "Включить защитный режим"], ["/shieldoff", "Выключить защитный режим"]
] as const;

function App() {
  const [messages, setMessages] = useState(initialMessages);
  const [draft, setDraft] = useState("");
  const [platform, setPlatform] = useState<Platform>("Twitch");
  const [activeFilter, setActiveFilter] = useState<"Все" | Platform>("Все");
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [settingsPage, setSettingsPage] = useState("root");
  const [menuOpen, setMenuOpen] = useState(false);
  const [tts, setTts] = useState(true);
  const [overlayTop, setOverlayTop] = useState(false);
  const [alwaysOnTop, setAlwaysOnTop] = useState(false);
  const [sound, setSound] = useState(true);
  const [slowMode, setSlowMode] = useState(false);
  const [followersOnly, setFollowersOnly] = useState(false);
  const [toast, setToast] = useState("");
  const [showCommands, setShowCommands] = useState(false);
  const [donations, setDonations] = useState(0);
  const [streaming, setStreaming] = useState(false);
  const [accountMenuOpen, setAccountMenuOpen] = useState(false);
  const [accounts, setAccounts] = useState<{id:number; platform:Platform; nick:string}[]>(() => { try { return JSON.parse(localStorage.getItem("izi-chat-accounts") || "[]"); } catch { return []; } });
  const [activeAccountId, setActiveAccountId] = useState<number | null>(null);
  const [currency, setCurrency] = useState(() => localStorage.getItem("izi-chat-currency") || "RUB");
  const [botName, setBotName] = useState("");
  const [telegramToken, setTelegramToken] = useState("");
  const [telegramChatId, setTelegramChatId] = useState("");
  const [telegramTokenVisible, setTelegramTokenVisible] = useState(false);
  const [ttsVoice, setTtsVoice] = useState("");
  const [ttsVoices, setTtsVoices] = useState<SpeechSynthesisVoice[]>([]);
  const [bots, setBots] = useState<string[]>(() => { try { return JSON.parse(localStorage.getItem("izi-chat-bots") || "[]"); } catch { return []; } });
  const [announcementTemplate, setAnnouncementTemplate] = useState("🔴 {channel} начинает эфир! Заходи: {url}");
  const [donationAlertsUrl, setDonationAlertsUrl] = useState(() => localStorage.getItem("izi-chat-da-url") || "");
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (!("speechSynthesis" in window)) return;
    const loadVoices = () => setTtsVoices(window.speechSynthesis.getVoices());
    loadVoices(); window.speechSynthesis.onvoiceschanged = loadVoices;
    return () => { window.speechSynthesis.onvoiceschanged = null; };
  }, []);
  useEffect(() => {
    try {
      const raw = localStorage.getItem("izi-chat-settings");
      if (raw) {
        const s = JSON.parse(raw);
        setTts(s.tts ?? true); setOverlayTop(s.overlayTop ?? false); setAlwaysOnTop(s.alwaysOnTop ?? false);
        setSound(s.sound ?? true); setSlowMode(s.slowMode ?? false); setFollowersOnly(s.followersOnly ?? false);
      }
    } catch {}
  }, []);
  useEffect(() => {
    localStorage.setItem("izi-chat-settings", JSON.stringify({ tts, overlayTop, alwaysOnTop, sound, slowMode, followersOnly }));
  }, [tts, overlayTop, alwaysOnTop, sound, slowMode, followersOnly]);

  useEffect(() => { localStorage.setItem("izi-chat-accounts", JSON.stringify(accounts)); }, [accounts]);
  useEffect(() => { localStorage.setItem("izi-chat-currency", currency); }, [currency]);
  useEffect(() => { localStorage.setItem("izi-chat-bots", JSON.stringify(bots)); }, [bots]);
  useEffect(() => { localStorage.setItem("izi-chat-da-url", donationAlertsUrl); }, [donationAlertsUrl]);
  const activeAccount = accounts.find(a => a.id === activeAccountId) || accounts[0];
  const currencySymbol: Record<string,string> = { RUB:"₽", USD:"$", EUR:"€", GBP:"£", UAH:"₴", KZT:"₸", TRY:"₺" };
  const addAccount = (p: Platform) => { const nick = window.prompt(`Ник аккаунта ${p}:`); if (!nick?.trim()) return; const a={id:Date.now(),platform:p,nick:nick.trim().replace(/^@/,"")}; setAccounts(old=>[...old,a]);setActiveAccountId(a.id);setPlatform(p);notify(`Профиль ${a.nick} добавлен локально. Для доступа к реальному чату нужен OAuth.`); };
  const notify = (message: string) => { setToast(message); window.setTimeout(() => setToast(""), 2300); };
  const visibleMessages = useMemo(() => activeFilter === "Все" ? messages : messages.filter(m => m.platform === activeFilter), [messages, activeFilter]);
  const speak = (text: string) => {
    if (!tts) return notify("Озвучка отключена в настройках");
    if (!("speechSynthesis" in window)) return notify("Синтез речи недоступен");
    const u = new SpeechSynthesisUtterance(text); const selected = ttsVoices.find(v => v.voiceURI === ttsVoice); if (selected) u.voice = selected; else u.lang = "ru-RU"; window.speechSynthesis.speak(u);
  };
  const send = () => {
    const value = draft.trim();
    if (!value) return;
    if (value.startsWith("/")) {
      const command = value.split(" ")[0].toLowerCase();
      if (command === "/clear") setMessages([]);
      else if (command === "/slow") setSlowMode(true);
      else if (command === "/slowoff") setSlowMode(false);
      else if (command === "/followers") setFollowersOnly(true);
      else if (command === "/followersoff") setFollowersOnly(false);
      else if (command === "/shield") notify("Защитный режим включён (локальный макет)");
      else if (command === "/shieldoff") notify("Защитный режим выключен (локальный макет)");
      else notify(`Команда ${command} показана в демо-режиме`);
      setDraft(""); setShowCommands(false); return;
    }
    const meta = platformMeta[platform];
    setMessages(old => [...old, { id: Date.now(), platform, user: "uzuy__", text: value, time: new Date().toLocaleTimeString("ru-RU", { hour: "2-digit", minute: "2-digit" }), color: meta.color }]);
    setDraft(""); setShowCommands(false); notify("Сообщение добавлено в локальный предпросмотр");
  };
  const commandMatches = commandList.filter(c => c[0].startsWith(draft.toLowerCase()));
  const activeSetting = settingsGroups.flatMap(g => g.items).find(i => i.id === settingsPage);
  const SettingIcon = activeSetting?.icon;

  return <div className="compact-app">
    <header className="window-head">
      <div className="window-brand"><img className="brand-logo" src="/izi-chat-logo.webp" alt="Изи Чат"/><b>Изи Чат</b></div>
      <div className="head-actions">
        <button className="head-icon" title="Озвучка" onClick={() => { setTts(!tts); notify(tts ? "Озвучка выключена" : "Озвучка включена"); }}><AudioLines size={17}/></button>
        <button className="head-icon" title="Настройки" onClick={() => { setSettingsOpen(true); setSettingsPage("root"); }}><Settings size={17}/></button><span className="head-drag-space"/><button className="head-icon window-control" title="Свернуть" onClick={() => window.iziChat?.minimize()}><Minus size={16}/></button><button className="head-icon window-control" title="Развернуть" onClick={() => window.iziChat?.maximize()}><Square size={13}/></button><button className="head-icon window-control close-control" title="Закрыть" onClick={() => window.iziChat?.close()}><X size={17}/></button>
      </div>
    </header>

    <main className="chat-stage">
      {!settingsOpen ? <>
        <div className="welcome-line"><span className="welcome-mark">✦</span>Добро пожаловать!</div>
        {menuOpen && <div className="quick-menu">
          <div className="menu-stat"><span className="donation-mark">₽</span><div><b>Donation Alerts</b><small>{donations} донатов за эфир</small></div><strong>{donations} ₽</strong></div>
          <div className="menu-progress">В эфире {messages.length} из 3 платформ</div>
          {(["YouTube", "Twitch", "Kick"] as Platform[]).map(p => <div className="stream-row" key={p}><span className="stream-icon" style={{color:platformMeta[p].color}}>{platformMeta[p].short}</span><div><b>{p === "Twitch" ? "uzuy__" : p === "YouTube" ? "@uzuy-i" : "uzuy.___"}</b><small>{p}</small></div><span className="offline">{streaming ? "в эфире" : "не в эфире"}</span></div>)}
          <div className="menu-divider"/>
          <button onClick={() => {setOverlayTop(!overlayTop); notify(overlayTop ? "Окно возвращено из шапки" : "Режим шапки включён в макете");}}><Pin size={16}/> {overlayTop ? "Вернуть обычное окно" : "Перенести в шапку окна"}</button>
          <button onClick={() => {setAlwaysOnTop(!alwaysOnTop); window.iziChat?.setAlwaysOnTop(!alwaysOnTop); notify(alwaysOnTop ? "Поверх окон выключено" : "Поверх окон включено");}}><MonitorUp size={16}/> {alwaysOnTop ? "Не показывать поверх окон" : "Показать над лентой"}</button>
          <button onClick={() => {setSettingsOpen(true); setSettingsPage("fundraising"); setMenuOpen(false);}}><SlidersHorizontal size={16}/> Настроить статистику</button>
        </div>}
        <div className="messages-area">
          {visibleMessages.map(m => <div className="chat-message" key={m.id}>
            <span className="platform-badge" style={{background:platformMeta[m.platform].color+"22", color:platformMeta[m.platform].color}}>{platformMeta[m.platform].short}</span>
            <div className="message-content"><div className="message-author" style={{color:m.color}}>{m.user}</div><div className="message-copy">{m.text}</div></div>
            <button className="message-speak" title="Озвучить" onClick={() => speak(`${m.user}: ${m.text}`)}><Volume2 size={14}/></button>
          </div>)}

        </div>
        <div className="composer-wrap">
          {showCommands && draft.startsWith("/") && <div className="command-popup">{commandMatches.map(([cmd, desc]) => <button key={cmd} onClick={() => {setDraft(cmd + " "); setShowCommands(false); inputRef.current?.focus();}}><span className="command-icon">⌘</span><b>{cmd}</b><small>{desc}</small><span className="command-enter">↵</span></button>)}</div>}
          <div className="composer">
            <button className="platform-select" title="Аккаунты и чаты" onClick={() => setAccountMenuOpen(v => !v)}>
              {activeAccount?.platform === "YouTube" ? <Youtube size={21}/> : activeAccount?.platform === "Kick" ? <span className="kick-letter">K</span> : <Twitch size={21}/>}
            </button>
            {accountMenuOpen && <div className="account-picker"><div className="account-picker-title">Писать в чат</div>
              {accounts.length === 0 && <div className="account-empty">Аккаунты ещё не добавлены</div>}
              {accounts.map(a => <button className="account-option" key={a.id} onClick={() => {setActiveAccountId(a.id);setPlatform(a.platform);setAccountMenuOpen(false);}}><span className={`account-platform ${a.platform.toLowerCase()}`}>{a.platform === "Twitch" ? <Twitch size={16}/> : a.platform === "YouTube" ? <Youtube size={16}/> : "K"}</span><b>{a.nick}</b><span className="account-check">{activeAccount?.id === a.id ? "✓" : ""}</span></button>)}
              <div className="account-add-title">Добавить аккаунт</div>{(["Twitch","YouTube","Kick"] as Platform[]).map(p => <button className="account-add" key={p} onClick={() => addAccount(p)}><Plus size={16}/> Подключить {p}</button>)}
              <small className="account-note">Сейчас добавляется локальный профиль. Реальный доступ к сообщениям требует OAuth-приложения платформы.</small></div>}
            <input ref={inputRef} value={draft} onChange={e => {setDraft(e.target.value); setShowCommands(e.target.value.startsWith("/"));}} onKeyDown={e => {if(e.key === "Enter") send(); if(e.key === "Escape") setShowCommands(false);}} placeholder={activeAccount ? `Сообщение в @${activeAccount.nick}` : "Сообщение в чат"}/>
            <button className="send-button" onClick={send} title="Отправить"><Send size={16}/></button>
          </div>
          <div className="bottom-dock">
            <button className="donation-chip" onClick={() => {setDonations(d => d + 50); notify("Тестовый донат +50 ₽");}}><span>{currencySymbol[currency] || currency}</span> 0 {currencySymbol[currency] || currency}</button>
            <button className="dock-button" title="YouTube" onClick={() => {setPlatform("YouTube");setActiveFilter("YouTube");}}><Youtube size={15}/></button>
            <button className="dock-button" title="Twitch" onClick={() => {setPlatform("Twitch");setActiveFilter("Twitch");}}><Twitch size={15}/></button>
            <button className="dock-button" title="Kick" onClick={() => {setPlatform("Kick");setActiveFilter("Kick");}}><Music2 size={15}/></button>
            <span className="dock-spacer"/>
            <button className={`dock-live ${streaming ? "on" : ""}`} onClick={() => {setStreaming(!streaming); notify(streaming ? "Демо-эфир остановлен" : "Демо-эфир запущен");}}><span/> {streaming ? "LIVE" : "ЭФИР"}</button>
          </div>
        </div>
      </> : <section className="settings-view">
        <div className="settings-title"><button onClick={() => {if(settingsPage === "root") setSettingsOpen(false); else setSettingsPage("root");}}><X size={20}/></button><b>{settingsPage === "root" ? "Настройки" : activeSetting?.label || "Настройки"}</b><span/></div>
        {settingsPage === "root" ? <>
          <div className="profile-card"><div className="profile-avatar">U</div><div className="profile-info"><b>Uzuy</b><span>Аккаунт приложения</span></div></div>
          {settingsGroups.map(group => <div className="settings-group" key={group.title}><div className="group-caption">{group.title}</div>{group.items.map(item => {const Icon = item.icon; return <button className="settings-row" key={item.id} onClick={() => setSettingsPage(item.id)}><Icon size={19}/><span>{item.label}</span><span className="row-chevron">›</span></button>;})}</div>)}
        </> : <div className="setting-detail">
          <div className="detail-icon">{SettingIcon && <SettingIcon size={22}/>}</div>
          <h3>{activeSetting?.label}</h3>
          <p>Параметры раздела Изи Чат. Изменения сохраняются на этом устройстве.</p>
          {settingsPage === "streams" && <><SettingToggle label="Показывать Twitch" checked={true} onChange={() => notify("Настройка платформы")}/><SettingToggle label="Показывать YouTube" checked={true} onChange={() => notify("Настройка платформы")}/><SettingToggle label="Показывать Kick" checked={true} onChange={() => notify("Настройка платформы")}/><SettingToggle label="Показывать статус эфира" checked={streaming} onChange={setStreaming}/></>}
          {settingsPage === "tts" && <><SettingToggle label="Озвучивать сообщения" checked={tts} onChange={setTts}/><SettingToggle label="Озвучка новых сообщений" checked={tts} onChange={setTts}/><label className="select-label">Голос озвучки</label><select className="detail-select" value={ttsVoice} onChange={e => setTtsVoice(e.target.value)}><option value="">Автоматический русский голос</option>{ttsVoices.map(v => <option key={v.voiceURI} value={v.voiceURI}>{v.name} ({v.lang})</option>)}</select><button className="test-voice" onClick={() => speak("Привет! Это проверка озвучки Изи Чат.")}><Volume2 size={16}/> Проверить озвучку</button><SettingToggle label="Читать сообщения только с донатами" checked={false} onChange={() => notify("Фильтр добавлен в план настроек")}/></>}
          {settingsPage === "announcements" && <><SettingToggle label="Автоматический анонс начала эфира" checked={true} onChange={() => notify("Настройка анонсов")}/><SettingToggle label="Telegram" checked={false} onChange={() => notify("Нужен токен Telegram-бота")}/><SettingToggle label="Discord" checked={false} onChange={() => notify("Нужен Discord webhook")}/><SettingToggle label="ВКонтакте" checked={false} onChange={() => notify("Нужен токен VK")}/></>}
          {settingsPage === "bots" && <><p>Подключение Telegram-бота. Токен хранится в защищённом хранилище Windows в desktop-версии.</p><label className="select-label">Токен Telegram-бота</label><div className="token-input-row"><input className="detail-input" type={telegramTokenVisible ? "text" : "password"} value={telegramToken} onChange={e=>setTelegramToken(e.target.value)} placeholder="123456:ABC-..."/><button className="token-eye" onClick={()=>setTelegramTokenVisible(v=>!v)}><Eye size={16}/></button></div><label className="select-label">Chat ID для тестового сообщения</label><input className="detail-input" value={telegramChatId} onChange={e=>setTelegramChatId(e.target.value)} placeholder="Например, -1001234567890"/><button className="test-voice" onClick={async()=>{if(!telegramToken.trim()||!telegramChatId.trim()){notify("Укажи токен и Chat ID");return;} const result=await window.iziChat?.saveTelegramConfig(telegramToken.trim(),telegramChatId.trim()); if(result?.ok) notify("Настройки Telegram сохранены защищённо"); else notify(result?.error || "Для сохранения нужен desktop-клиент");}}><Shield size={16}/> Сохранить токен</button><button className="test-voice" onClick={async()=>{const result=await window.iziChat?.testTelegram(telegramToken.trim(),telegramChatId.trim());notify(result?.ok ? "Тестовое сообщение отправлено" : result?.error || "Тест доступен в desktop-клиенте");}}><Send size={16}/> Проверить бота</button><label className="select-label">Название бота</label><input className="detail-input" value={botName} onChange={e=>setBotName(e.target.value)} placeholder="Например, Изи-бот"/><button className="test-voice" onClick={()=>{if(!botName.trim())return;setBots(old=>[...old,botName.trim()]);setBotName("");notify("Бот добавлен");}}><Plus size={16}/> Добавить бота</button>{bots.map((b,i)=><div className="bot-row" key={`${b}-${i}`}><Bot size={16}/><span>{b}</span><button onClick={()=>setBots(old=>old.filter((_,n)=>n!==i))}>Удалить</button></div>)}<label className="select-label">Шаблон анонса / рассылки</label><textarea className="detail-textarea" value={announcementTemplate} onChange={e=>setAnnouncementTemplate(e.target.value)}/><small className="feature-note">Переменные шаблона: {'{channel}'}, {'{url}'}, {'{time}'}.</small></>}
          {settingsPage === "donationalerts" && <><p>Настройка источника донатов DonationAlerts.</p><label className="select-label">Ссылка на страницу или виджет DonationAlerts</label><input className="detail-input" value={donationAlertsUrl} onChange={e=>setDonationAlertsUrl(e.target.value)} placeholder="https://www.donationalerts.com/..."/><button className="test-voice" onClick={()=>{if(donationAlertsUrl.startsWith("https://")) window.open(donationAlertsUrl,"_blank"); else notify("Добавь HTTPS-ссылку DonationAlerts");}}><Link2 size={16}/> Открыть DonationAlerts</button><small className="feature-note">Получение событий донатов в реальном времени требует отдельной OAuth/API и WebSocket-настройки. Ссылка сохраняется локально.</small><label className="select-label">Валюта отображения</label><select className="detail-select" value={currency} onChange={e=>setCurrency(e.target.value)}><option value="RUB">RUB — ₽</option><option value="USD">USD — $</option><option value="EUR">EUR — €</option><option value="GBP">GBP — £</option><option value="UAH">UAH — ₴</option><option value="KZT">KZT — ₸</option><option value="TRY">TRY — ₺</option></select></>}
          {settingsPage === "chatwidget" && <><SettingToggle label="Показывать виджет чата" checked={true} onChange={() => notify("Настройка виджета")}/><SettingToggle label="Показывать платформы" checked={true} onChange={() => notify("Настройка виджета")}/><SettingToggle label="Прозрачный фон" checked={false} onChange={() => notify("Настройка виджета")}/></>}
          {settingsPage === "dock" && <><SettingToggle label="Компактная док-панель" checked={true} onChange={() => notify("Настройка панели")}/><SettingToggle label="Закрепить панель" checked={alwaysOnTop} onChange={(v) => { setAlwaysOnTop(v); window.iziChat?.setAlwaysOnTop(v); }}/></>}
          {settingsPage === "donations" && <><div className="setting-number"><b>{donations} {currencySymbol[currency] || currency}</b><span>Тестовая сумма донатов за эфир</span></div><button className="test-voice" onClick={() => setDonations(d => d + 100)}>+ Добавить тестовый донат 100 ₽</button><SettingToggle label="Звуковые уведомления о донате" checked={sound} onChange={setSound}/></>}
          {settingsPage === "fundraising" && <><div className="setting-number"><b>{donations} {currencySymbol[currency] || currency}</b><span>Собрано за текущую сессию (демо)</span></div><SettingToggle label="Показывать статистику в меню" checked={true} onChange={() => notify("Настройка статистики")}/><SettingToggle label="Показывать прогресс сбора" checked={true} onChange={() => notify("Настройка статистики")}/></>}
          {settingsPage === "online" && <><SettingToggle label="Показывать количество зрителей" checked={true} onChange={() => notify("Настройка онлайна")}/><SettingToggle label="Обновлять автоматически" checked={true} onChange={() => notify("Настройка онлайна")}/></>}
          {settingsPage === "appearance" && <><SettingToggle label="Тёмная тема" checked={true} onChange={() => notify("Тёмная тема включена")}/><SettingToggle label="Компактный интерфейс" checked={true} onChange={() => notify("Компактный режим")}/><SettingToggle label="Показывать приветствие" checked={true} onChange={() => notify("Настройка внешнего вида")}/></>}
          {settingsPage === "language" && <><label className="select-label">Язык интерфейса</label><select className="detail-select"><option>Русский</option><option>English</option></select><label className="select-label">Валюта донатов</label><select className="detail-select" value={currency} onChange={e => setCurrency(e.target.value)}><option value="RUB">RUB — ₽</option><option value="EUR">EUR — €</option><option value="USD">USD — $</option><option value="GBP">GBP — £</option><option value="UAH">UAH — ₴</option><option value="KZT">KZT — ₸</option><option value="TRY">TRY — ₺</option></select></>}
          {settingsPage === "sound" && <><SettingToggle label="Звуки интерфейса" checked={sound} onChange={setSound}/><SettingToggle label="Звуки донатов" checked={sound} onChange={setSound}/><SettingToggle label="Звук новых сообщений" checked={sound} onChange={setSound}/></>}
          {settingsPage === "game" && <><SettingToggle label="Игровой режим" checked={alwaysOnTop} onChange={(v) => { setAlwaysOnTop(v); window.iziChat?.setAlwaysOnTop(v); }}/><SettingToggle label="Скрывать лишние элементы" checked={false} onChange={() => notify("Игровой режим")}/></>}
          {settingsPage === "hotkeys" && <div className="hotkey-list"><div><span>Очистить чат</span><kbd>Ctrl + L</kbd></div><div><span>Открыть настройки</span><kbd>Ctrl + ,</kbd></div><div><span>Фокус на сообщении</span><kbd>Ctrl + Enter</kbd></div></div>}
          {settingsPage === "help" && <p className="help-copy">Изи Чат — компактная панель управления чатом. Часть функций сейчас работает в демонстрационном режиме. Реальные подключения требуют настройки API платформ.</p>}
        </div>}
      </section>}
    </main>
    {toast && <div className="toast"><Check size={15}/>{toast}</div>}
  </div>;
}

function SettingToggle({ label, checked, onChange }: { label: string; checked: boolean; onChange: (v: boolean) => void }) {
  return <div className="setting-toggle-row"><span>{label}</span><button className={`switch ${checked ? "checked" : ""}`} onClick={() => onChange(!checked)} aria-label={label}><i/></button></div>;
}
export default App;
