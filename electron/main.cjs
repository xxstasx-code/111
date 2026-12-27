const { app, BrowserWindow, ipcMain, safeStorage } = require("electron");
const path = require("node:path");
const fs = require("node:fs");
const { spawn } = require("node:child_process");

let apiProcess;
const credentialFile = () => path.join(app.getPath("userData"), "credentials.enc");
function readCredentials() {
  try { if (!safeStorage.isEncryptionAvailable()) return {}; const raw = fs.readFileSync(credentialFile()); return JSON.parse(safeStorage.decryptString(raw)); } catch { return {}; }
}
function writeCredentials(data) {
  if (!safeStorage.isEncryptionAvailable()) throw new Error("Windows secure storage is unavailable");
  fs.writeFileSync(credentialFile(), safeStorage.encryptString(JSON.stringify(data)));
}

function startBundledApi() {
  if (!app.isPackaged) return;
  if (apiProcess && !apiProcess.killed) apiProcess.kill();
  const userData = app.getPath("userData");
  const envFile = path.join(userData, ".env");
  if (!fs.existsSync(envFile)) {
    const example = path.join(process.resourcesPath, ".env.example");
    if (fs.existsSync(example)) fs.copyFileSync(example, envFile);
  }
  const serverFile = path.join(process.resourcesPath, "app.asar.unpacked", "dist-server", "index.cjs");
  apiProcess = spawn(process.execPath, [serverFile], {
    cwd: userData,
    windowsHide: true,
    stdio: "ignore",
    env: {
      ...process.env,
      ...readCredentials(),
      ELECTRON_RUN_AS_NODE: "1",
      DOTENV_CONFIG_PATH: envFile
    }
  });
  apiProcess.on("error", (error) => console.error("Izi Chat API failed to start:", error));
}

function stopBundledApi() {
  if (apiProcess && !apiProcess.killed) apiProcess.kill();
}

function createWindow() {
  const win = new BrowserWindow({
    width: 356,
    height: 560,
    minWidth: 340,
    minHeight: 560,
    maxWidth: 560,
    backgroundColor: "#111214",
    frame: false,
    title: "Изи Чат",
    autoHideMenuBar: true,
    webPreferences: { contextIsolation: true, nodeIntegration: false, preload: path.join(__dirname, "preload.cjs") }
  });
  if (!app.isPackaged) win.loadURL("http://localhost:5173");
  else win.loadFile(path.join(__dirname, "../dist/index.html"));
}

ipcMain.on("izi-chat:minimize", (event) => BrowserWindow.fromWebContents(event.sender)?.minimize());
ipcMain.on("izi-chat:maximize", (event) => { const win = BrowserWindow.fromWebContents(event.sender); if (win) win.isMaximized() ? win.unmaximize() : win.maximize(); });
ipcMain.on("izi-chat:close", (event) => BrowserWindow.fromWebContents(event.sender)?.close());
ipcMain.on("izi-chat:always-on-top", (event, value) => BrowserWindow.fromWebContents(event.sender)?.setAlwaysOnTop(Boolean(value)));
ipcMain.handle("izi-chat:telegram-save", async (_event, token, chatId) => {
  try { const current = readCredentials(); writeCredentials({ ...current, TELEGRAM_BOT_TOKEN: String(token), TELEGRAM_CHAT_ID: String(chatId) }); startBundledApi(); return { ok: true }; }
  catch (error) { return { ok: false, error: error.message || "Не удалось сохранить токен" }; }
});
ipcMain.handle("izi-chat:telegram-test", async (_event, token, chatId) => {
  try {
    if (!token || !chatId) return { ok: false, error: "Укажи токен и Chat ID" };
    const response = await fetch(`https://api.telegram.org/bot${encodeURIComponent(token)}/sendMessage`, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ chat_id: chatId, text: "✅ Изи Чат: подключение Telegram-бота работает." }) });
    const data = await response.json();
    if (!response.ok || !data.ok) return { ok: false, error: data.description || `Telegram API: ${response.status}` };
    return { ok: true };
  } catch (error) { return { ok: false, error: error.message || "Ошибка соединения с Telegram" }; }
});

app.whenReady().then(() => {
  startBundledApi();
  createWindow();
  app.on("activate", () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});
app.on("before-quit", stopBundledApi);
app.on("window-all-closed", () => {
  if (process.platform !== "darwin") app.quit();
});
