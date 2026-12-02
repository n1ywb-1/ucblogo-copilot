'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');

const { resolveSourceRoot, missingSourceFiles } = require('./build-help.js');
const { resolveDefaultSource } = require('./stage-web-deploy.js');

test('host scripts default to the ucblogo-code submodule', (t) => {
    const host = fs.mkdtempSync(path.join(os.tmpdir(), 'ucblogo-layout-host-'));
    t.after(() => fs.rmSync(host, { recursive: true, force: true }));

    const scripts = path.join(host, 'scripts');
    fs.mkdirSync(scripts);
    const submodule = path.join(host, 'ucblogo-code');
    fs.mkdirSync(submodule);

    assert.equal(resolveDefaultSource(scripts), submodule);
    assert.equal(resolveSourceRoot(scripts).root, submodule);
});

test('explicit source override wins and missing native sources are named', (t) => {
    const host = fs.mkdtempSync(path.join(os.tmpdir(), 'ucblogo-layout-source-'));
    t.after(() => fs.rmSync(host, { recursive: true, force: true }));

    const scripts = path.join(host, 'scripts');
    fs.mkdirSync(scripts);
    fs.mkdirSync(path.join(host, 'ucblogo-code'));
    const override = path.join(host, 'web-fixture');
    fs.mkdirSync(override);

    assert.equal(resolveSourceRoot(scripts, override).root, override);
    assert.deepEqual(missingSourceFiles(path.join(host, 'ucblogo-code')), [
        'docs/ucblogo.texi',
        'helpfiles',
        'usermanual',
        'webedition.md',
    ]);
});
