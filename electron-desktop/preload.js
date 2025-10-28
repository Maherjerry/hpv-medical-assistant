// Preload script for HPV Medical Assistant Electron app
// This script runs in a secure context with limited Node.js access

const { contextBridge, ipcRenderer } = require('electron');

// Expose safe APIs to the renderer process
contextBridge.exposeInMainWorld('electronAPI', {
  // App information
  getAppVersion: () => process.env.npm_package_version || '1.0.0',
  getAppName: () => 'HPV Medical Assistant',
  
  // Platform information
  getPlatform: () => process.platform,
  
  // Security: Only expose safe methods
  isElectron: true
});

// Log that preload script loaded successfully
console.log('HPV Medical Assistant - Preload script loaded');
