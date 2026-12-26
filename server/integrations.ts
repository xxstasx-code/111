export type Integration = {
  id: "telegram" | "discord" | "vk";
  name: string;
  capabilities: string[];
  isConfigured: () => boolean;
  sendAnnouncement: (text: string) => Promise<void>;
};
const env = (key: string) => Boolean(process.env[key]);
export const adapters: Integration[] = [
  {
    id: "telegram", name: "Telegram", capabilities: ["announcement"],
    isConfigured: () => env("TELEGRAM_BOT_TOKEN") && env("TELEGRAM_CHAT_ID"),
    sendAnnouncement: async (text) => {
      const token = process.env.TELEGRAM_BOT_TOKEN!, chat = process.env.TELEGRAM_CHAT_ID!;
      const r = await fetch(`https://api.telegram.org/bot${token}/sendMessage`, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ chat_id: chat, text }) });
      if (!r.ok) throw new Error(`Telegram API: ${r.status}`);
    }
  },
  {
    id: "discord", name: "Discord", capabilities: ["announcement"],
    isConfigured: () => env("DISCORD_WEBHOOK_URL"),
    sendAnnouncement: async (text) => {
      const r = await fetch(process.env.DISCORD_WEBHOOK_URL!, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ content: text }) });
      if (!r.ok) throw new Error(`Discord webhook: ${r.status}`);
    }
  },
  {
    id: "vk", name: "ВКонтакте", capabilities: ["announcement"],
    isConfigured: () => env("VK_ACCESS_TOKEN") && env("VK_GROUP_ID"),
    sendAnnouncement: async (text) => {
      const params = new URLSearchParams({ access_token: process.env.VK_ACCESS_TOKEN!, owner_id: `-${process.env.VK_GROUP_ID!}`, from_group: "1", message: text, v: "5.199" });
      const r = await fetch(`https://api.vk.com/method/wall.post?${params}`);
      const data = await r.json() as { error?: { error_msg: string } };
      if (!r.ok || data.error) throw new Error(data.error?.error_msg ?? `VK API: ${r.status}`);
    }
  }
];
