import "dotenv/config";
import express from "express";
import cors from "cors";
import { createServer } from "node:http";
import { Server } from "socket.io";
import { z } from "zod";
import { adapters } from "./integrations";
import { initObs } from "./obs";
const app = express();
app.use(cors({ origin: process.env.WEB_ORIGIN?.split(",") ?? true }));
app.use(express.json());
const httpServer = createServer(app);
const io = new Server(httpServer, { cors: { origin: process.env.WEB_ORIGIN?.split(",") ?? "*" } });
app.get("/health", (_req, res) => res.json({ ok: true, app: "StreamHub API", version: "0.1.0" }));
app.get("/api/integrations", (_req, res) => res.json(adapters.map(a => ({ id: a.id, name: a.name, capabilities: a.capabilities, configured: a.isConfigured() }))));
const announceSchema = z.object({ platform: z.enum(["telegram", "discord", "vk"]), text: z.string().min(1).max(4000) });
app.post("/api/notifications/test", async (req, res) => {
  const parsed = announceSchema.safeParse(req.body);
  if (!parsed.success) return res.status(400).json({ error: parsed.error.flatten() });
  const adapter = adapters.find(a => a.id === parsed.data.platform);
  if (!adapter) return res.status(404).json({ error: "Unsupported platform" });
  if (!adapter.isConfigured()) return res.status(409).json({ error: `${adapter.name} is not configured. Add credentials to server environment.` });
  try { await adapter.sendAnnouncement(parsed.data.text); res.json({ ok: true }); }
  catch (e) { res.status(502).json({ error: e instanceof Error ? e.message : "Delivery failed" }); }
});
const obs = initObs(io);
app.get("/api/obs/status", (_req, res) => res.json(obs.getStatus()));
io.on("connection", socket => {
  socket.emit("system", { message: "Connected to StreamHub local gateway" });
  socket.emit("obs-status", obs.getStatus());
});
const port = Number(process.env.PORT ?? 8787);
httpServer.listen(port, () => console.log(`StreamHub API listening on http://localhost:${port}`));
