import { ShellbackAtom } from '../../src/ShellbackAtom.js';
import '../../src/shellback-atom.js';

interface ShellbackAtomCommitDetail {
  label: string;
  kind: 'number' | 'identifier' | 'text';
  previousValue: string;
  value: string;
}

type AtomEventName =
  | 'shellback-atom-edit-start'
  | 'shellback-atom-commit'
  | 'shellback-atom-cancel';

const initialModel: Record<string, string> = {
  'repeat-count': '4',
  'procedure-name': 'tortuga_海',
  message: 'Tortue, draw a shell! 🐢',
  long: 'north_eastern_sea_turtle_route',
  readonly: 'n_repeat_1',
  invalid: '-12',
};
const model = { ...initialModel };
const main = document.querySelector<HTMLElement>('main');
const status = document.querySelector<HTMLElement>('#event-status');
const inspector = document.querySelector<HTMLElement>('#model-inspector');
let revision = 0;

function required<T>(value: T | null, name: string): T {
  if (value === null) throw new Error(`Missing demo element: ${name}`);
  return value;
}

const demoMain = required(main, 'main');
const demoStatus = required(status, '#event-status');
const demoInspector = required(inspector, '#model-inspector');

function updateInspector(eventName = 'model'): void {
  demoInspector.textContent = JSON.stringify(
    { revision, model, lastEvent: eventName },
    null,
    2,
  );
}

function showEvent(event: Event): void {
  const atom = event.currentTarget as ShellbackAtom;
  const { detail } = event as CustomEvent;
  demoStatus.textContent = `${event.type}: ${JSON.stringify(detail)}`;
  updateInspector(event.type);
  if (event.type === 'shellback-atom-commit') {
    const commit = detail as ShellbackAtomCommitDetail;
    const { atomId } = atom.dataset;
    if (!atomId) throw new Error('Committed atom is missing data-atom-id');
    model[atomId] = commit.value;
    revision += 1;
    atom.value = commit.value;
    updateInspector(event.type);
  }
}

const atomEventNames: AtomEventName[] = [
  'shellback-atom-edit-start',
  'shellback-atom-commit',
  'shellback-atom-cancel',
];
for (const atom of document.querySelectorAll<ShellbackAtom>('shellback-atom')) {
  for (const eventName of atomEventNames) {
    atom.addEventListener(eventName, showEvent);
  }
}

required(
  document.querySelector<HTMLButtonElement>('#external-update'),
  '#external-update',
).addEventListener('click', () => {
  const atom = required(
    document.querySelector<ShellbackAtom>('[data-atom-id="repeat-count"]'),
    'repeat-count atom',
  );
  model['repeat-count'] = '8';
  revision += 1;
  atom.value = '8';
  demoStatus.textContent = 'host property update: repeat count is 8';
  updateInspector('host-property-update');
});

required(
  document.querySelector<HTMLButtonElement>('#reset-demo'),
  '#reset-demo',
).addEventListener('click', () => {
  Object.assign(model, initialModel);
  revision += 1;
  for (const atom of document.querySelectorAll<ShellbackAtom>(
    'shellback-atom',
  )) {
    const { atomId } = atom.dataset;
    if (atomId) atom.value = model[atomId];
  }
  demoStatus.textContent = 'host reset: mock data restored';
  updateInspector('host-reset');
});

required(
  document.querySelector<HTMLButtonElement>('#toggle-invalid'),
  '#toggle-invalid',
).addEventListener('click', () => {
  const atom = required(
    document.querySelector<ShellbackAtom>('[data-atom-id="invalid"]'),
    'invalid atom',
  );
  atom.invalid = !atom.invalid;
  atom.invalidMessage = atom.invalid ? 'Angle must be between 0 and 360.' : '';
  demoStatus.textContent = atom.invalid
    ? 'host validation: angle is invalid'
    : 'host validation: angle is valid';
  updateInspector('host-validation');
});

updateInspector();
demoMain.dataset.ready = 'true';
