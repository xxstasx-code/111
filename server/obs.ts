import { createHash } from "node:crypto";
import WebSocket from "ws";
import type { Server } from "socket.io";
import { adapters } from "./integrations";

type ObsState = {
  connected: boolean;
  streaming: boolean;
  recording: boolean;
  replayBuffer: boolean;
  lastError: string | null;
  lastEventAt: string | null;
};

const state: ObsState = {
  connected: false, streaming: false, recording: false,
  replayBuffer: false, lastError: null, lastEventAt: null
};

let socket: WebSocket | null = null;
let reconnectTimer: NodeJS.Timeout | null = null;
let requestId = 0;
const pending = new Map<string, (data: any) => void>();

function sha256Base64(value: string) {
  return createHash("sha256").update(value).digest("base64");
}
function obsAuthentication(password: string, salt: string, challenge: string) {
  const secret = sha256Base64(password + salt);
  return sha256Base64(secret + challenge);
}
function publish(io: Server) {
  io.emit("obs-status", { ...state });
}
function request(ws: WebSocket, requestType: string, requestData: Record<string, unknown> = {}) {
  const id = String(++requestId);
  ws.send(JSON.stringify({ op: 6, d: { requestType, requestId: id, requestData } }));
  return new Promise<any>(resolve => {
    pending.set(id, resolve);
    setTimeout(() => {
      if (pending.has(id)) { pending.delete(id); resolve(null); }
    }, 5000);
  });
}
async function announceStreamStart() {
  const text = process.env.STREAM_ANNOUNCE_TEXT || "🔴 Мы в эфире! Заходи на трансляцию: {stream_url}";
  const enabled = (process.env.STREAM_ANNOUNCE_PLATFORMS || "telegram,discord,vk")
    .split(",").map(x => x.trim().toLowerCase());
  const message = text
    .replaceAll("{stream_url}", process.env.STREAM_URL || "")
    .replaceAll("{title}", process.env.STREAM_TITLE || "Прямой эфир");
  for (const adapter of adapters) {
    if (enabled.includes(adapter.id) && adapter.isConfigured()) {
      try { await adapter.sendAnnouncement(message); }
      catch (error) { console.error(`[OBS] ${adapter.name} announcement failed:`, error); }
    }
  }
}
function handleStreamState(io: Server, outputActive: boolean) {
  const changed = state.streaming !== outputActive;
  state.streaming = outputActive;
  state.lastEventAt = new Date().toISOString();
  publish(io);
  if (changed && outputActive) void announceStreamStart();
}

export function initObs(io: Server) {
  const host = process.env.OBS_HOST || "127.0.0.1";
  const port = process.env.OBS_PORT || "4455";
  const password = process.env.OBS_WEBSOCKET_PASSWORD || "";
  const url = `ws://${host}:${port}`;

  const connect = () => {
    if (socket && (socket.readyState === WebSocket.OPEN || socket.readyState === WebSocket.CONNECTING)) return;
    socket = new WebSocket(url);

    socket.on("open", () => {
      state.lastError = null;
      publish(io);
    });

    socket.on("message", async raw => {
      let packet: any;
      try { packet = JSON.parse(raw.toString()); } catch { return; }

      // OBS WebSocket protocol v5: Hello -> Identify -> Identified.
      if (packet.op === 0) {
        const auth = packet.d?.authentication;
        const identifyData: Record<string, unknown> = {
          rpcVersion: 1,
          eventSubscriptions: 64 // Outputs event group includes stream/record state changes.
        };
        if (auth && password) {
          identifyData.authentication = obsAuthentication(password, auth.salt, auth.challenge);
        }
        socket?.send(JSON.stringify({ op: 1, d: identifyData }));
        return;
      }

      if (packet.op === 2) {
        state.connected = true;
        state.lastError = null;
        publish(io);
        const ws = socket;
        if (ws?.readyState === WebSocket.OPEN) {
          const result = await request(ws, "GetStreamStatus");
          if (result?.requestStatus?.result && typeof result.responseData?.outputActive === "boolean") {
            state.streaming = result.responseData.outputActive;
            publish(io);
          }
          const rec = await request(ws, "GetRecordStatus");
          if (rec?.requestStatus?.result) state.recording = Boolean(rec.responseData?.outputActive);
          publish(io);
        }
        return;
      }

      if (packet.op === 5 && packet.d?.eventType === "StreamStateChanged") {
        const outputState = packet.d.eventData?.outputState;
        handleStreamState(io, outputState === "OBS_WEBSOCKET_OUTPUT_STARTED");
        return;
      }

      if (packet.op === 5 && packet.d?.eventType === "RecordStateChanged") {
        state.recording = packet.d.eventData?.outputState === "OBS_WEBSOCKET_OUTPUT_STARTED";
        state.lastEventAt = new Date().toISOString();
        publish(io);
        return;
      }

      if (packet.op === 7) {
        const resolve = pending.get(String(packet.d?.requestId));
        if (resolve) {
          pending.delete(String(packet.d.requestId));
          resolve(packet.d);
        }
      }
    });

    socket.on("error", err => {
      state.lastError = err.message;
      publish(io);
    });

    socket.on("close", () => {
      state.connected = false;
      state.streaming = false;
      state.recording = false;
      publish(io);
      if (reconnectTimer) clearTimeout(reconnectTimer);
      reconnectTimer = setTimeout(connect, 5000);
    });
  };

  if (process.env.OBS_AUTO_CONNECT === "false") {
    state.lastError = "OBS auto-connect disabled by configuration";
  } else {
    connect();
  }
  publish(io);

  return {
    getStatus: () => ({ ...state }),
    disconnect: () => {
      if (reconnectTimer) clearTimeout(reconnectTimer);
      reconnectTimer = null;
      socket?.close();
      socket = null;
    }
  };
}
