/// <reference types="vite/client" />
interface Window { iziChat?: { minimize: () => void; maximize: () => void; close: () => void; setAlwaysOnTop: (value: boolean) => void; saveTelegramConfig: (token: string, chatId: string) => Promise<{ok:boolean;error?:string}>; testTelegram: (token: string, chatId: string) => Promise<{ok:boolean;error?:string}> } }
