import { expect } from 'chai';
import { ShellbackAtom } from '../src/ShellbackAtom.js';
import {
  ShellbackLedgerRow,
  ShellbackLedgerRowNode,
  validateShellbackLedgerWordSwap,
  validateShellbackLedgerWordTokens,
} from '../src/ShellbackLedgerRow.js';
import '../src/shellback-atom.js';
import '../src/shellback-ledger-row.js';

describe('ShellbackLedgerRow', () => {
  const repeatNode: ShellbackLedgerRowNode = {
    id: 'repeat-1',
    kind: 'repeat',
    fields: { count: '4' },
  };

  async function createRow(
    properties: Partial<ShellbackLedgerRow> = {},
  ): Promise<ShellbackLedgerRow> {
    const row = document.createElement(
      'shellback-ledger-row',
    ) as ShellbackLedgerRow;
    row.node = properties.node ?? repeatNode;
    row.language = properties.language ?? 'snapscript';
    row.depth = properties.depth ?? 0;
    row.lineNumber = properties.lineNumber ?? 1;
    row.selected = properties.selected ?? false;
    row.readonly = properties.readonly ?? false;
    row.wordTarget = properties.wordTarget ?? 'none';
    document.body.append(row);
    await row.updateComplete;
    return row;
  }

  function oneEvent(target: EventTarget, name: string): Promise<Event> {
    return new Promise(resolve => {
      target.addEventListener(name, resolve, { once: true });
    });
  }

  it('is a focusable semantic tree item bound to a node', async () => {
    const row = await createRow({ depth: 2, lineNumber: 7, selected: true });

    expect(row.getAttribute('role')).to.equal('treeitem');
    expect(row.getAttribute('aria-level')).to.equal('3');
    expect(row.getAttribute('aria-posinset')).to.equal('7');
    expect(row.getAttribute('aria-selected')).to.equal('true');
    expect(row.tabIndex).to.equal(0);
    expect(row.dataset.nodeId).to.equal('repeat-1');
  });

  it('renders an editable atom from the node field', async () => {
    const row = await createRow();
    const atom = row.querySelector<ShellbackAtom>('shellback-atom')!;

    expect(atom.value).to.equal('4');
    expect(atom.kind).to.equal('number');
    expect(atom.label).to.equal('Repeat count');
    expect(row.textContent).to.include('repeat');
    expect(row.textContent).not.to.include('times');
    expect(row.getAttribute('aria-label')).to.equal('repeat 4');
  });

  it('renders SnapScript without punctuation and uses to for definitions', async () => {
    const row = await createRow({
      node: {
        id: 'definition-1',
        kind: 'define',
        fields: {
          name: 'poly',
          firstArgument: 'size',
          secondArgument: 'angle',
        },
      },
    });

    const expression = row.querySelector('.row-expression')!;
    expect(expression.querySelector('.keyword')!.textContent).not.to.equal(
      'define',
    );
    expect(expression.querySelectorAll('.punctuation')).to.have.length(0);
    expect(expression.querySelector('.keyword')!.textContent?.trim()).to.equal(
      'to',
    );
    expect(row.getAttribute('aria-label')).to.equal(
      'to poly of size with angle',
    );
  });

  it('validates words against each projection without inventing SnapScript punctuation', () => {
    const call: ShellbackLedgerRowNode = {
      id: 'call-1',
      kind: 'call',
      fields: {
        name: 'poly',
        firstArgument: '80',
        secondArgument: '90',
      },
    };

    expect(
      validateShellbackLedgerWordTokens(call, 'snapscript', {}).valid,
    ).to.equal(true);
    expect(
      validateShellbackLedgerWordTokens(call, 'sexpr', {
        'punctuation-open': '(',
      }).valid,
    ).to.equal(true);
  });

  it('accepts swaps only when both resulting rows remain syntactically valid', () => {
    const forward: ShellbackLedgerRowNode = {
      id: 'forward-1',
      kind: 'forward',
      fields: { amount: '10' },
      wordTokens: { logo: { verb: 'fd' } },
    };
    const forwardAlias: ShellbackLedgerRowNode = {
      id: 'forward-2',
      kind: 'forward',
      fields: { amount: '20' },
      wordTokens: { logo: { verb: 'forward' } },
    };
    const repeat: ShellbackLedgerRowNode = {
      id: 'repeat-1',
      kind: 'repeat',
      fields: { count: '4' },
      wordTokens: {
        logo: { verb: 'repeat', 'punctuation-open': '[' },
      },
    };

    expect(
      validateShellbackLedgerWordSwap(
        forward,
        'logo',
        'verb',
        forwardAlias,
        'logo',
        'verb',
      ),
    ).to.deep.equal({
      valid: true,
      sourceValue: 'fd',
      targetValue: 'forward',
    });
    expect(
      validateShellbackLedgerWordSwap(
        forward,
        'logo',
        'verb',
        repeat,
        'logo',
        'verb',
      ).valid,
    ).to.equal(false);
  });

  it('forwards atom commits with node and field identity', async () => {
    const row = await createRow();
    const atom = row.querySelector<ShellbackAtom>('shellback-atom')!;
    const commit = oneEvent(row, 'shellback-ledger-row-atom-commit');

    atom.dispatchEvent(
      new window.CustomEvent('shellback-atom-commit', {
        bubbles: true,
        composed: true,
        detail: {
          label: 'Repeat count',
          kind: 'number',
          previousValue: '4',
          value: '8',
        },
      }),
    );

    expect(((await commit) as CustomEvent).detail).to.deep.equal({
      nodeId: 'repeat-1',
      field: 'count',
      label: 'Repeat count',
      kind: 'number',
      previousValue: '4',
      value: '8',
    });
  });

  it('does not swallow the row while an atom is edited', async () => {
    const row = await createRow();
    const select = oneEvent(row, 'shellback-ledger-row-select');
    const atom = row.querySelector<ShellbackAtom>('shellback-atom')!;

    atom.dispatchEvent(
      new window.CustomEvent('shellback-atom-edit-start', {
        bubbles: true,
        composed: true,
        detail: {
          label: 'Repeat count',
          kind: 'number',
          value: '4',
        },
      }),
    );
    atom.dispatchEvent(
      new window.MouseEvent('click', { bubbles: true, composed: true }),
    );
    row.dispatchEvent(
      new window.KeyboardEvent('keydown', {
        key: 'Enter',
        bubbles: true,
        composed: true,
      }),
    );

    expect(((await select) as CustomEvent).detail).to.deep.equal({
      nodeId: 'repeat-1',
    });
  });

  it('makes nested atoms read-only with the row', async () => {
    const row = await createRow({ readonly: true });
    const atom = row.querySelector<ShellbackAtom>('shellback-atom')!;

    expect(atom.readonly).to.equal(true);
    expect(atom.querySelector('button')!.disabled).to.equal(true);
  });

  it('exposes compatible and incompatible word targets', async () => {
    const row = await createRow({
      wordTarget: 'compatible',
    });

    expect(row.querySelector('.chunk-handle')).to.equal(null);
    expect(row.getAttribute('data-word-target')).to.equal('compatible');
  });

  it('forwards atom drag intent with node and field identity', async () => {
    const row = await createRow();
    const atom = row.querySelector<ShellbackAtom>('shellback-atom')!;
    const drag = oneEvent(row, 'shellback-ledger-row-word-drag-start');

    atom.dispatchEvent(
      new window.CustomEvent('shellback-atom-drag-start', {
        bubbles: true,
        composed: true,
        detail: {
          label: 'Repeat count',
          kind: 'number',
          value: '4',
          clientX: 20,
          clientY: 30,
        },
      }),
    );

    expect(((await drag) as CustomEvent).detail).to.deep.equal({
      nodeId: 'repeat-1',
      field: 'count',
      label: 'Repeat count',
      kind: 'number',
      value: '4',
      clientX: 20,
      clientY: 30,
    });
  });

  it('uses line-number gutters for single Ledger lines', async () => {
    const containerRow = await createRow();
    const containerEvent = oneEvent(
      containerRow,
      'shellback-ledger-row-line-drag-start',
    );
    const containerTarget =
      containerRow.querySelector<HTMLButtonElement>('.line-drag-target')!;
    expect(containerTarget.getAttribute('data-drag-kind')).to.equal('line');
    expect(containerTarget.getAttribute('aria-label')).to.include('line');
    containerTarget.dispatchEvent(
      new window.KeyboardEvent('keydown', {
        key: 'Enter',
        bubbles: true,
        composed: true,
      }),
    );
    expect(((await containerEvent) as CustomEvent).detail.nodeId).to.equal(
      'repeat-1',
    );

    const lineRow = await createRow({
      node: {
        id: 'forward-1',
        kind: 'forward',
        fields: { amount: 'size' },
      },
    });
    const lineEvent = oneEvent(lineRow, 'shellback-ledger-row-line-drag-start');
    const lineTarget =
      lineRow.querySelector<HTMLButtonElement>('.line-drag-target')!;
    expect(lineTarget.getAttribute('data-drag-kind')).to.equal('line');
    expect(lineTarget.getAttribute('aria-label')).to.include('line');
    lineTarget.dispatchEvent(
      new window.KeyboardEvent('keydown', {
        key: 'Enter',
        bubbles: true,
        composed: true,
      }),
    );
    expect(((await lineEvent) as CustomEvent).detail.nodeId).to.equal(
      'forward-1',
    );
  });
});
