#!/usr/bin/env python3
"""Schreibt ~/.nanobot/config.json ausschliesslich aus Umgebungsvariablen.

Reihenfolge: Basis aus ENV -> MCP_SERVERS_JSON -> NANOBOT_CONFIG_JSON (gewinnt).
Secrets landen als ${VAR}-Platzhalter in der Datei, nicht im Klartext.
Nanobot loest die Platzhalter beim Start aus der Container-Umgebung auf.

Hinweis: Portainer und docker compose ersetzen ${VAR} in Variablenwerten schon
vor dem Containerstart (oft durch einen leeren Wert). Deshalb gilt auch die
Schreibweise {{VAR}}, die hier zu ${VAR} umgesetzt wird.
"""
import json
import os
import re
import sys
from pathlib import Path

CFG = Path(os.environ.get('NANOBOT_HOME', '/home/nanobot/.nanobot')) / 'config.json'
BRACES = re.compile(r'\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}')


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


def deep_merge(dst, src):
    for key, val in src.items():
        if isinstance(val, dict) and isinstance(dst.get(key), dict):
            deep_merge(dst[key], val)
        else:
            dst[key] = val


def expand_braces(obj):
    if isinstance(obj, str):
        return BRACES.sub(lambda m: '${' + m.group(1) + '}', obj)
    if isinstance(obj, list):
        return [expand_braces(x) for x in obj]
    if isinstance(obj, dict):
        return {k: expand_braces(v) for k, v in obj.items()}
    return obj


def load_json(name):
    raw = env(name)
    if not raw or raw in ('{}', '[]'):
        return None
    try:
        return expand_braces(json.loads(raw))
    except Exception as exc:
        print('hai-config: ' + name + ' ist kein gueltiges JSON, ignoriert:', exc, file=sys.stderr)
        return None


def convert_mcp(data):
    """Akzeptiert das Nanobot-Objekt oder das OpenClaw-Array."""
    if isinstance(data, dict):
        return data
    out = {}
    for item in data if isinstance(data, list) else []:
        if not isinstance(item, dict) or item.get('enabled') is False or not item.get('name'):
            continue
        if item.get('command'):
            srv = {'command': item['command']}
            for key in ('args', 'env'):
                if key in item:
                    srv[key] = item[key]
        else:
            srv = {'url': item.get('url', '')}
            if item.get('headers'):
                srv['headers'] = item['headers']
            if item.get('transport') == 'sse':
                srv['type'] = 'sse'
        out[item['name']] = srv
    return out


def heal_bearer(servers):
    """Leerer Bearer-Header (Platzhalter wurde vorab geleert) -> HAI_MCP_TOKEN."""
    if not env('HAI_MCP_TOKEN'):
        return
    for name, srv in servers.items():
        headers = srv.get('headers') if isinstance(srv, dict) else None
        if not isinstance(headers, dict):
            continue
        for key, val in headers.items():
            if isinstance(val, str) and val.strip().lower() == 'bearer':
                headers[key] = 'Bearer ${HAI_MCP_TOKEN}'
                print('hai-config: leerer Bearer-Header bei MCP-Server ' + name + ' mit HAI_MCP_TOKEN gefuellt', file=sys.stderr)


cfg = {}
if not flag('NANOBOT_CONFIG_RESET', True) and CFG.exists():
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
if env('NANOBOT_EXEC_ENABLE'):
    put(cfg, ['tools', 'exec', 'enable'], flag('NANOBOT_EXEC_ENABLE'))

mcp = load_json('MCP_SERVERS_JSON')
if mcp:
    servers = convert_mcp(mcp)
    heal_bearer(servers)
    put(cfg, ['tools', 'mcpServers'], servers)

extra = load_json('NANOBOT_CONFIG_JSON')
if isinstance(extra, dict):
    deep_merge(cfg, extra)
elif extra is not None:
    print('hai-config: NANOBOT_CONFIG_JSON muss ein JSON-Objekt sein, ignoriert', file=sys.stderr)

CFG.parent.mkdir(parents=True, exist_ok=True)
CFG.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + '\n')
os.chmod(CFG, 0o600)
print('hai-config: config.json geschrieben (' + str(CFG) + ')')
