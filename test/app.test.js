const test = require('node:test');
const assert = require('node:assert');
const http = require('http');
const { createServer } = require('../src/app');

function get(port, path) {
  return new Promise((resolve, reject) => {
    http.get({ port, path }, (res) => {
      let body = '';
      res.on('data', (c) => (body += c));
      res.on('end', () => resolve({ status: res.statusCode, body }));
    }).on('error', reject);
  });
}

test('GET /health returns ok', async () => {
  const server = createServer().listen(0);
  const { port } = server.address();
  const r = await get(port, '/health');
  server.close();
  assert.strictEqual(r.status, 200);
  assert.deepStrictEqual(JSON.parse(r.body), { status: 'ok' });
});

test('GET / returns greeting', async () => {
  const server = createServer().listen(0);
  const { port } = server.address();
  const r = await get(port, '/');
  server.close();
  assert.match(r.body, /Hello/);
});

