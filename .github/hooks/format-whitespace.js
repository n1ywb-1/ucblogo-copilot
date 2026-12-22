#!/usr/bin/env node
'use strict';

// Co-authored by GitHub Copilot (MAI Code 2 Flash, reasoning effort: max).

const fs = require('node:fs');
const path = require('node:path');
const { spawnSync } = require('node:child_process');
const {
    formatPaths,
    changedPaths,
    TARGET_EXTENSIONS,
} = require('../../scripts/format-whitespace.js');

const DEFAULT_ROOT = path.resolve(__dirname, '..', '..');
const ROOT = process.env.UCBLOGO_FORMAT_ROOT
    ? path.resolve(process.env.UCBLOGO_FORMAT_ROOT)
    : DEFAULT_ROOT;

const PATH_KEYS = new Set([
    'filePath', 'file_path', 'path', 'paths', 'filePaths', 'file_paths', 'old_path', 'new_path',
]);
const READ_ONLY_TOOLS = new Set([
    'view', 'grep', 'glob', 'web_fetch', 'web_search',
    'copilot_getNotebookSummary', 'file_search', 'get_errors', 'grep_search', 'list_dir',
    'read', 'read_file', 'read_notebook_cell_output', 'semantic_search', 'terminal_last_command',
    'terminal_selection', 'vscode_listCodeUsages', 'read_page', 'screenshot_page',
]);
const TOOL_BATCHES = new Set(['multi_tool_use.parallel', 'multi_tool_use.sequential']);
const SHELLBACK_EXTENSIONS = new Set(['.ts', '.html', '.json']);

function collectToolNames(value, found = []) {
    if (Array.isArray(value)) {
        value.forEach((item) => collectToolNames(item, found));
    } else if (value && typeof value === 'object') {
        for (const [key, item] of Object.entries(value)) {
            if ((key === 'toolName' || key === 'tool_name' || key === 'recipient_name') && typeof item === 'string') {
                found.push(item.replace(/^functions\./, ''));
            } else {
                collectToolNames(item, found);
            }
        }
    }
    return found;
}

function isReadOnlyRequest(input) {
    const toolNames = collectToolNames(input).filter((name) => !TOOL_BATCHES.has(name));
    return toolNames.length > 0 && toolNames.every((name) => READ_ONLY_TOOLS.has(name));
}

function collectPaths(value, found = []) {
    if (Array.isArray(value)) {
        value.forEach((item) => collectPaths(item, found));
    } else if (value && typeof value === 'object') {
        for (const [key, item] of Object.entries(value)) {
            if (PATH_KEYS.has(key)) {
                if (typeof item === 'string') found.push(item);
                else if (Array.isArray(item)) found.push(...item.filter((entry) => typeof entry === 'string'));
            } else {
                collectPaths(item, found);
            }
        }
    }
    return [...new Set(found)];
}

function isInside(root, file) {
    const relative = path.relative(root, file);
    return relative !== '..' && !relative.startsWith(`..${path.sep}`) && !path.isAbsolute(relative);
}

function shellbackRoot(root) {
    return path.resolve(root, 'shellback-studio');
}

function eligibleShellbackFormatPath(root, candidate) {
    const project = shellbackRoot(root);
    const absolute = path.resolve(root, candidate);
    if (!isInside(project, absolute) || !fs.existsSync(absolute)) return false;
    let stat;
    let real;
    try {
        stat = fs.statSync(absolute);
        real = fs.realpathSync.native(absolute);
    } catch {
        return false;
    }
    if (!stat.isFile() || !isInside(project, real) ||
        !SHELLBACK_EXTENSIONS.has(path.extname(real).toLowerCase())) return false;
    const relative = path.relative(project, real).replaceAll(path.sep, '/');
    return !relative.startsWith('node_modules/') &&
        !relative.startsWith('dist/') &&
        !relative.startsWith('plans/') &&
        !relative.startsWith('reports/') &&
        !fs.readFileSync(real).includes(0);
}

function eligiblePostToolPath(root, candidate) {
    const absolute = path.resolve(root, candidate);
    if (!isInside(root, absolute) || !fs.existsSync(absolute)) return false;
    let stat;
    try {
        stat = fs.statSync(absolute);
    } catch {
        return false;
    }
    if (!stat.isFile()) return false;
    let real;
    try {
        real = fs.realpathSync.native(absolute);
    } catch {
        return false;
    }
    const supportedWhitespace = TARGET_EXTENSIONS.has(path.extname(real).toLowerCase());
    if (!isInside(root, real) ||
        (!supportedWhitespace && !eligibleShellbackFormatPath(root, real))) return false;
    const relative = path.relative(root, real).replaceAll(path.sep, '/');
    if (relative.startsWith('.git/') || relative.startsWith('node_modules/') || relative.startsWith('reports/') || relative.startsWith('screenshots/')) return false;
    return !fs.readFileSync(real).includes(0);
}

function packageExecutable(project, packageName, binary) {
    try {
        const manifest = require.resolve(`${packageName}/package.json`, { paths: [project] });
        return path.join(path.dirname(manifest), binary);
    } catch {
        return null;
    }
}

function formatShellbackPaths(root, paths) {
    const project = shellbackRoot(root);
    const shellbackPaths = [...new Set(paths)]
        .filter((file) => eligibleShellbackFormatPath(root, file))
        .map((file) => path.relative(project, file).replaceAll(path.sep, '/'));
    if (!shellbackPaths.length) return [];

    const eslint = packageExecutable(project, 'eslint', 'bin/eslint.js');
    const prettier = packageExecutable(project, 'prettier', 'bin/prettier.cjs');
    if (!eslint || !prettier) {
        return ['Shellback source formatting was skipped because ESLint or Prettier is not installed.'];
    }

    const lintable = shellbackPaths.filter((file) => {
        const extension = path.extname(file).toLowerCase();
        return extension === '.ts' || extension === '.html';
    });
    const messages = [];
    if (lintable.length) {
        const lint = spawnSync(process.execPath, [eslint, '--fix', ...lintable], {
            cwd: project,
            encoding: 'utf8',
        });
        if (lint.status !== 0) messages.push(`Shellback ESLint --fix failed:\n${lint.stderr || lint.stdout}`);
    }

    const pretty = spawnSync(process.execPath, [prettier, '--write', ...shellbackPaths], {
        cwd: project,
        encoding: 'utf8',
    });
    if (pretty.status !== 0) messages.push(`Shellback Prettier failed:\n${pretty.stderr || pretty.stdout}`);
    return messages;
}

if (require.main === module) {
    let raw = '';
    process.stdin.setEncoding('utf8');
    process.stdin.on('data', (chunk) => { raw += chunk; });
    process.stdin.on('end', () => {
        let input = {};
        if (raw.trim()) {
            try {
                input = JSON.parse(raw);
            } catch {
                input = {};
            }
        }

        const mode = process.argv[2] || 'post';
        let paths = [];
        if (mode === 'stop') {
            paths = changedPaths(ROOT);
            const submodule = path.resolve(ROOT, 'ucblogo-code');
            if (fs.existsSync(submodule) && fs.statSync(submodule).isDirectory()) {
                paths = [...paths, ...changedPaths(submodule)];
            }
            const shellback = shellbackRoot(ROOT);
            if (fs.existsSync(shellback) && fs.statSync(shellback).isDirectory()) {
                paths = [...paths, ...changedPaths(shellback)];
            }
        } else {
            if (isReadOnlyRequest(input)) return;
            const toolArgs = input.toolArgs ?? input.tool_input ?? input;
            paths = collectPaths(toolArgs)
                .map((file) => path.resolve(ROOT, file))
                .filter((file) => eligiblePostToolPath(ROOT, file));
        }

        if (!paths.length) return;

        const whitespacePaths = paths.filter((file) =>
            TARGET_EXTENSIONS.has(path.extname(file).toLowerCase()));
        const results = formatPaths(whitespacePaths, { root: ROOT });
        const warnings = results
            .filter((result) => result.status === 'skipped' && ['binary-or-invalid-utf8', 'outside-workspace'].includes(result.reason))
            .map((result) => {
                const label = result.reason === 'outside-workspace' ? 'outside workspace' : 'binary or invalid UTF-8';
                const relative = path.relative(ROOT, result.file);
                return `Skipped whitespace formatting for ${relative && !relative.startsWith('..') ? relative : result.file} (${label}).`;
            });

        const errors = results
            .filter((result) => result.status === 'error')
            .map((result) => `Whitespace formatting error for ${result.file}: ${result.reason}`);

        const messages = [...warnings, ...errors, ...formatShellbackPaths(ROOT, paths)];
        if (messages.length) {
            if (mode === 'stop') {
                process.stderr.write(`${messages.join('\n')}\n`);
            } else {
                process.stdout.write(JSON.stringify({ additionalContext: messages.join('\n') }));
            }
        }
    });
}

module.exports = {
    collectToolNames,
    isReadOnlyRequest,
    collectPaths,
    eligiblePostToolPath,
    eligibleShellbackFormatPath,
    formatShellbackPaths,
};
