# hAI.NanoBot 🐈‍⬛🤖

[![Status](https://img.shields.io/badge/status-active-brightgreen?style=for-the-badge)](https://github.com/jbkunama1/hAI.NanoBot)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://github.com/jbkunama1/hAI.NanoBot)
[![Portainer](https://img.shields.io/badge/Portainer-Stack-13BEF9?style=for-the-badge&logo=portainer&logoColor=white)](https://www.portainer.io)
[![GHCR](https://img.shields.io/badge/GHCR-hai.nanobot-2088FF?style=for-the-badge&logo=github&logoColor=white)](https://github.com/jbkunama1/hAI.NanoBot/pkgs/container/hai.nanobot)
[![Nanobot](https://img.shields.io/badge/Nanobot-HKUDS-FF6F00?style=for-the-badge&logo=python&logoColor=white)](https://github.com/HKUDS/nanobot)
[![MCP](https://img.shields.io/badge/MCP-Tools-8A2BE2?style=for-the-badge)](https://modelcontextprotocol.io)
[![Telegram](https://img.shields.io/badge/Telegram-Bot-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://core.telegram.org/bots/api)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)

[![Build & Push](https://github.com/jbkunama1/hAI.NanoBot/actions/workflows/build.yml/badge.svg)](https://github.com/jbkunama1/hAI.NanoBot/actions/workflows/build.yml)

> **Schlanker Agent im Claw-Stil: ein Container, CLI, Telegram und MCP.**  
> Self-hosted · Docker · Portainer · BYOK · MCP

---

## ✨ Features

- 🤖 **Nanobot** (HKUDS) als dauerhaft laufender Agent, ein einziger Container
- 💻 **CLI-Chat** per `docker exec`, ohne Web-Frontend
- 📱 **Telegram** als Kanal, nur für erlaubte IDs
- 🧰 **MCP-Tools** über `MCP_SERVERS_JSON` (z. B. hAI.MCP)
- 🔑 **BYOK**: jeder OpenAI-kompatible Anbieter (OpenAI, OpenRouter, Ollama …)
- 🔐 **Secrets als Platzhalter**: `config.json` enthält nur `${VAR}`, keine Klartext-Keys
- 🌐 **Netz** `highfishNetwork`, persistentes Volume `nanobot-data`
- 🐳 **GHCR-Image** per GitHub Actions, wöchentlicher Rebuild gegen Upstream
- 🪟 WebUI optional (`NANOBOT_WEBUI=true`), standardmäßig aus

---

## 🧩 Architektur

```mermaid
flowchart LR
    U["👤 Du"] -->|"docker exec / CLI"| N["🤖 Nanobot Gateway"]
    U -->|"Telegram"| N
    N -->|"Chat Completions"| L["🧠 LLM-Anbieter (BYOK)"]
    N -->|"Tool-Calls"| M["🧰 MCP-Server (z. B. hAI.MCP)"]
    N --- V[("💾 Volume nanobot-data")]
```

---

## 🚀 Schnellstart (Portainer)

1. Netzwerk anlegen (falls nicht vorhanden): `docker network create highfishNetwork`
2. **Portainer** → **Stacks** → **Add stack** → Name `nanobot`
3. **Repository** wählen:

   ```text
   https://github.com/jbkunama1/hAI.NanoBot.git
   ```

4. Branch `main`, Compose-Datei `docker-compose.yml`
5. **Environment variables** setzen (mindestens `LLM_BASE_URL`, `LLM_API_KEY`, `NANOBOT_MODEL`)
6. **Deploy the stack**

> 💡 Das GHCR-Paket ist nach dem ersten Build standardmäßig privat. Stelle es unter *Package settings* auf **public** oder hinterlege GHCR-Zugangsdaten in Portainer.

---

## 💻 CLI-Nutzung

```bash
# Interaktiver Chat (TUI)
docker exec -it -u nanobot nanobot nanobot

# Einzelauftrag
docker exec -it -u nanobot nanobot nanobot agent -m "Hallo!"

# Status und Kanäle
docker exec -it -u nanobot nanobot nanobot status
docker exec -it -u nanobot nanobot nanobot channels status

# Logs
docker logs -f nanobot
```

Komfortabel als Alias:

```bash
alias nb='docker exec -it -u nanobot nanobot nanobot'
nb agent -m "Hallo!"
```

`-u nanobot` ist wichtig, damit keine root-eigenen Dateien im Volume entstehen.

---

## 📱 Telegram einrichten

1. Bei [@BotFather](https://t.me/BotFather) einen Bot erstellen und das Token kopieren.
2. `TELEGRAM_BOT_TOKEN` in Portainer setzen.
3. Eigene numerische Telegram-ID in `TELEGRAM_ALLOWED_USERS` eintragen (mehrere mit Komma).
4. Stack aktualisieren. Ohne `TELEGRAM_ALLOWED_USERS` verlangt Nanobot ein Pairing, das du per CLI bestätigst: `nb agent -m "/pairing approve CODE"`.

---

## ⚙️ Environment-Variablen

### Pflicht

| Variable | Beispiel |
|---|---|
| `LLM_BASE_URL` | `https://openrouter.ai/api/v1` |
| `LLM_API_KEY` | API-Key des Anbieters |
| `NANOBOT_MODEL` | Modellname deines Anbieters |

### Optional

| Variable | Standard | Beschreibung |
|---|---|---|
| `NANOBOT_PROVIDER` | `custom` | Provider-Schlüssel in der Nanobot-Config |
| `AGENT_MAX_STEPS` | `10` | Maximale Tool-Runden pro Anfrage |
| `NANOBOT_RESTRICT_WORKSPACE` | `true` | Dateizugriff auf den Workspace beschränken |
| `TELEGRAM_BOT_TOKEN` | leer | Token von @BotFather |
| `TELEGRAM_ALLOWED_USERS` | leer | Erlaubte IDs, kommagetrennt |
| `NANOBOT_WEBUI` | `false` | WebUI aktivieren |
| `NANOBOT_WEB_TOKEN` | leer | Passwort der WebUI (Pflicht bei `NANOBOT_WEBUI=true`) |
| `WEBUI_PORT` | `8765` | Lokaler Host-Port der WebUI |
| `MCP_SERVERS_JSON` | `{}` | MCP-Server als JSON-Objekt |
| `HAI_MCP_TOKEN` | leer | Token für `${HAI_MCP_TOKEN}` in Headern |
| `TZ` | `Europe/Berlin` | Zeitzone |

---

## 🧰 MCP-Konfiguration

Echte URLs und Tokens gehören **nur** in die Portainer-Environment, nie ins Repository.

```text
MCP_SERVERS_JSON={"hai":{"url":"https://mcp.example.com/mcp","headers":{"Authorization":"Bearer ${HAI_MCP_TOKEN}"}}}
```

Stdio-Server funktionieren im selben Format (`command`, `args`, `env`).

---

## 🔐 Sicherheit

- 🔑 Keine Keys, Tokens oder MCP-URLs ins Repository committen.
- 👤 `TELEGRAM_ALLOWED_USERS` immer setzen.
- 🧱 Container läuft mit `cap_drop: ALL`, `no-new-privileges` und 1 GB RAM-Limit.
- 📁 `NANOBOT_RESTRICT_WORKSPACE=true` begrenzt Dateizugriffe des Agenten.
- 🌐 Die WebUI ist nur an `127.0.0.1` gebunden. Für Fernzugriff nimm einen SSH-Tunnel.
- ⚠️ Stdio-MCP-Server laufen außerhalb dieser Beschränkung. Nutze nur vertrauenswürdige.

---

## 🛠️ Troubleshooting

```bash
docker logs nanobot
docker exec -it -u nanobot nanobot nanobot status
```

| Symptom | Ursache / Lösung |
|---|---|
| Deploy bricht mit „LLM_API_KEY setzen“ ab | Variable in Portainer ergänzen |
| Image-Pull-Fehler | GHCR-Workflow und Paket-Sichtbarkeit prüfen |
| „No API key configured“ | `LLM_API_KEY` und `NANOBOT_PROVIDER` prüfen |
| Telegram antwortet nicht | Token, `TELEGRAM_ALLOWED_USERS`, dann `nb channels status` |
| Telegram-Konflikt (409) | Es pollt nur eine Instanz pro Bot-Token |
| WebUI startet nicht | `NANOBOT_WEB_TOKEN` setzen, Logs lesen |
| Permission denied im Volume | CLI immer mit `-u nanobot` aufrufen |

---

## 🔄 Build und Updates

Der Workflow `.github/workflows/build.yml` baut bei jedem Push auf `main`, bei `v*`-Tags und wöchentlich (Montag 04:00 UTC) ein Image und pusht es nach `ghcr.io/jbkunama1/hai.nanobot`. Dabei wird der Upstream-Stand von [HKUDS/nanobot](https://github.com/HKUDS/nanobot) geklont (`NANOBOT_REF`, Standard `main`) und mit dem Kanal `telegram` gebaut. Zum Aktualisieren: Stack in Portainer neu deployen und Images neu ziehen.

---

## 📜 Lizenz

MIT, siehe [LICENSE](LICENSE). Nanobot selbst steht unter der Lizenz des Upstream-Projekts.

---

*Built with ❤️ in Karlsruhe*
