import {
  access,
  copyFile,
  mkdir,
  readFile,
  rm,
  stat,
  writeFile,
} from 'fs/promises';
import path from 'path';
import { fileURLToPath } from 'url';
import { build } from 'esbuild';

export interface BuildPagesOptions {
  mountPath: string;
  projectRoot: string;
  target: string;
  withRootIndex: boolean;
}

interface CommandLineOptions {
  mountPath: string;
  target: string;
  withRootIndex: boolean;
}

const demoEntries = [
  'shellback-atom-demo',
  'shellback-ledger-row-demo',
] as const;

const localReferencePattern = /(?:href|src)=["']([^"']+)["']/gu;
const bareImportPattern =
  /(?:from\s*|import\s*)["'](?:lit(?:\/[^"']*)?|@lit\/[^"']+)["']/u;

function assertSafeMountPath(mountPath: string): void {
  if (
    mountPath.length === 0 ||
    path.isAbsolute(mountPath) ||
    mountPath.split(/[\\/]/u).some(segment => segment === '..')
  ) {
    throw new Error('The demo mount path must be a non-empty relative path.');
  }
}

async function pathExists(filePath: string): Promise<boolean> {
  try {
    await access(filePath);
    return true;
  } catch (error) {
    if (error instanceof Error && 'code' in error && error.code === 'ENOENT') {
      return false;
    }
    throw error;
  }
}

async function copyDemoPage(
  source: string,
  destination: string,
  replacements: ReadonlyArray<readonly [string, string]>,
): Promise<void> {
  let contents = await readFile(source, 'utf8');
  for (const [from, to] of replacements) {
    contents = contents.replaceAll(from, to);
  }
  await mkdir(path.dirname(destination), { recursive: true });
  await writeFile(destination, contents);
}

async function verifyLocalReferences(htmlFile: string): Promise<void> {
  const contents = await readFile(htmlFile, 'utf8');
  await Promise.all(
    [...contents.matchAll(localReferencePattern)].map(async match => {
      const reference = match[1];
      const isExternal =
        reference.startsWith('#') ||
        reference.startsWith('data:') ||
        reference.startsWith('http:') ||
        reference.startsWith('https:') ||
        reference.startsWith('//');

      if (!isExternal) {
        const cleanReference = reference.split(/[?#]/u, 1)[0];
        if (cleanReference.length > 0) {
          if (cleanReference.startsWith('/')) {
            throw new Error(
              `Absolute local reference ${reference} in ${htmlFile} is not portable.`,
            );
          }

          const resolved = path.resolve(path.dirname(htmlFile), cleanReference);
          const referencedFile = await stat(resolved);
          if (!referencedFile.isFile() && !referencedFile.isDirectory()) {
            throw new Error(
              `Local reference ${reference} in ${htmlFile} is invalid.`,
            );
          }
        }
      }
    }),
  );
}

async function writeRootIndex(
  target: string,
  mountPath: string,
): Promise<void> {
  const indexFile = path.join(target, 'index.html');
  if (await pathExists(indexFile)) {
    return;
  }

  const mountedUrl = `./${mountPath.replaceAll(path.sep, '/')}/`;
  const contents = `<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta http-equiv="refresh" content="0; url=${mountedUrl}" />
    <title>Shellback Studio demos</title>
  </head>
  <body>
    <p><a href="${mountedUrl}">Open Shellback Studio demos</a>.</p>
  </body>
</html>
`;
  await writeFile(indexFile, contents);
}

export async function buildPages(options: BuildPagesOptions): Promise<void> {
  assertSafeMountPath(options.mountPath);

  const projectRoot = path.resolve(options.projectRoot);
  const target = path.resolve(options.target);
  const mount = path.resolve(target, options.mountPath);
  const relativeMount = path.relative(target, mount);
  if (
    relativeMount.length === 0 ||
    relativeMount.startsWith('..') ||
    path.isAbsolute(relativeMount)
  ) {
    throw new Error('The resolved demo mount must stay inside the target.');
  }

  await rm(mount, { recursive: true, force: true });
  await mkdir(path.join(mount, 'assets'), { recursive: true });

  const result = await build({
    absWorkingDir: projectRoot,
    bundle: true,
    entryNames: '[name]',
    entryPoints: Object.fromEntries(
      demoEntries.map(name => [
        name,
        path.join('demo', 'components', `${name}.ts`),
      ]),
    ),
    format: 'esm',
    logLevel: 'silent',
    metafile: true,
    minify: true,
    outdir: path.join(mount, 'assets'),
    platform: 'browser',
    sourcemap: true,
    target: ['es2021'],
  });

  const inputs = Object.keys(result.metafile.inputs);
  if (!inputs.some(input => input.includes('node_modules/lit/'))) {
    throw new Error('The Pages build did not bundle the Lit runtime.');
  }

  await copyFile(
    path.join(projectRoot, 'theme-colors.css'),
    path.join(mount, 'assets', 'theme-colors.css'),
  );
  await copyDemoPage(
    path.join(projectRoot, 'demo', 'index.html'),
    path.join(mount, 'index.html'),
    [],
  );

  const componentPages = ['shellback-atom', 'shellback-ledger-row'];
  await Promise.all(
    componentPages.map(async component => {
      await copyDemoPage(
        path.join(projectRoot, 'demo', 'components', `${component}.html`),
        path.join(mount, 'components', `${component}.html`),
        [
          ['../../theme-colors.css', '../assets/theme-colors.css'],
          [
            `../../dist/demo/components/${component}-demo.js`,
            `../assets/${component}-demo.js`,
          ],
        ],
      );
    }),
  );

  const pages = [
    path.join(mount, 'index.html'),
    ...componentPages.map(component =>
      path.join(mount, 'components', `${component}.html`),
    ),
  ];
  await Promise.all(pages.map(verifyLocalReferences));

  await Promise.all(
    demoEntries.map(async name => {
      const bundleFile = path.join(mount, 'assets', `${name}.js`);
      const bundle = await readFile(bundleFile, 'utf8');
      if (bareImportPattern.test(bundle)) {
        throw new Error(
          `The Pages bundle ${bundleFile} has a bare Lit import.`,
        );
      }
    }),
  );

  await writeFile(path.join(target, '.nojekyll'), '');
  if (options.withRootIndex) {
    await writeRootIndex(target, options.mountPath);
  }
}

function parseCommandLine(argv: string[]): CommandLineOptions {
  const options: CommandLineOptions = {
    mountPath: 'demos',
    target: path.resolve('pages'),
    withRootIndex: false,
  };

  let index = 0;
  while (index < argv.length) {
    const argument = argv[index];
    if (argument === '--root-index') {
      options.withRootIndex = true;
      index += 1;
    } else {
      if (argument !== '--mount' && argument !== '--target') {
        throw new Error(`Unknown Pages build option: ${argument}`);
      }

      const value = argv[index + 1];
      if (!value) {
        throw new Error(`The ${argument} option requires a value.`);
      }
      if (argument === '--mount') {
        options.mountPath = value;
      } else {
        options.target = path.resolve(value);
      }
      index += 2;
    }
  }

  return options;
}

async function main(): Promise<void> {
  const commandLine = parseCommandLine(process.argv.slice(2));
  const scriptDirectory = path.dirname(fileURLToPath(import.meta.url));
  await buildPages({
    ...commandLine,
    projectRoot: path.resolve(scriptDirectory, '../..'),
  });
  process.stdout.write(
    `Built Shellback demos in ${path.resolve(
      commandLine.target,
      commandLine.mountPath,
    )}\n`,
  );
}

if (
  process.argv[1] &&
  path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)
) {
  await main();
}

// Co-authored-by GitHub Copilot. Scope: Shellback Studio Pages staging script.
// Model: mai-code-2; reasoning-effort setting unavailable.
// Energy (kWh) and CO2: unavailable; no measured data or defensible
// estimation inputs available. Elapsed wall-clock time: 7m 41s
// (partial measured task interval).
