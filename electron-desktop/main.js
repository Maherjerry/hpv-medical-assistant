const { app, BrowserWindow, Menu, shell, dialog } = require('electron');
const path = require('path');
const { spawn } = require('child_process');
const fs = require('fs');

// Keep a global reference of the window object
let mainWindow;
let streamlitProcess;

// Configuration
const STREAMLIT_PORT = 8501;
const STREAMLIT_HOST = 'localhost';
const APP_TITLE = 'HPV Medical Assistant - MRC Gambia';

function createWindow() {
  // Create the browser window
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    minWidth: 800,
    minHeight: 600,
    icon: path.join(__dirname, 'assets', 'icon.png'),
    title: APP_TITLE,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      enableRemoteModule: false,
      preload: path.join(__dirname, 'preload.js')
    },
    show: false, // Don't show until ready
    titleBarStyle: 'default'
  });

  // Set application menu
  createMenu();

  // Start Streamlit process
  startStreamlitServer();

  // Show window when ready
  mainWindow.once('ready-to-show', () => {
    mainWindow.show();
    
    // Focus on the window
    if (process.platform === 'darwin') {
      app.dock.show();
    }
  });

  // Handle window closed
  mainWindow.on('closed', () => {
    mainWindow = null;
  });

  // Handle external links
  mainWindow.webContents.setWindowOpenHandler(({ url }) => {
    shell.openExternal(url);
    return { action: 'deny' };
  });
}

function createMenu() {
  const template = [
    {
      label: 'File',
      submenu: [
        {
          label: 'New Conversation',
          accelerator: 'CmdOrCtrl+N',
          click: () => {
            if (mainWindow) {
              mainWindow.reload();
            }
          }
        },
        { type: 'separator' },
        {
          label: 'Exit',
          accelerator: process.platform === 'darwin' ? 'Cmd+Q' : 'Ctrl+Q',
          click: () => {
            app.quit();
          }
        }
      ]
    },
    {
      label: 'Edit',
      submenu: [
        { role: 'undo' },
        { role: 'redo' },
        { type: 'separator' },
        { role: 'cut' },
        { role: 'copy' },
        { role: 'paste' },
        { role: 'selectall' }
      ]
    },
    {
      label: 'View',
      submenu: [
        { role: 'reload' },
        { role: 'forceReload' },
        { role: 'toggleDevTools' },
        { type: 'separator' },
        { role: 'resetZoom' },
        { role: 'zoomIn' },
        { role: 'zoomOut' },
        { type: 'separator' },
        { role: 'togglefullscreen' }
      ]
    },
    {
      label: 'Help',
      submenu: [
        {
          label: 'About HPV Medical Assistant',
          click: () => {
            dialog.showMessageBox(mainWindow, {
              type: 'info',
              title: 'About HPV Medical Assistant',
              message: 'HPV Medical Assistant v2.0.0',
              detail: 'Professional medical information system for HPV-related queries.\n\nDeveloped at MRC Unit The Gambia at LSHTM\n\nFeatures:\n- Semantic search with OpenAI embeddings (95% accuracy)\n- Dual citation format (PDF + Original Source)\n- 11 peer-reviewed research papers\n\nBuilt with Streamlit and Electron.\n\nFor educational purposes only. Always consult healthcare professionals for medical advice.'
            });
          }
        },
        {
          label: 'Medical Disclaimer',
          click: () => {
            dialog.showMessageBox(mainWindow, {
              type: 'info',
              title: 'Medical Disclaimer',
              message: 'Medical Information Notice',
              detail: 'This application provides information for educational purposes only. It is not intended to replace professional medical advice, diagnosis, or treatment. Always consult qualified healthcare professionals for medical concerns.'
            });
          }
        }
      ]
    }
  ];

  // macOS specific menu adjustments
  if (process.platform === 'darwin') {
    template.unshift({
      label: app.getName(),
      submenu: [
        { role: 'about' },
        { type: 'separator' },
        { role: 'services' },
        { type: 'separator' },
        { role: 'hide' },
        { role: 'hideothers' },
        { role: 'unhide' },
        { type: 'separator' },
        { role: 'quit' }
      ]
    });
  }

  const menu = Menu.buildFromTemplate(template);
  Menu.setApplicationMenu(menu);
}

function startStreamlitServer() {
  // Path to the Streamlit app
  const streamlitAppPath = path.join(__dirname, '..', 'document-chat-rag', 'hpv_medical_assistant.py');
  
  // Check if the Streamlit app exists
  if (!fs.existsSync(streamlitAppPath)) {
    dialog.showErrorBox(
      'Streamlit App Not Found',
      `Could not find the HPV Medical Assistant app at:\n${streamlitAppPath}\n\nPlease ensure the application files are in the correct location.`
    );
    return;
  }

  // Set environment variables
  const env = {
    ...process.env,
    OPENAI_API_KEY: process.env.OPENAI_API_KEY || ''
  };

  // Start Streamlit process
  streamlitProcess = spawn('streamlit', ['run', streamlitAppPath, '--server.port', STREAMLIT_PORT.toString(), '--server.address', STREAMLIT_HOST], {
    env: env,
    cwd: path.dirname(streamlitAppPath)
  });

  streamlitProcess.stdout.on('data', (data) => {
    console.log(`Streamlit: ${data}`);
  });

  streamlitProcess.stderr.on('data', (data) => {
    console.error(`Streamlit Error: ${data}`);
  });

  streamlitProcess.on('close', (code) => {
    console.log(`Streamlit process exited with code ${code}`);
    if (code !== 0 && mainWindow) {
      dialog.showErrorBox(
        'Streamlit Error',
        `The HPV Medical Assistant server stopped unexpectedly (exit code: ${code}).\n\nPlease check your Python environment and try again.`
      );
    }
  });

  // Wait for Streamlit to start, then load the URL
  setTimeout(() => {
    if (mainWindow) {
      const url = `http://${STREAMLIT_HOST}:${STREAMLIT_PORT}`;
      mainWindow.loadURL(url);
      
      // Handle navigation errors
      mainWindow.webContents.on('did-fail-load', (event, errorCode, errorDescription, validatedURL) => {
        if (errorCode === -2) { // ERR_FAILED
          setTimeout(() => {
            if (mainWindow) {
              mainWindow.loadURL(url);
            }
          }, 2000);
        }
      });
    }
  }, 3000);
}

// App event handlers
app.whenReady().then(() => {
  createWindow();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});

app.on('window-all-closed', () => {
  // Kill Streamlit process
  if (streamlitProcess) {
    streamlitProcess.kill();
  }
  
  // On macOS, keep app running even when all windows are closed
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('before-quit', () => {
  // Kill Streamlit process before quitting
  if (streamlitProcess) {
    streamlitProcess.kill();
  }
});

// Security: Prevent new window creation
app.on('web-contents-created', (event, contents) => {
  contents.on('new-window', (navigationEvent, navigationURL) => {
    navigationEvent.preventDefault();
    shell.openExternal(navigationURL);
  });
});
