FROM node:24-bookworm-slim
ENV NODE_ENV=development PORT=3000 HOST=0.0.0.0 DATABASE_PATH=/data/clawdesk.sqlite
WORKDIR /app
COPY --chown=node:node package.json server.mjs commerce.mjs openclaw-mcp.mjs schema.sql ./
COPY --chown=node:node public ./public
RUN mkdir -p /data && chown node:node /data
USER node
EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 CMD node -e "fetch('http://127.0.0.1:3000/api/health').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"
CMD ["node","server.mjs"]
