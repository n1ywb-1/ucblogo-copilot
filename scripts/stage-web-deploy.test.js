'use strict';

const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');

const { stage, resolveDefaultSource } = require('./stage-web-deploy.js');

function md5(file) {
    return crypto.createHash('md5').update(fs.readFileSync(file)).digest('hex');
}

test('native source fixture fails before creating the target', (t) => {
    const root = fs.mkdtempSync(path.join(os.tmpdir(), 'ucblogo-stage-native-'));
    t.after(() => fs.rmSync(root, { recursive: true, force: true }));
    const source = path.join(root, 'source');
    const target = path.join(root, 'target');
    fs.mkdirSync(source);

    assert.throws(
        () => stage(source, target),
        (error) => error.message.includes(source)
            && error.message.includes('ucblogo.html')
            && error.message.includes('ucblogo.wasm'),
    );
    assert.equal(fs.existsSync(target), false);
});

test('positive Web source fixture stages and verifies matching revisions', (t) => {
    const root = fs.mkdtempSync(path.join(os.tmpdir(), 'ucblogo-stage-web-'));
    t.after(() => fs.rmSync(root, { recursive: true, force: true }));
    const source = path.join(root, 'source');
    const target = path.join(root, 'target');
    fs.mkdirSync(path.join(source, 'help'), { recursive: true });

    fs.writeFileSync(path.join(source, 'ucblogo.html'), '<link href="ucblogo.css">\n');
    fs.writeFileSync(path.join(source, 'ucblogo.css'), 'body { color: black; }\n');
    fs.writeFileSync(path.join(source, 'ucblogo.js'), 'console.log("logo");\n');
    fs.writeFileSync(path.join(source, 'ucblogo.wasm'), 'fixture-wasm\n');
    fs.writeFileSync(path.join(source, 'manifest.json'), JSON.stringify({ icons: [{ src: 'ucblogo-192.png' }] }));
    fs.writeFileSync(path.join(source, 'ucblogo-192.png'), 'icon');
    fs.writeFileSync(path.join(source, 'help', 'docs.json'), '{}');
    fs.writeFileSync(path.join(source, 'workbox-12345678.js'), 'self.skipWaiting();\n');
    fs.writeFileSync(path.join(source, 'sw.js'),
        'importScripts("./workbox-12345678.js");\n'
        + `precacheAndRoute([{url:"/ucblogo-code/ucblogo.js",revision:"${md5(path.join(source, 'ucblogo.js'))}"}]);\n`,
    );

    const names = stage(source, target);
    assert.equal(fs.existsSync(path.join(target, 'ucblogo.html')), true);
    assert.equal(fs.existsSync(path.join(target, 'workbox-12345678.js')), true);
    assert.equal(names.includes('help/docs.json'), true);
    assert.equal(fs.existsSync(path.join(target, 'ucblogo.css')), true);
});
