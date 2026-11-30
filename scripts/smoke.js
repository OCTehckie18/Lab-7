// Smoke test: start a deployed copy of the app and check /health.
// Usage: node scripts/smoke.js <deploy-dir> <port>
const { spawn } = require('child_process');
const http = require('http');
const path = require('path');

const dir = process.argv[2];
const port = process.argv[3] || '3001';
const child = spawn('node', [path.join(dir, 'server.js')], { env: { ...process.env, PORT: port }, stdio: 'inherit' });

function finish(code, msg) {
  console.log(msg);
  child.kill();
  process.exit(code);
}

setTimeout(() => {
  http.get({ port, path: '/health' }, (res) => {
    let body = '';
    res.on('data', (c) => (body += c));
    res.on('end', () => (res.statusCode === 200 ? finish(0, `Smoke test passed: ${body}`) : finish(1, `Smoke test failed: HTTP ${res.statusCode}`)));
  }).on('error', (e) => finish(1, `Smoke test failed: ${e.message}`));
}, 1500);
