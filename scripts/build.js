// Simple build step: copy src to dist
const fs = require('fs');
fs.rmSync('dist', { recursive: true, force: true });
fs.cpSync('src', 'dist', { recursive: true });
console.log('Build complete -> dist/');

