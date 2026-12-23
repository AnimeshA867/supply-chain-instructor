'use strict';

const express = require('express');

const app = express();
app.disable('x-powered-by');

const PORT = Number.parseInt(process.env.PORT, 10) || 3000;
const HOST = process.env.HOST || '0.0.0.0';

app.get('/health', (_req, res) => {
  res.status(200).json({ status: 'ok' });
});

app.get('/', (_req, res) => {
  res.status(200).json({ service: 'secure-supply-chain-ci', message: 'hello' });
});

const server = app.listen(PORT, HOST, () => {
  console.log(`listening on ${HOST}:${PORT}`);
});

// Graceful shutdown so the container stops cleanly on SIGTERM.
for (const sig of ['SIGTERM', 'SIGINT']) {
  process.on(sig, () => server.close(() => process.exit(0)));
}
