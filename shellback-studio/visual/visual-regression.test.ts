import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { expect } from 'chai';
import pixelmatch from 'pixelmatch';
import { PNG } from 'pngjs';

const projectRoot = path.resolve(
  fileURLToPath(new URL('../../', import.meta.url)),
);
const baselineRoot = path.join(
  projectRoot,
  'test',
  'visual-baselines',
  'shellback-atom',
);
const currentRoot = path.join(
  projectRoot,
  'reports',
  'testcafe',
  'screenshots',
  'current',
  'shellback-atom',
);
const screenshots = [
  'desktop-default.png',
  'desktop-focused.png',
  'desktop-editing.png',
  'desktop-invalid.png',
  'mobile-default.png',
];

describe('Shellback atom visual regression', () => {
  for (const screenshot of screenshots) {
    it(`${screenshot} matches its reviewed baseline`, () => {
      const baselinePath = path.join(baselineRoot, screenshot);
      const currentPath = path.join(currentRoot, screenshot);
      const baseline = PNG.sync.read(fs.readFileSync(baselinePath));
      const current = PNG.sync.read(fs.readFileSync(currentPath));

      expect(current.width, `${screenshot} width`).to.equal(baseline.width);
      expect(current.height, `${screenshot} height`).to.equal(baseline.height);

      const diff = new Uint8Array(baseline.data.length);
      const differentPixels = pixelmatch(
        baseline.data,
        current.data,
        diff,
        baseline.width,
        baseline.height,
        { threshold: 0.1 },
      );
      const differenceRatio =
        differentPixels / (baseline.width * baseline.height);
      expect(differenceRatio, `${screenshot} changed pixels`).to.be.below(
        0.001,
      );
    });
  }
});

const rowBaselineRoot = path.join(
  projectRoot,
  'test',
  'visual-baselines',
  'shellback-ledger-row',
);
const rowCurrentRoot = path.join(
  projectRoot,
  'reports',
  'testcafe',
  'screenshots',
  'current',
  'shellback-ledger-row',
);
const rowScreenshots = [
  'desktop-default.png',
  'desktop-incompatible-target.png',
  'desktop-chunk-snap.png',
  'mobile-default.png',
];

describe('Shellback ledger row visual regression', () => {
  for (const screenshot of rowScreenshots) {
    it(`${screenshot} matches its reviewed baseline`, () => {
      const baseline = PNG.sync.read(
        fs.readFileSync(path.join(rowBaselineRoot, screenshot)),
      );
      const current = PNG.sync.read(
        fs.readFileSync(path.join(rowCurrentRoot, screenshot)),
      );

      expect(current.width, `${screenshot} width`).to.equal(baseline.width);
      expect(current.height, `${screenshot} height`).to.equal(baseline.height);

      const diff = new Uint8Array(baseline.data.length);
      const differentPixels = pixelmatch(
        baseline.data,
        current.data,
        diff,
        baseline.width,
        baseline.height,
        { threshold: 0.1 },
      );
      const differenceRatio =
        differentPixels / (baseline.width * baseline.height);
      expect(differenceRatio, `${screenshot} changed pixels`).to.be.below(
        0.001,
      );
    });
  }
});
