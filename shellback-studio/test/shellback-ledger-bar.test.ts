import { expect } from 'chai';
import { ShellbackLedgerBar } from '../src/ShellbackLedgerBar.js';
import '../src/shellback-ledger-bar.js';

describe('ShellbackLedgerBar', () => {
  async function createBar(): Promise<ShellbackLedgerBar> {
    const bar = document.createElement(
      'shellback-ledger-bar',
    ) as ShellbackLedgerBar;
    bar.nodeId = 'repeat-1';
    bar.label = 'repeat 4';
    bar.rail = 'control';
    document.body.append(bar);
    await bar.updateComplete;
    return bar;
  }

  it('is a semantic 44px chunk target with a non-color cue', async () => {
    const bar = await createBar();
    const hitTarget = bar.querySelector<HTMLElement>('.bar-hit-target')!;

    expect(hitTarget.tagName).to.equal('BUTTON');
    expect(hitTarget.getAttribute('aria-label')).to.include('chunk');
    expect(hitTarget.querySelector('.bar-thumb')).to.equal(null);
    expect(hitTarget.querySelector('.bar-stroke')).not.to.equal(null);
    expect(hitTarget.textContent).not.to.include('↕');
    expect(bar.getAttribute('rail')).to.equal('control');
  });

  it('emits a chunk drag intent from keyboard activation', async () => {
    const bar = await createBar();
    const hitTarget = bar.querySelector<HTMLElement>('.bar-hit-target')!;
    const event = new Promise<CustomEvent>(resolve => {
      bar.addEventListener(
        'shellback-ledger-bar-chunk-drag-start',
        value => resolve(value as CustomEvent),
        { once: true },
      );
    });

    hitTarget.dispatchEvent(
      new window.KeyboardEvent('keydown', {
        key: 'Enter',
        bubbles: true,
        composed: true,
      }),
    );

    expect((await event).detail).to.deep.equal({
      nodeId: 'repeat-1',
      label: 'repeat 4',
      scope: 'connected-bar',
      clientX: 0,
      clientY: 0,
    });
  });

  it('emits a select intent from a click', async () => {
    const bar = await createBar();
    const hitTarget = bar.querySelector<HTMLElement>('.bar-hit-target')!;
    const event = new Promise<CustomEvent>(resolve => {
      bar.addEventListener(
        'shellback-ledger-bar-select',
        value => resolve(value as CustomEvent),
        { once: true },
      );
    });

    hitTarget.click();

    expect((await event).detail).to.deep.equal({
      nodeId: 'repeat-1',
      label: 'repeat 4',
    });
  });
});
