'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { spawnSync } = require('node:child_process');
const test = require('node:test');

const { resolveGithubBlobRef, githubBlobUrl } = require('./build-help-docs.js');

function tempGitRepo(t) {
    const root = fs.mkdtempSync(path.join(os.tmpdir(), 'ucblogo-help-ref-'));
    fs.writeFileSync(path.join(root, 'tracked.txt'), 'baseline\n');
    assert.equal(spawnSync('git', ['-C', root, 'init', '--quiet'], { encoding: 'utf8' }).status, 0);
    assert.equal(spawnSync('git', ['-C', root, 'add', 'tracked.txt'], { encoding: 'utf8' }).status, 0);
    assert.equal(spawnSync('git', [
        '-C', root, '-c', 'user.name=Test', '-c', 'user.email=test@example.invalid',
        'commit', '--quiet', '-m', 'baseline',
    ], { encoding: 'utf8' }).status, 0);
    t.after(() => fs.rmSync(root, { recursive: true, force: true }));
    return root;
}

test('named integration, asan, and wasm branches produce branch URLs', (t) => {
    const root = tempGitRepo(t);
    for (const branch of ['integration', 'asan', 'wasm']) {
        assert.equal(spawnSync('git', ['-C', root, 'checkout', '--quiet', '-b', branch], { encoding: 'utf8' }).status, 0);
        assert.equal(resolveGithubBlobRef(root), branch);
        assert.equal(githubBlobUrl(root), `https://github.com/n1ywb-1/ucblogo-code/blob/${branch}/`);
    }
});

test('detached HEAD produces an exact SHA URL', (t) => {
    const root = tempGitRepo(t);
    const sha = spawnSync('git', ['-C', root, 'rev-parse', 'HEAD'], { encoding: 'utf8' }).stdout.trim();
    assert.equal(spawnSync('git', ['-C', root, 'checkout', '--quiet', '--detach', sha], { encoding: 'utf8' }).status, 0);
    assert.equal(resolveGithubBlobRef(root), sha);
    assert.equal(githubBlobUrl(root), `https://github.com/n1ywb-1/ucblogo-code/blob/${sha}/`);
});
