import { mkdtemp, readFile, rm, stat, writeFile } from 'fs/promises';
import { tmpdir } from 'os';
import path from 'path';
import { fileURLToPath } from 'url';
import { expect } from 'chai';
import { buildPages } from '../scripts/build-pages.js';

const projectRoot = path.resolve(
  fileURLToPath(new URL('../../', import.meta.url)),
);

describe('GitHub Pages build', () => {
  it('stages self-contained demos without replacing an existing app root', async () => {
    const target = await mkdtemp(path.join(tmpdir(), 'shellback-pages-'));

    try {
      const appIndex = '<!doctype html><h1>Future app</h1>\n';
      await writeFile(path.join(target, 'index.html'), appIndex);

      await buildPages({
        mountPath: 'demos',
        projectRoot,
        target,
        withRootIndex: false,
      });

      expect(await readFile(path.join(target, 'index.html'), 'utf8')).to.equal(
        appIndex,
      );

      const atomPage = path.join(
        target,
        'demos',
        'components',
        'shellback-atom.html',
      );
      const rowPage = path.join(
        target,
        'demos',
        'components',
        'shellback-ledger-row.html',
      );
      const atomBundle = path.join(
        target,
        'demos',
        'assets',
        'shellback-atom-demo.js',
      );
      const rowBundle = path.join(
        target,
        'demos',
        'assets',
        'shellback-ledger-row-demo.js',
      );

      expect((await stat(atomPage)).isFile()).to.equal(true);
      expect((await stat(rowPage)).isFile()).to.equal(true);
      expect((await stat(atomBundle)).isFile()).to.equal(true);
      expect((await stat(rowBundle)).isFile()).to.equal(true);
      expect(await readFile(path.join(target, '.nojekyll'), 'utf8')).to.equal(
        '',
      );

      const pageHtml = await readFile(rowPage, 'utf8');
      expect(pageHtml).to.include('../assets/theme-colors.css');
      expect(pageHtml).to.include('../assets/shellback-ledger-row-demo.js');
      expect(pageHtml).not.to.include('/dist/');

      const bundle = await readFile(rowBundle, 'utf8');
      expect(bundle).not.to.match(/from\s+["']lit(?:\/[^"']*)?["']/);
    } finally {
      await rm(target, { recursive: true, force: true });
    }
  });

  it('creates a temporary root link when the demos are the whole site', async () => {
    const target = await mkdtemp(path.join(tmpdir(), 'shellback-pages-'));

    try {
      await buildPages({
        mountPath: 'demos',
        projectRoot,
        target,
        withRootIndex: true,
      });

      const rootIndex = await readFile(path.join(target, 'index.html'), 'utf8');
      expect(rootIndex).to.include('demos/');
      expect(rootIndex).to.include('Shellback Studio demos');
    } finally {
      await rm(target, { recursive: true, force: true });
    }
  });
});

// Co-authored-by GitHub Copilot. Scope: Shellback Studio Pages build tests.
// Model: mai-code-2; reasoning-effort setting unavailable.
// Energy (kWh) and CO2: unavailable; no measured data or defensible
// estimation inputs available. Elapsed wall-clock time: 7m 41s
// (partial measured task interval).
