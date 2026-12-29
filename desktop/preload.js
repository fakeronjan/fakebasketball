// Small bridge between the page and the Electron main process.
const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('fbDesktop', {
  quit: () => ipcRenderer.send('fb:quit'),
  onCloseRequested: (cb) => ipcRenderer.on('fb:close-requested', () => cb()),
  onFontStep: (cb) => ipcRenderer.on('fb:font', (_e, step) => cb(step)),
  onSoundToggle: (cb) => ipcRenderer.on('fb:sound-toggle', () => cb()),
  // Saves go to a file in the app's data folder (no size limit), not localStorage (~5 MB cap).
  // Both calls are synchronous so the save is on disk before the app is allowed to close.
  saveGame: (b64) => ipcRenderer.sendSync('fb:save', b64),
  loadGame: () => ipcRenderer.sendSync('fb:load'),
});
