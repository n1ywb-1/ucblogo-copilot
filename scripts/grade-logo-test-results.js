#!/usr/bin/env node
'use strict';

const fs = require('node:fs');

const VALID_STATUSES = new Set(['Ok', 'Failed', 'Error']);

function parseLogoResultLine(line, lineNumber) {
    const text = line.trim();
    if (!text.includes('...')) {
        return null;
    }

    const match = text.match(/^(\S.*?)\.\.\.\s*(.*)$/);
    if (!match) {
        return {
            name: text,
            status: null,
            state: 'malformed',
            lineNumber,
        };
    }

    const name = match[1].trim();
    const remainder = match[2].trim();
    const statusParts = remainder ? remainder.split(/\s+/) : [];

    if (!name || statusParts.length !== 1) {
        return {
            name: name || text,
            status: remainder || null,
            state: 'malformed',
            lineNumber,
        };
    }

    const status = statusParts[0];
    if (!VALID_STATUSES.has(status)) {
        return {
            name,
            status,
            state: 'unknown',
            lineNumber,
        };
    }

    return {
        name,
        status,
        state: status === 'Ok' ? 'ok' : 'bad',
        lineNumber,
    };
}

function readUtf8File(filePath) {
    const bytes = fs.readFileSync(filePath);
    const text = new TextDecoder('utf-8', { fatal: true }).decode(bytes);
    return text.replace(/\r\n?/g, '\n');
}

function gradeLogoResultFile(filePath) {
    let text;
    try {
        text = readUtf8File(filePath);
    } catch (error) {
        const reason = error && error.code === 'ENOENT'
            ? 'file does not exist'
            : error && error.code
                ? `${error.code}: ${error.message}`
                : String(error);
        return {
            filePath,
            resultCount: 0,
            okCount: 0,
            badLines: [],
            error: reason,
        };
    }

    if (text.trim().length === 0) {
        return {
            filePath,
            resultCount: 0,
            okCount: 0,
            badLines: [],
            error: 'file is empty',
        };
    }

    const badLines = [];
    let resultCount = 0;
    let okCount = 0;

    text.split('\n').forEach((line, index) => {
        const result = parseLogoResultLine(line, index + 1);
        if (!result) {
            return;
        }

        resultCount++;
        if (result.state === 'ok') {
            okCount++;
        } else {
            badLines.push(result);
        }
    });

    if (resultCount === 0) {
        return {
            filePath,
            resultCount,
            okCount,
            badLines,
            error: 'file contains no Logo test result lines',
        };
    }

    return {
        filePath,
        resultCount,
        okCount,
        badLines,
        error: null,
    };
}

function gradeLogoResultFiles(filePaths) {
    return filePaths.map((filePath) => gradeLogoResultFile(filePath));
}

function escapeAnnotationValue(value) {
    return String(value)
        .replace(/%/g, '%25')
        .replace(/\r/g, '%0D')
        .replace(/\n/g, '%0A');
}

function annotationForResult(result) {
    if (result.error) {
        const file = escapeAnnotationValue(result.filePath);
        return `::error file=${file}::${escapeAnnotationValue(result.error)}`;
    }

    return result.badLines.map((badLine) => {
        const file = escapeAnnotationValue(result.filePath);
        const line = badLine.lineNumber;
        const status = badLine.status ? ` (${badLine.status})` : '';
        const message = `${badLine.name}${status} - ${badLine.state === 'malformed' ? 'malformed result line' : 'Logo test failed'}`;
        return `::error file=${file},line=${line}::${escapeAnnotationValue(message)}`;
    });
}

function usageText() {
    return 'Usage: node scripts/grade-logo-test-results.js [--github-actions] <result-file> [<result-file> ...]';
}

function parseArguments(argv) {
    const filePaths = [];
    let githubActions = false;
    let help = false;

    for (const arg of argv) {
        if (arg === '--github-actions') {
            githubActions = true;
        } else if (arg === '--help' || arg === '-h') {
            help = true;
        } else if (arg.startsWith('-')) {
            return {
                error: `Unknown option: ${arg}`,
                filePaths,
                githubActions,
                help,
            };
        } else {
            filePaths.push(arg);
        }
    }

    return { filePaths, githubActions, help, error: null };
}

function main(argv = process.argv.slice(2), io = {
    stdout: process.stdout,
    stderr: process.stderr,
}) {
    const options = parseArguments(argv);
    if (options.help) {
        io.stdout.write(`${usageText()}\n`);
        return 0;
    }
    if (options.error) {
        io.stderr.write(`${options.error}\n${usageText()}\n`);
        return 2;
    }
    if (options.filePaths.length === 0) {
        io.stderr.write(`${usageText()}\n`);
        return 2;
    }

    const results = gradeLogoResultFiles(options.filePaths);
    let failed = false;
    let totalOk = 0;
    let totalResults = 0;

    for (const result of results) {
        totalOk += result.okCount;
        totalResults += result.resultCount;

        if (result.error || result.badLines.length > 0) {
            failed = true;
            io.stdout.write(`FAIL ${result.filePath}\n`);
            if (result.error) {
                io.stdout.write(`  ${result.error}\n`);
            }
            for (const badLine of result.badLines) {
                const status = badLine.status ? ` (${badLine.status})` : '';
                io.stdout.write(`  line ${badLine.lineNumber}: ${badLine.name}${status}\n`);
            }
        } else {
            io.stdout.write(`PASS ${result.filePath}: ${result.okCount}/${result.resultCount} tests Ok\n`);
        }

        if (options.githubActions) {
            const annotations = annotationForResult(result);
            for (const annotation of Array.isArray(annotations) ? annotations : [annotations]) {
                io.stdout.write(`${annotation}\n`);
            }
        }
    }

    io.stdout.write(`TOTAL ${totalOk}/${totalResults} tests Ok across ${results.length} file(s)\n`);
    return failed ? 1 : 0;
}

if (require.main === module) {
    process.exitCode = main();
}

module.exports = {
    parseLogoResultLine,
    readUtf8File,
    gradeLogoResultFile,
    gradeLogoResultFiles,
    escapeAnnotationValue,
    annotationForResult,
    parseArguments,
    main,
};
