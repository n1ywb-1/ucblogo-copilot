'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { spawnSync } = require('node:child_process');
const test = require('node:test');

const {
    parseLogoResultLine,
    gradeLogoResultFile,
    gradeLogoResultFiles,
    escapeAnnotationValue,
} = require('./grade-logo-test-results.js');

const scriptPath = path.resolve(__dirname, 'grade-logo-test-results.js');

function tempRoot(t) {
    const root = fs.mkdtempSync(path.join(os.tmpdir(), 'ucblogo-grade-results-'));
    t.after(() => fs.rmSync(root, { recursive: true, force: true }));
    return root;
}

function runCli(args) {
    return spawnSync(process.execPath, [scriptPath, ...args], {
        encoding: 'utf8',
    });
}

test('parses Ok, Failed, Error, unknown, malformed, and non-result lines', () => {
    assert.deepEqual(parseLogoResultLine('Tests.One... Ok', 1), {
        name: 'Tests.One',
        status: 'Ok',
        state: 'ok',
        lineNumber: 1,
    });
    assert.equal(parseLogoResultLine('Tests.Two... Failed', 2).state, 'bad');
    assert.equal(parseLogoResultLine('Tests.Three... Error', 3).state, 'bad');
    assert.equal(parseLogoResultLine('Tests.Unknown... Maybe', 4).state, 'unknown');
    assert.equal(parseLogoResultLine('Tests.Malformed... Ok extra', 5).state, 'malformed');
    assert.equal(parseLogoResultLine('Tests.NoStatus...', 6).state, 'malformed');
    assert.equal(parseLogoResultLine('All tests completed.', 7), null);
});

test('grades an all-Ok result file', (t) => {
    const root = tempRoot(t);
    const file = path.join(root, 'passing.txt');
    fs.writeFileSync(file, 'Tests.One... Ok\nTests.Two... Ok\n', 'utf8');

    const result = gradeLogoResultFile(file);
    assert.equal(result.error, null);
    assert.equal(result.resultCount, 2);
    assert.equal(result.okCount, 2);
    assert.equal(result.badLines.length, 0);
});

test('grades Failed and Error lines separately from Ok lines', (t) => {
    const root = tempRoot(t);
    const file = path.join(root, 'mixed.txt');
    fs.writeFileSync(file, [
        'Tests.One... Failed',
        'Tests.Two... Error',
        'Tests.Three... Ok',
    ].join('\n'), 'utf8');

    const result = gradeLogoResultFile(file);
    assert.equal(result.error, null);
    assert.equal(result.resultCount, 3);
    assert.equal(result.okCount, 1);
    assert.deepEqual(result.badLines.map((line) => line.name), ['Tests.One', 'Tests.Two']);
});

test('rejects unknown statuses and malformed result lines', (t) => {
    const root = tempRoot(t);
    const file = path.join(root, 'malformed.txt');
    fs.writeFileSync(file, [
        'Tests.Unknown... Maybe',
        'Tests.TooMany... Ok extra',
        'Tests.NoStatus...',
    ].join('\n'), 'utf8');

    const result = gradeLogoResultFile(file);
    assert.equal(result.error, null);
    assert.equal(result.resultCount, 3);
    assert.equal(result.okCount, 0);
    assert.deepEqual(result.badLines.map((line) => line.state),
        ['unknown', 'malformed', 'malformed']);
});

test('rejects empty, no-result, missing, and invalid-UTF-8 files', (t) => {
    const root = tempRoot(t);
    const empty = path.join(root, 'empty.txt');
    const noResults = path.join(root, 'no-results.txt');
    const missing = path.join(root, 'missing.txt');
    const invalidUtf8 = path.join(root, 'invalid-utf8.txt');
    fs.writeFileSync(empty, '', 'utf8');
    fs.writeFileSync(noResults, 'Berkeley Logo Unit Tests\nAll tests completed.\n', 'utf8');
    fs.writeFileSync(invalidUtf8, Buffer.from([0x54, 0x65, 0x73, 0x74, 0x73, 0x2e, 0x4f, 0x6e, 0x65, 0x2e, 0x2e, 0x2e, 0x20, 0x4f, 0x6b, 0x0a, 0xff]));

    assert.equal(gradeLogoResultFile(empty).error, 'file is empty');
    assert.equal(gradeLogoResultFile(noResults).error, 'file contains no Logo test result lines');
    assert.equal(gradeLogoResultFile(missing).error, 'file does not exist');
    assert.match(gradeLogoResultFile(invalidUtf8).error, /UTF-8|encoding/i);
});

test('normalizes CRLF and surrounding whitespace', (t) => {
    const root = tempRoot(t);
    const file = path.join(root, 'crlf.txt');
    fs.writeFileSync(file, '  Tests.One...   Ok  \r\nTests.Two... Failed\r\n', 'utf8');

    const result = gradeLogoResultFile(file);
    assert.equal(result.resultCount, 2);
    assert.equal(result.okCount, 1);
    assert.deepEqual(result.badLines.map((line) => line.name), ['Tests.Two']);
});

test('aggregates pass and failure across multiple files', (t) => {
    const root = tempRoot(t);
    const passing = path.join(root, 'passing.txt');
    const failing = path.join(root, 'failing.txt');
    fs.writeFileSync(passing, 'Tests.One... Ok\n', 'utf8');
    fs.writeFileSync(failing, 'Tests.Two... Error\n', 'utf8');

    const results = gradeLogoResultFiles([passing, failing]);
    assert.equal(results.length, 2);
    assert.equal(results[0].okCount, 1);
    assert.equal(results[1].badLines.length, 1);
});

test('CLI reports usage and aggregate exit statuses', (t) => {
    const root = tempRoot(t);
    const passing = path.join(root, 'passing.txt');
    const failing = path.join(root, 'failing.txt');
    fs.writeFileSync(passing, 'Tests.One... Ok\n', 'utf8');
    fs.writeFileSync(failing, 'Tests.Two... Failed\n', 'utf8');

    assert.equal(runCli([]).status, 2);
    assert.equal(runCli(['--help']).status, 0);
    assert.equal(runCli(['--unknown']).status, 2);

    const pass = runCli([passing]);
    assert.equal(pass.status, 0, pass.stderr);
    assert.match(pass.stdout, /^PASS /);
    assert.match(pass.stdout, /TOTAL 1\/1 tests Ok/);

    const fail = runCli([passing, failing]);
    assert.equal(fail.status, 1, fail.stderr);
    assert.match(fail.stdout, /^FAIL /m);
    assert.match(fail.stdout, /Tests.Two/);
    assert.match(fail.stdout, /TOTAL 1\/2 tests Ok/);
});

test('GitHub Actions annotations include file and line details', (t) => {
    const root = tempRoot(t);
    const failing = path.join(root, 'failing.txt');
    fs.writeFileSync(failing, 'Tests.One... Failed\n', 'utf8');

    const result = runCli(['--github-actions', failing]);
    assert.equal(result.status, 1, result.stderr);
    assert.match(result.stdout,
        /::error file=.*failing\.txt,line=1::Tests\.One \(Failed\) - Logo test failed/);

    assert.equal(escapeAnnotationValue('100%\r\nnext'), '100%25%0D%0Anext');
});
