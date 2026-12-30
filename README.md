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
> Self-hosted · Docker · Portainer · BYOK · MCP · 100 % per `.env` steuerbar

---

## ✨ Features

- 🤖 **Nanobot** (HKUDS) als dauerhaft laufender Agent, ein einziger Container
- 🧾 **Alles per `.env`**: Die `config.json` wird beim Start aus den Variablen erzeugt
- 💻 **CLI-Chat** per `docker exec`, ohne Web-Frontend
- 📱 **Telegram** als Kanal, nur für erlaubte IDs
- 🧰 **MCP-Tools** über `MCP_SERVERS_JSON`, im selben Array-Format wie bei OpenClaw
- 🔑 **BYOK**: jeder OpenAI-kompatible Anbieter (OpenAI, OpenRouter, Ollama …)
- 🔐 **Secrets als Platzhalter**: `config.json` enthält nur `${VAR}`, keine Klartext-Keys
- 🎛️ **`NANOBOT_CONFIG_JSON`** für jede Einstellung, die keine eigene Variable hat
- 🌐 **Netz** `highfishNetwork`, persistentes Volume `nanobot-data`
- 🐳 **GHCR-Image** per GitHub Actions, wöchentlicher Rebuild gegen Upstream
- 🪟 WebUI optional (`NANOBOT_WEBUI=true`), standardmäßig aus, Erreichbarkeit per `WEBUI_BIND`

---

## 🧩 Architektur

```mermaid
flowchart LR
    E["🧾 .env / Portainer"] -->|"Start"| C["⚙️ hai-config.py"]
    C -->|"config.json"| N["🤖 Nanobot Gateway"]
    U["👤 Du"] -->|"docker exec / CLI"| N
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
5. **Environment variables** setzen (mindestens `LLM_BASE_URL`, `LLM_API_KEY`, `NANOBOT_MODEL`), Vorlage: [`.env.example`](.env.example)
6. **Deploy the stack**

> 💡 Das GHCR-Paket ist nach dem ersten Build standardmäßig privat. Stelle es unter *Package settings* auf **public** oder hinterlege GHCR-Zugangsdaten in Portainer.

---

## 🧾 Alles über `.env`

Beim Start schreibt `hai-config.py` die `config.json` in dieser Reihenfolge:

1. **Basis** aus den benannten Variablen (LLM, Agent, Telegram, WebUI)
2. **MCP** aus `MCP_SERVERS_JSON` (Array wie bei OpenClaw oder natives Nanobot-Objekt)
3. **`NANOBOT_CONFIG_JSON`** wird zuletzt eingemergt und gewinnt

```text
# Beispiel: Websuche per Zusatz-JSON einschalten
NANOBOT_CONFIG_JSON={"tools":{"web":{"enable":true}}}
```

Mit `NANOBOT_CONFIG_RESET=true` entsteht die Datei bei jedem Start neu, die `.env` ist die einzige Quelle. Änderungen in der WebUI oder durch Nanobot selbst (z. B. OAuth-Anmeldungen) bleiben dann nicht erhalten. Mit `false` (Standard) bleibt die vorhandene Datei bestehen, und die Variablen überschreiben nur ihre eigenen Werte.

Platzhalter wie `{{MEIN_KEY}}` in `NANOBOT_CONFIG_JSON` oder in MCP-Headern funktionieren nur, wenn die Variable im `environment`-Block der `docker-compose.yml` steht. `HAI_MCP_TOKEN` ist dort bereits eingetragen. Nimm die Schreibweise `{{VAR}}` statt `${VAR}`, weil Portainer und Compose `${VAR}` schon vorab ersetzen (oft durch einen leeren Wert).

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

## 🪟 WebUI (optional)

Die WebUI ist standardmäßig aus. Zum Aktivieren in Portainer setzen:

```text
NANOBOT_WEBUI=true
NANOBOT_WEB_TOKEN=<langes Passwort>   # z. B. openssl rand -hex 32
WEBUI_BIND=0.0.0.0                    # nur für Zugriff im LAN
```

Danach erreichst du sie unter `http://<Server-IP>:8765` und meldest dich mit dem Token an. Mit dem Standardwert `WEBUI_BIND=127.0.0.1` ist sie nur auf dem Server selbst erreichbar. Für Fernzugriff nimm dann einen SSH-Tunnel: `ssh -L 8765:localhost:8765 user@server`.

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
| `NANOBOT_EXEC_ENABLE` | leer | Shell-Tool an/aus, leer = Nanobot-Standard |
| `TELEGRAM_BOT_TOKEN` | leer | Token von @BotFather |
| `TELEGRAM_ALLOWED_USERS` | leer | Erlaubte IDs, kommagetrennt |
| `NANOBOT_WEBUI` | `false` | WebUI aktivieren |
| `NANOBOT_WEB_TOKEN` | leer | Passwort der WebUI (Pflicht bei `NANOBOT_WEBUI=true`) |
| `WEBUI_BIND` | `127.0.0.1` | Bind-Adresse der WebUI auf dem Host: `127.0.0.1` nur lokal, `0.0.0.0` im ganzen LAN |
| `WEBUI_PORT` | `8765` | Host-Port der WebUI |
| `MCP_SERVERS_JSON` | `[]` | MCP-Server als Array oder Objekt |
| `HAI_MCP_TOKEN` | leer | Token für `{{HAI_MCP_TOKEN}}` in Headern |
| `NANOBOT_CONFIG_JSON` | leer | Beliebige Einstellung als JSON-Objekt |
| `NANOBOT_CONFIG_RESET` | `false` | `config.json` bei jedem Start neu erzeugen |
| `TZ` | `Europe/Berlin` | Zeitzone |

---

## 🧰 MCP-Konfiguration

Echte URLs und Tokens gehören **nur** in die Portainer-Environment, nie ins Repository.

```text
# Array-Format wie bei OpenClaw
MCP_SERVERS_JSON=[{"name":"hai","transport":"http","url":"https://mcp.example.com/mcp","headers":{"Authorization":"Bearer {{HAI_MCP_TOKEN}}"}}]

# Natives Nanobot-Format
MCP_SERVERS_JSON={"hai":{"url":"https://mcp.example.com/mcp","headers":{"Authorization":"Bearer {{HAI_MCP_TOKEN}}"}}}
```

Im Array-Format werden `name`, `url`, `headers`, `command`, `args`, `env` und `enabled` übernommen. `transport: sse` wird als `type: sse` gesetzt. Die OpenClaw-Allowlist `MCP_TOOL_ALLOW` und die Telegram-Freigabe-Buttons gibt es in Nanobot nicht als Variablen.

---

## 🔐 Sicherheit

- 🔑 Keine Keys, Tokens oder MCP-URLs ins Repository committen.
- 👤 `TELEGRAM_ALLOWED_USERS` immer setzen.
- 🧱 Container läuft mit `cap_drop: ALL`, `no-new-privileges` und 1 GB RAM-Limit.
- 📁 `NANOBOT_RESTRICT_WORKSPACE=true` begrenzt Dateizugriffe des Agenten.
- 🌐 Die WebUI ist standardmäßig nur an `127.0.0.1` gebunden. Mit `WEBUI_BIND=0.0.0.0` ist sie im ganzen LAN erreichbar. Sie ist ein voller Admin-Zugang: nur mit starkem `NANOBOT_WEB_TOKEN` und nie ins Internet weiterleiten.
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
| WebUI startet nicht | `NANOBOT_WEBUI=true` und `NANOBOT_WEB_TOKEN` setzen, Logs lesen |
| WebUI im LAN nicht erreichbar | `WEBUI_BIND=0.0.0.0` setzen und Stack neu deployen, sonst nur SSH-Tunnel |
| MCP-Server fehlt | Logs nach `hai-config:` durchsuchen, JSON prüfen |
| MCP: „Illegal header value b'Bearer '“ | `{{HAI_MCP_TOKEN}}` statt `${HAI_MCP_TOKEN}` verwenden und `HAI_MCP_TOKEN` setzen |
| Permission denied im Volume | CLI immer mit `-u nanobot` aufrufen |

---

## 🔄 Build und Updates

Der Workflow `.github/workflows/build.yml` baut bei jedem Push auf `main`, bei `v*`-Tags und wöchentlich (Montag 04:00 UTC) ein Image und pusht es nach `ghcr.io/jbkunama1/hai.nanobot`. Dabei wird der Upstream-Stand von [HKUDS/nanobot](https://github.com/HKUDS/nanobot) geklont (`NANOBOT_REF`, Standard `main`) und mit dem Kanal `telegram` gebaut. Zum Aktualisieren: Stack in Portainer neu deployen und Images neu ziehen.

---

## 📜 Lizenz

MIT, siehe [LICENSE](LICENSE). Nanobot selbst steht unter der Lizenz des Upstream-Projekts.

---

*Built with ❤️ in Karlsruhe*

## GitHub CLI (gh)

`gh` und `tmux` sind im Image vorinstalliert. Zum Anmelden in Portainer die Umgebungsvariable `GH_TOKEN` (Fine-grained PAT) setzen – kein `gh auth login` nötig. `git clone/push` über HTTPS nutzt das Token automatisch (Credential-Helper ist systemweit eingerichtet).

Test im Container: `docker exec -it nanobot gh auth status`

## summarize

Die `summarize`-CLI (für den Nanobot-Skill „summarize“) ist samt Node 24 im Image enthalten. Sie braucht einen eigenen Anbieter-Key als Portainer-Variable: `OPENAI_API_KEY`, `GEMINI_API_KEY` oder `ANTHROPIC_API_KEY`. Version über das Build-Argument `SUMMARIZE_VERSION`.

Test im Container: `docker exec -it nanobot summarize --version`

## Skills und Tools

Mitgelieferte Nanobot-Skills und was sie im Image nutzen:

| Skill | Braucht | Status |
|---|---|---|
| github | `gh` + `GH_TOKEN` | eingebaut |
| tmux | `tmux` | eingebaut |
| summarize | `summarize` + Anbieter-Key | eingebaut |
| clawhub (Skill-Registry) | Node/`npx` | eingebaut |
| weather | `curl` | eingebaut |
| memory, skill-creator, nanobot-document | – | eingebaut |
| image-generation | Bild-Provider in der Config | Konfiguration |

Zusätzliche CLI-Werkzeuge: `ripgrep` (für das Such-Tool `rg`), `jq`, `less`, `nano`, `procps`, `unzip`.

Weitere Skills aus ClawHub installieren (landen im Volume):
`docker exec -it nanobot npx --yes clawhub@latest install <slug> --workdir /home/nanobot/.nanobot/workspace`
