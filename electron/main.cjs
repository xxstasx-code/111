const { app, BrowserWindow, ipcMain } = require("electron");
const path = require("node:path");
const fs = require("node:fs");
const { spawn } = require("node:child_process");

let apiProcess;

function startBundledApi() {
  if (!app.isPackaged) return;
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
