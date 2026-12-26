#!/usr/bin/env python3
"""Schreibt ~/.nanobot/config.json aus Umgebungsvariablen.

Secrets landen als ${VAR}-Platzhalter in der Datei, nicht im Klartext.
Nanobot loest die Platzhalter beim Start aus der Container-Umgebung auf.
"""
import json
import os
import sys
from pathlib import Path

CFG = Path(os.environ.get('NANOBOT_HOME', '/home/nanobot/.nanobot')) / 'config.json'


def env(key, default=''):
    return os.environ.get(key, default).strip()


def flag(key, default=False):
    val = env(key)
    return default if not val else val.lower() in ('1', 'true', 'yes', 'on')


def put(root, path, value):
    cur = root
    for part in path[:-1]:
        if not isinstance(cur.get(part), dict):
            cur[part] = {}
        cur = cur[part]
    cur[path[-1]] = value


cfg = {}
if CFG.exists():
    try:
        cfg = json.loads(CFG.read_text())
    except Exception as exc:
        print('hai-config: bestehende config.json unlesbar, starte neu:', exc, file=sys.stderr)

provider = env('NANOBOT_PROVIDER', 'custom')
if env('LLM_API_KEY'):
    put(cfg, ['providers', provider, 'apiKey'], '${LLM_API_KEY}')
if env('LLM_BASE_URL'):
    put(cfg, ['providers', provider, 'apiBase'], '${LLM_BASE_URL}')

put(cfg, ['agents', 'defaults', 'provider'], provider)
put(cfg, ['agents', 'defaults', 'workspace'], '/home/nanobot/.nanobot/workspace')
if env('NANOBOT_MODEL'):
    put(cfg, ['agents', 'defaults', 'model'], env('NANOBOT_MODEL'))
if env('AGENT_MAX_STEPS').isdigit():
    put(cfg, ['agents', 'defaults', 'maxToolIterations'], int(env('AGENT_MAX_STEPS')))

put(cfg, ['gateway', 'host'], '0.0.0.0')

webui = flag('NANOBOT_WEBUI', False)
if webui and not env('NANOBOT_WEB_TOKEN'):
    print('hai-config: NANOBOT_WEBUI=true braucht NANOBOT_WEB_TOKEN, WebUI bleibt aus', file=sys.stderr)
    webui = False
put(cfg, ['channels', 'websocket', 'enabled'], webui)
if webui:
    put(cfg, ['channels', 'websocket', 'host'], '0.0.0.0')
    put(cfg, ['channels', 'websocket', 'tokenIssueSecret'], '${NANOBOT_WEB_TOKEN}')

if env('TELEGRAM_BOT_TOKEN'):
    put(cfg, ['channels', 'telegram', 'enabled'], True)
    put(cfg, ['channels', 'telegram', 'token'], '${TELEGRAM_BOT_TOKEN}')
    users = [u.strip() for u in env('TELEGRAM_ALLOWED_USERS').split(',') if u.strip()]
    if users:
        put(cfg, ['channels', 'telegram', 'allowFrom'], users)
elif isinstance(cfg.get('channels', {}).get('telegram'), dict):
    cfg['channels']['telegram']['enabled'] = False

put(cfg, ['tools', 'restrictToWorkspace'], flag('NANOBOT_RESTRICT_WORKSPACE', True))

raw = env('MCP_SERVERS_JSON')
if raw and raw not in ('{}', '[]'):
    try:
        servers = json.loads(raw)
        if not isinstance(servers, dict):
            raise ValueError('MCP_SERVERS_JSON muss ein JSON-Objekt sein')
        put(cfg, ['tools', 'mcpServers'], servers)
    except Exception as exc:
        print('hai-config: MCP_SERVERS_JSON ignoriert:', exc, file=sys.stderr)

CFG.parent.mkdir(parents=True, exist_ok=True)
CFG.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + '\n')
os.chmod(CFG, 0o600)
print('hai-config: config.json geschrieben (' + str(CFG) + ')')
