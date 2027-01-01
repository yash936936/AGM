import { useEffect, useState } from "react";
import { request } from "./api";

type AgentApp = { id: string; name: string; found: boolean; connected: boolean };

export default function SetupPanel({ baseUrl, apiKey }: { baseUrl: string; apiKey: string }) {
  const [apps, setApps] = useState<AgentApp[]>([]);
  const [message, setMessage] = useState("");

  const load = () => request<AgentApp[]>(baseUrl, apiKey, "/v1/setup/apps").then(setApps,
    () => setMessage("One-click setup works in the installed AGM app. Otherwise, use Sessions to copy a configuration."));
  useEffect(() => { if (apiKey) void load(); }, [baseUrl, apiKey]);

  const connect = (app: AgentApp) => {
    setMessage(`Connecting ${app.name}…`);
    void request<{ path: string }>(baseUrl, apiKey, `/v1/setup/apps/${app.id}/connect`, { method: "POST" }).then(
      result => { setMessage(`Done. Quit ${app.name} completely and open it again. Updated: ${result.path}`); void load(); },
      (error: Error) => setMessage(error.message));
  };

  return <div className="module-stack">
    {!apiKey && <p>Open AGM from its desktop icon to sign in automatically.</p>}
    {apps.map(app => <div className="token-card setup-row" key={app.id}>
      <div><strong>{app.name}</strong><p>{app.connected ? "Connected" : app.found ? "Ready to connect" : "Not detected on this computer"}</p></div>
      <button className="primary-button" onClick={() => connect(app)}>{app.connected ? "Reconnect" : "Connect"}</button>
    </div>)}
    <p role="status">{message}</p>
    <div className="token-card">
      <strong>Claude website and ChatGPT website</strong>
      <p>Not available yet. Web apps can only reach a server on the public internet, and AGM stays on this computer until its security review passes.</p>
    </div>
  </div>;
}
