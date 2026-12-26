const { contextBridge, ipcRenderer } = require("electron");
contextBridge.exposeInMainWorld("iziChat", {
  minimize: () => ipcRenderer.send("izi-chat:minimize"),
  maximize: () => ipcRenderer.send("izi-chat:maximize"),
  close: () => ipcRenderer.send("izi-chat:close")
});
