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
const readLedgerButton =
  document.querySelector<HTMLButtonElement>('#read-ledger')!;
const pauseLedgerButton =
  document.querySelector<HTMLButtonElement>('#pause-ledger')!;
const stopLedgerButton =
  document.querySelector<HTMLButtonElement>('#stop-ledger')!;
const speakLineNumbers = document.querySelector<HTMLInputElement>(
  '#speak-line-numbers',
)!;
const speechStatus = document.querySelector<HTMLElement>('#speech-status')!;
let speechRun = 0;
let speechPaused = false;
let speechVoices: ReturnType<
  typeof window.speechSynthesis.getVoices
>[number][] = [];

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

function speechRows(): ShellbackLedgerRow[] {
  const selectedHunk = hunkElements.find(hunk => hunk.selected);
  if (selectedHunk) {
    return rowElements.filter(row => selectedHunk.contains(row));
  }
  const selectedRow = rowElements.find(row => row.selected);
  return selectedRow ? [selectedRow] : rowElements;
}

function speechLines(): string[] {
  return speechRows().map(row => {
    const code = row.getAttribute('aria-label') ?? '';
    if (!speakLineNumbers.checked) return code;
    const lineNumber = row.lineNumber.toString();
    return `Line ${lineNumber}, ${code}`;
  });
}

function speechSupported(): boolean {
  return 'speechSynthesis' in window && 'SpeechSynthesisUtterance' in window;
}

function refreshSpeechVoices(): void {
  if (speechSupported()) {
    speechVoices = window.speechSynthesis.getVoices();
  }
}

function preferredSpeechVoice():
  ReturnType<typeof window.speechSynthesis.getVoices>[number] | undefined {
  const locale = (navigator.language || 'en').toLowerCase();
  return (
    speechVoices.find(
      voice =>
        voice.localService &&
        voice.lang.toLowerCase() === locale &&
        voice.default,
    ) ??
    speechVoices.find(
      voice =>
        voice.localService &&
        voice.lang.toLowerCase().startsWith(locale.split('-')[0]),
    ) ??
    speechVoices.find(voice => voice.default) ??
    speechVoices[0]
  );
}

function updateSpeechButtons(active: boolean): void {
  pauseLedgerButton.disabled = !active;
  stopLedgerButton.disabled = !active;
  pauseLedgerButton.textContent = speechPaused ? 'Resume' : 'Pause';
}

function stopSpeech(message = 'Speech stopped.'): void {
  speechRun += 1;
  if (speechSupported()) window.speechSynthesis.cancel();
  speechStatus.dataset.lines = '[]';
  speechPaused = false;
  updateSpeechButtons(false);
  speechStatus.textContent = message;
}

function enqueueSpeechLine(
  text: string,
  index: number,
  lineCount: number,
  run: number,
): void {
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = navigator.language || 'en';
  utterance.rate = 1;
  utterance.voice = preferredSpeechVoice() ?? null;
  utterance.onstart = () => {
    if (run === speechRun) {
      speechStatus.textContent = `Reading line ${index + 1} of ${lineCount}.`;
    }
  };
  utterance.onend = () => {
    if (run === speechRun && index === lineCount - 1) {
      speechPaused = false;
      updateSpeechButtons(false);
      speechStatus.textContent = 'Ledger reading complete.';
    }
  };
  utterance.onerror = event => {
    if (
      run === speechRun &&
      event.error !== 'canceled' &&
      event.error !== 'interrupted'
    ) {
      speechPaused = false;
      updateSpeechButtons(false);
      speechStatus.textContent =
        event.error === 'synthesis-failed'
          ? 'Speech synthesis failed. Install or enable a system voice in your browser or operating system.'
          : `Speech error: ${event.error}.`;
    }
  };
  window.speechSynthesis.speak(utterance);
}

function startSpeech(lines: string[], run: number): void {
  speechPaused = false;
  window.speechSynthesis.cancel();
  speechStatus.dataset.lines = JSON.stringify(lines);
  main.dispatchEvent(
    new CustomEvent('shellback-ledger-speech-start', {
      bubbles: true,
      detail: { lines: [...lines] },
    }),
  );
  updateSpeechButtons(true);
  speechStatus.textContent = `Reading ${lines.length} ${lines.length === 1 ? 'line' : 'lines'}.`;

  for (const [index, text] of lines.entries()) {
    enqueueSpeechLine(text, index, lines.length, run);
  }
}

function readLedger(): void {
  if (!speechSupported()) {
    speechStatus.textContent =
      'Speech synthesis is not supported by this browser.';
    return;
  }
  const lines = speechLines();
  if (lines.length === 0) {
    speechStatus.textContent = 'There is no Ledger code to read.';
    return;
  }

  speechRun += 1;
  const run = speechRun;
  refreshSpeechVoices();
  if (speechVoices.length > 0) {
    window.speechSynthesis.cancel();
    window.speechSynthesis.resume();
    startSpeech(lines, run);
    return;
  }

  updateSpeechButtons(false);
  speechStatus.textContent =
    'No system speech voice is available. Install or enable one in your browser or operating system, then try again.';
}

if (speechSupported()) {
  refreshSpeechVoices();
  window.speechSynthesis.addEventListener('voiceschanged', refreshSpeechVoices);
}

readLedgerButton.addEventListener('click', readLedger);
pauseLedgerButton.addEventListener('click', () => {
  if (!speechSupported()) return;
  if (speechPaused) {
    window.speechSynthesis.resume();
    speechPaused = false;
    speechStatus.textContent = 'Reading resumed.';
  } else {
    window.speechSynthesis.pause();
    speechPaused = true;
    speechStatus.textContent = 'Reading paused.';
  }
  updateSpeechButtons(true);
});
stopLedgerButton.addEventListener('click', () => stopSpeech());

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
    stopSpeech('Speech reader reset.');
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
