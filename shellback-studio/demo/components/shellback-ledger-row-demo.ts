import { ShellbackLedgerHunk } from '../../src/ShellbackLedgerHunk.js';
import {
  ShellbackLedgerRow,
  ShellbackLedgerRowNode,
} from '../../src/ShellbackLedgerRow.js';
import '../../src/shellback-ledger-hunk.js';
import '../../src/shellback-ledger-row.js';

const initialNodes: Record<string, ShellbackLedgerRowNode> = {
  definition: {
    id: 'definition-1',
    kind: 'define',
    fields: { name: 'poly', firstArgument: 'size', secondArgument: 'angle' },
    depth: 0,
  },
  repeat: {
    id: 'repeat-1',
    kind: 'repeat',
    fields: { count: '4' },
    depth: 1,
  },
  forward: {
    id: 'forward-1',
    kind: 'forward',
    fields: { amount: 'size' },
    depth: 2,
  },
  turn: {
    id: 'turn-1',
    kind: 'turn-right',
    fields: { angle: '90' },
    depth: 2,
  },
  say: {
    id: 'say-1',
    kind: 'say',
    fields: { text: 'Tortue, draw a shell! 🐢' },
    depth: 1,
  },
  endRepeat: {
    id: 'end-repeat-1',
    kind: 'end-repeat',
    fields: {},
    depth: 1,
  },
  endDefinition: {
    id: 'end-define-1',
    kind: 'end-define',
    fields: {},
    depth: 0,
  },
  hat: {
    id: 'green-flag-1',
    kind: 'hat-green-flag',
    fields: {},
    depth: 0,
  },
  readonly: {
    id: 'call-1',
    kind: 'call',
    fields: { name: 'poly', firstArgument: '80', secondArgument: '90' },
    depth: 1,
  },
  endHat: {
    id: 'end-hat-1',
    kind: 'end-hat',
    fields: {},
    depth: 0,
  },
};
const nodes = structuredClone(initialNodes);
let allReadonly = false;
let hierarchySelection = false;
let selectedHunkId: string | undefined;
let revision = 0;
let language = 'snapscript';

const main = document.querySelector<HTMLElement>('main')!;
const status = document.querySelector<HTMLElement>('#event-status')!;
const inspector = document.querySelector<HTMLElement>('#model-inspector')!;
const rowElements = [
  ...document.querySelectorAll<ShellbackLedgerRow>('shellback-ledger-row'),
];
const hunkElements = [
  ...document.querySelectorAll<ShellbackLedgerHunk>('shellback-ledger-hunk'),
];

function updateInspector(lastEvent: string): void {
  inspector.textContent = JSON.stringify(
    {
      revision,
      language,
      allReadonly,
      hierarchySelection,
      nodes,
      lastEvent,
    },
    null,
    2,
  );
}

function bindRows(): void {
  for (const row of rowElements) {
    const key = row.dataset.demoRow;
    if (!key) return;
    const node = nodes[key];
    row.node = node;
    row.depth = node.depth ?? 0;
    row.language = language as ShellbackLedgerRow['language'];
    row.readonly = allReadonly || key === 'readonly';
    row.hierarchySelection = hierarchySelection;
  }
}

function bindHunks(): void {
  const selectedRow = rowElements.find(row => row.selected);
  for (const hunk of hunkElements) {
    hunk.readonly = allReadonly;
    hunk.hierarchySelection = hierarchySelection;
    hunk.selected = hunk.nodeId === selectedHunkId;
    hunk.selectedLevel = 0;
    if (selectedRow && hunk.contains(selectedRow)) {
      let level = 1;
      let ancestor = selectedRow.parentElement;
      while (ancestor && ancestor !== hunk) {
        if (ancestor.localName === 'shellback-ledger-hunk') level += 1;
        ancestor = ancestor.parentElement;
      }
      hunk.selectedLevel = level;
    }
  }
}

function bindRowEvents(row: ShellbackLedgerRow): void {
  row.addEventListener('shellback-ledger-row-select', (event: Event) => {
    for (const candidate of rowElements) {
      candidate.selected = candidate === row && !candidate.selected;
    }
    selectedHunkId = undefined;
    bindHunks();
    status.textContent = `${event.type}: ${JSON.stringify((event as CustomEvent).detail)}`;
    updateInspector(event.type);
  });
  row.addEventListener('shellback-ledger-row-atom-commit', (event: Event) => {
    const sourceRow = event.currentTarget as ShellbackLedgerRow;
    const key = row.dataset.demoRow;
    const detail = (event as CustomEvent).detail as {
      field: string;
      value: string;
    };
    if (key) {
      nodes[key].fields[detail.field] = detail.value;
      revision += 1;
      sourceRow.node = structuredClone(nodes[key]);
    }
    status.textContent = `${event.type}: ${JSON.stringify((event as CustomEvent).detail)}`;
    updateInspector(event.type);
  });
  row.addEventListener('shellback-ledger-row-word-commit', (event: Event) => {
    const key = row.dataset.demoRow;
    const detail = (event as CustomEvent).detail as {
      language: ShellbackLedgerRow['language'];
      field: string;
      value: string;
    };
    if (key) {
      const tokens = nodes[key].wordTokens ?? {};
      tokens[detail.language] = {
        ...tokens[detail.language],
        [detail.field]: detail.value,
      };
      nodes[key].wordTokens = tokens;
      revision += 1;
      bindRows();
    }
    status.textContent = `${event.type}: ${JSON.stringify((event as CustomEvent).detail)}`;
    updateInspector(event.type);
  });
  row.addEventListener('shellback-ledger-row-word-swap', (event: Event) => {
    const detail = (event as CustomEvent).detail as {
      language: ShellbackLedgerRow['language'];
      sourceNodeId: string;
      sourceField: string;
      sourceValue: string;
      targetNodeId: string;
      targetField: string;
      targetValue: string;
    };
    const source = Object.values(nodes).find(
      node => node.id === detail.sourceNodeId,
    );
    const target = Object.values(nodes).find(
      node => node.id === detail.targetNodeId,
    );
    if (source && target) {
      const sourceTokens = source.wordTokens ?? {};
      const targetTokens = target.wordTokens ?? {};
      sourceTokens[detail.language] = {
        ...sourceTokens[detail.language],
        [detail.sourceField]: detail.sourceValue,
      };
      targetTokens[detail.language] = {
        ...targetTokens[detail.language],
        [detail.targetField]: detail.targetValue,
      };
      source.wordTokens = sourceTokens;
      target.wordTokens = targetTokens;
      revision += 1;
      bindRows();
    }
    status.textContent = `${event.type}: ${JSON.stringify((event as CustomEvent).detail)}`;
    updateInspector(event.type);
  });
  row.addEventListener(
    'shellback-ledger-row-word-drop-rejected',
    (event: Event) => {
      status.textContent = `${event.type}: ${JSON.stringify((event as CustomEvent).detail)}`;
      updateInspector(event.type);
    },
  );
  row.addEventListener(
    'shellback-ledger-row-word-drag-start',
    (event: Event) => {
      status.textContent = `${event.type}: ${JSON.stringify((event as CustomEvent).detail)}`;
      updateInspector(event.type);
    },
  );
  row.addEventListener(
    'shellback-ledger-row-line-drag-start',
    (event: Event) => {
      status.textContent = `${event.type}: ${JSON.stringify((event as CustomEvent).detail)}`;
      updateInspector(event.type);
    },
  );
}

for (const row of rowElements) {
  bindRowEvents(row);
}

function bindHunkEvents(hunk: ShellbackLedgerHunk): void {
  hunk.addEventListener('shellback-ledger-hunk-select', event => {
    event.stopPropagation();
    const { detail } = event as CustomEvent<{ nodeId: string }>;
    for (const row of rowElements) {
      row.selected = false;
    }
    selectedHunkId =
      selectedHunkId === detail.nodeId ? undefined : detail.nodeId;
    bindHunks();
    status.textContent = `${event.type}: ${JSON.stringify(detail)}`;
    updateInspector(event.type);
  });
  hunk.addEventListener('shellback-ledger-hunk-chunk-drag-start', event => {
    status.textContent = `${event.type}: ${JSON.stringify((event as CustomEvent).detail)}`;
    updateInspector(event.type);
  });
}

for (const hunk of hunkElements) {
  bindHunkEvents(hunk);
}

document
  .querySelector<HTMLSelectElement>('#language')!
  .addEventListener('change', event => {
    language = (event.currentTarget as HTMLSelectElement).value;
    bindRows();
    status.textContent = `projection: ${language}`;
    updateInspector('projection-change');
  });

document
  .querySelector<HTMLSelectElement>('#word-target')!
  .addEventListener('change', event => {
    const repeat = document.querySelector<ShellbackLedgerRow>(
      '[data-demo-row="repeat"]',
    )!;
    repeat.wordTarget = (event.currentTarget as HTMLSelectElement).value as
      'none' | 'compatible' | 'incompatible';
    status.textContent = `word target preview: ${repeat.wordTarget}`;
    updateInspector('word-target-preview');
  });

document
  .querySelector<HTMLSelectElement>('#chunk-snap')!
  .addEventListener('change', event => {
    const hunk = document.querySelector<ShellbackLedgerHunk>(
      '[data-demo-hunk="repeat"]',
    )!;
    hunk.snapState = (event.currentTarget as HTMLSelectElement).value as
      'none' | 'valid' | 'invalid';
    status.textContent = `chunk snap preview: ${hunk.snapState}`;
    updateInspector('chunk-snap-preview');
  });

document
  .querySelector<HTMLButtonElement>('#toggle-readonly')!
  .addEventListener('click', () => {
    allReadonly = !allReadonly;
    bindRows();
    bindHunks();
    status.textContent = `read-only: ${allReadonly}`;
    updateInspector('readonly-toggle');
  });

document
  .querySelector<HTMLInputElement>('#hierarchy-selection')!
  .addEventListener('change', event => {
    hierarchySelection = (event.currentTarget as HTMLInputElement).checked;
    bindRows();
    bindHunks();
    status.textContent = `Hierarchy selection: ${hierarchySelection ? 'on' : 'off'}`;
    updateInspector('hierarchy-selection');
  });

document
  .querySelector<HTMLButtonElement>('#reset-demo')!
  .addEventListener('click', () => {
    Object.assign(nodes, structuredClone(initialNodes));
    allReadonly = false;
    hierarchySelection = false;
    selectedHunkId = undefined;
    language = 'snapscript';
    revision += 1;
    document.querySelector<HTMLSelectElement>('#language')!.value = language;
    document.querySelector<HTMLSelectElement>('#word-target')!.value = 'none';
    document.querySelector<HTMLSelectElement>('#chunk-snap')!.value = 'none';
    document.querySelector<HTMLInputElement>('#hierarchy-selection')!.checked =
      false;
    bindRows();
    for (const row of rowElements) {
      row.wordTarget = 'none';
      row.selected = row.dataset.demoRow === 'repeat';
    }
    for (const hunk of hunkElements) {
      hunk.snapState = 'none';
    }
    bindHunks();
    status.textContent = 'reset: mock rows restored';
    updateInspector('reset');
  });

bindRows();
bindHunks();
updateInspector('model');
main.dataset.ready = 'true';
