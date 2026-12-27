# syntax=docker/dockerfile:1
ARG NANOBOT_REF=main

# 1) Upstream-Quellcode holen
FROM alpine:3.20 AS src
ARG NANOBOT_REF
RUN apk add --no-cache git && git clone --depth 1 --branch ${NANOBOT_REF} https://github.com/HKUDS/nanobot.git /src

# 2) WebUI bauen
FROM node:24-bookworm-slim AS webui-builder
WORKDIR /app
COPY --from=src /src/webui/package.json /src/webui/package-lock.json ./webui/
WORKDIR /app/webui
RUN npm ci
COPY --from=src /src/webui/ ./
COPY --from=src /src/packages/client-events/ /app/packages/client-events/
COPY --from=src /src/packages/client-core/ /app/packages/client-core/
COPY --from=src /src/nanobot/command/locales/ /app/nanobot/command/locales/
COPY --from=src /src/nanobot/channels/ /app/nanobot/channels/
RUN mkdir -p /app/nanobot/web && npm run build

# 3) Runtime
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

RUN apt-get update && \
    apt-get install -y --no-install-recommends ca-certificates curl git bubblewrap openssh-client libmagic1 tmux ripgrep jq less nano procps unzip && \
    rm -rf /var/lib/apt/lists/*

# GitHub CLI (gh) aus dem offiziellen Repository; Auth per GH_TOKEN-Umgebungsvariable
RUN curl -fsSL https://cli.github.com/packages/githubcli-archive-keyring.gpg \
      -o /usr/share/keyrings/githubcli-archive-keyring.gpg && \
    chmod go+r /usr/share/keyrings/githubcli-archive-keyring.gpg && \
    echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" \
      > /etc/apt/sources.list.d/github-cli.list && \
    apt-get update && apt-get install -y --no-install-recommends gh && \
    rm -rf /var/lib/apt/lists/* && gh --version && \
    git config --system credential.https://github.com.helper '!/usr/bin/gh auth git-credential'

WORKDIR /app
ENV VIRTUAL_ENV=/app/.venv
ENV PATH="/app/.venv/bin:$PATH"
RUN uv venv --seed "$VIRTUAL_ENV"

ARG NANOBOT_EXTRAS=
COPY --from=src /src/pyproject.toml ./
RUN set -- && \
    for extra in $(printf '%s' "$NANOBOT_EXTRAS" | tr ',' ' '); do \
        set -- "$@" --extra "$extra"; \
    done && \
    uv pip install --python "$VIRTUAL_ENV/bin/python" --no-cache -r pyproject.toml "$@"

COPY --from=src /src/README.md /src/LICENSE /src/THIRD_PARTY_NOTICES.md /src/hatch_build.py ./
COPY --from=src /src/docs/ docs/
COPY --from=src /src/nanobot/ nanobot/
COPY --from=src /src/scripts/install_channel_dependencies.py scripts/
COPY --from=webui-builder /app/nanobot/web/dist/ nanobot/web/dist/
RUN NANOBOT_SKIP_WEBUI_BUILD=1 uv pip install --python "$VIRTUAL_ENV/bin/python" --no-cache --no-deps .

ARG NANOBOT_CHANNELS=telegram
RUN for channel in $(printf '%s' "$NANOBOT_CHANNELS" | tr ',' ' '); do \
        python -m scripts.install_channel_dependencies "$channel"; \
    done

COPY --from=src /src/deploy/render-config.json ./

# Node 24 aus der WebUI-Stage + summarize-CLI (fuer den Nanobot-Skill "summarize")
COPY --from=webui-builder /usr/local/bin/node /usr/local/bin/node
COPY --from=webui-builder /usr/local/lib/node_modules /usr/local/lib/node_modules
ARG SUMMARIZE_VERSION=0.31.2
RUN ln -sf ../lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm && \
    ln -sf ../lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx && \
    npm install -g --omit=dev @steipete/summarize@${SUMMARIZE_VERSION} && \
    npm cache clean --force && summarize --version

RUN useradd -m -u 1000 -s /bin/bash nanobot && \
    mkdir -p /home/nanobot/.nanobot && \
    chown -R nanobot:nanobot /home/nanobot /app/.venv

COPY --from=src /src/deploy/entrypoint.sh /usr/local/bin/entrypoint.sh
COPY hai-entrypoint.sh hai-config.py /usr/local/bin/
RUN sed -i 's/\r$//' /usr/local/bin/entrypoint.sh /usr/local/bin/hai-entrypoint.sh && \
    chmod +x /usr/local/bin/entrypoint.sh /usr/local/bin/hai-entrypoint.sh

USER root
ENV HOME=/home/nanobot
ENV PYTHONUNBUFFERED=1 PYTHONFAULTHANDLER=1

EXPOSE 18790 8765

HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 \
  CMD curl -fsS http://127.0.0.1:18790/health || exit 1

ENTRYPOINT ["hai-entrypoint.sh"]
CMD ["gateway"]
