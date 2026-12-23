import { expect } from 'chai';
import { ShellbackLedgerHunk } from '../src/ShellbackLedgerHunk.js';
import '../src/shellback-ledger-hunk.js';

describe('ShellbackLedgerHunk', () => {
  async function createHunk(): Promise<ShellbackLedgerHunk> {
    const hunk = document.createElement(
      'shellback-ledger-hunk',
    ) as ShellbackLedgerHunk;
    hunk.nodeId = 'repeat-1';
    hunk.label = 'repeat 4';
    hunk.rail = 'control';
    const row = document.createElement('div');
    row.textContent = 'repeat 4';
    hunk.append(row);
    document.body.append(hunk);
    await hunk.updateComplete;
    return hunk;
  }

  it('renders one bar beside slotted nested content', async () => {
    const hunk = await createHunk();
    const bar = hunk.shadowRoot!.querySelector('shellback-ledger-bar');
    const slot = hunk.shadowRoot!.querySelector('slot');

    expect(bar).not.to.equal(null);
    expect(slot).not.to.equal(null);
    expect(hunk.getAttribute('role')).to.equal('group');
    expect(hunk.getAttribute('aria-label')).to.equal('Chunk repeat 4');
  });

  it('forwards bar intents as hunk-owned chunk events', async () => {
    const hunk = await createHunk();
    const event = new Promise<CustomEvent>(resolve => {
      hunk.addEventListener(
        'shellback-ledger-hunk-chunk-drag-start',
        value => resolve(value as CustomEvent),
        { once: true },
      );
    });
    const bar = hunk.shadowRoot!.querySelector('shellback-ledger-bar')!;

    bar.dispatchEvent(
      new window.CustomEvent('shellback-ledger-bar-chunk-drag-start', {
        bubbles: true,
        composed: true,
        detail: {
          nodeId: 'repeat-1',
          label: 'repeat 4',
          scope: 'connected-bar',
          clientX: 10,
          clientY: 20,
        },
      }),
    );

    expect((await event).detail.nodeId).to.equal('repeat-1');
  });

  it('reflects its selected ancestry level for hierarchical cues', async () => {
    const hunk = await createHunk();
    hunk.selectedLevel = 2;
    await hunk.updateComplete;

    expect(hunk.getAttribute('selection-level')).to.equal('2');
  });

  it('forwards bar selection as hunk-owned intent', async () => {
    const hunk = await createHunk();
    const event = new Promise<CustomEvent>(resolve => {
      hunk.addEventListener(
        'shellback-ledger-hunk-select',
        value => resolve(value as CustomEvent),
        { once: true },
      );
    });
    const bar = hunk.shadowRoot!.querySelector('shellback-ledger-bar')!;

    bar.dispatchEvent(
      new window.CustomEvent('shellback-ledger-bar-select', {
        bubbles: true,
        composed: true,
        detail: { nodeId: 'repeat-1', label: 'repeat 4' },
      }),
    );

    expect((await event).detail.nodeId).to.equal('repeat-1');
  });
});
