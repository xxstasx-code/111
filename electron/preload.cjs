const { contextBridge, ipcRenderer } = require("electron");
contextBridge.exposeInMainWorld("iziChat", {
  minimize: () => ipcRenderer.send("izi-chat:minimize"),
  maximize: () => ipcRenderer.send("izi-chat:maximize"),
  close: () => ipcRenderer.send("izi-chat:close"),
  setAlwaysOnTop: (value) => ipcRenderer.send("izi-chat:always-on-top", value),
  saveTelegramConfig: (token, chatId) => ipcRenderer.invoke("izi-chat:telegram-save", token, chatId),
  testTelegram: (token, chatId) => ipcRenderer.invoke("izi-chat:telegram-test", token, chatId)
});
