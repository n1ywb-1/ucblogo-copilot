import { expect } from 'chai';
import { ShellbackAtom } from '../src/ShellbackAtom.js';
import '../src/shellback-atom.js';

describe('ShellbackAtom', () => {
  function oneEvent(target: EventTarget, name: string): Promise<Event> {
    return new Promise(resolve => {
      target.addEventListener(name, resolve, { once: true });
    });
  }

  async function createAtom(
    properties: Partial<ShellbackAtom> = {},
  ): Promise<ShellbackAtom> {
    const atom = document.createElement('shellback-atom') as ShellbackAtom;
    atom.value = properties.value ?? '4';
    atom.kind = properties.kind ?? 'number';
    atom.label = properties.label ?? 'Repeat count';
    atom.readonly = properties.readonly ?? false;
    atom.invalid = properties.invalid ?? false;
    atom.invalidMessage = properties.invalidMessage ?? '';
    document.body.append(atom);
    await atom.updateComplete;
    return atom;
  }

  function setInputValue(input: HTMLInputElement, value: string): void {
    const target = input;
    target.value = value;
    target.dispatchEvent(new window.Event('input', { bubbles: true }));
  }

  it('renders the controlled value and an accessible label', async () => {
    const atom = await createAtom();
    const button = atom.querySelector('button')!;

    expect(button.textContent?.trim()).to.equal('4');
    expect(button.getAttribute('aria-label')).to.equal('Repeat count: 4');
    expect(button.getAttribute('aria-live')).to.equal(null);
  });

  it('supports Unicode text and identifiers', async () => {
    const atom = await createAtom({
      kind: 'identifier',
      label: 'Procedure name',
      value: 'tortuga_海',
    });

    atom
      .querySelector('button')!
      .dispatchEvent(
        new MouseEvent('dblclick', { bubbles: true, composed: true }),
      );
    await atom.updateComplete;
    const input = atom.querySelector('input')!;
    setInputValue(input, 'côte_海');
    const commit = oneEvent(atom, 'shellback-atom-commit');
    input.dispatchEvent(
      new KeyboardEvent('keydown', {
        key: 'Enter',
        bubbles: true,
        composed: true,
      }),
    );

    expect(((await commit) as CustomEvent).detail.value).to.equal('côte_海');
  });

  it('starts editing on Enter and reports the original value', async () => {
    const atom = await createAtom();
    const editStart = oneEvent(atom, 'shellback-atom-edit-start');

    atom.querySelector('button')!.dispatchEvent(
      new KeyboardEvent('keydown', {
        key: 'Enter',
        bubbles: true,
        composed: true,
      }),
    );

    const event = await editStart;
    await atom.updateComplete;

    expect((atom.querySelector('input') as HTMLInputElement).value).to.equal(
      '4',
    );
    expect((event as CustomEvent).detail).to.deep.equal({
      label: 'Repeat count',
      kind: 'number',
      value: '4',
    });
    expect(atom.hasAttribute('editing')).to.equal(true);
  });

  it('requests a commit without mutating its controlled value', async () => {
    const atom = await createAtom();
    atom
      .querySelector('button')!
      .dispatchEvent(
        new MouseEvent('dblclick', { bubbles: true, composed: true }),
      );
    await atom.updateComplete;
    const input = atom.querySelector('input')!;
    setInputValue(input, '8');
    const commit = oneEvent(atom, 'shellback-atom-commit');

    input.dispatchEvent(
      new KeyboardEvent('keydown', {
        key: 'Enter',
        bubbles: true,
        composed: true,
      }),
    );

    const event = await commit;
    await atom.updateComplete;

    expect((event as CustomEvent).detail).to.deep.equal({
      label: 'Repeat count',
      kind: 'number',
      previousValue: '4',
      value: '8',
    });
    expect(atom.value).to.equal('4');
    expect(atom.querySelector('button')!.textContent?.trim()).to.equal('4');
  });

  it('accepts a new value only when the host updates the property', async () => {
    const atom = await createAtom();
    atom.value = '8';
    await atom.updateComplete;

    expect(atom.querySelector('button')!.textContent?.trim()).to.equal('8');
    expect(atom.querySelector('button')!.getAttribute('aria-label')).to.equal(
      'Repeat count: 8',
    );
  });

  it('cancels on Escape and restores focus to the display button', async () => {
    const atom = await createAtom();
    const button = atom.querySelector('button')!;
    button.dispatchEvent(
      new MouseEvent('dblclick', { bubbles: true, composed: true }),
    );
    await atom.updateComplete;
    const input = atom.querySelector('input')!;
    setInputValue(input, '999');
    const cancel = oneEvent(atom, 'shellback-atom-cancel');

    input.dispatchEvent(
      new KeyboardEvent('keydown', {
        key: 'Escape',
        bubbles: true,
        composed: true,
      }),
    );

    const event = await cancel;
    await atom.updateComplete;

    expect((event as CustomEvent).detail).to.deep.equal({
      label: 'Repeat count',
      kind: 'number',
      value: '4',
    });
    expect(atom.querySelector('input')).to.equal(null);
    expect(document.activeElement).to.equal(atom.querySelector('button'));
  });

  it('commits on blur and does not commit an unchanged value', async () => {
    const changed = await createAtom();
    changed
      .querySelector('button')!
      .dispatchEvent(
        new MouseEvent('dblclick', { bubbles: true, composed: true }),
      );
    await changed.updateComplete;
    const changedInput = changed.querySelector('input')!;
    setInputValue(changedInput, '6');
    changedInput.focus();
    const commit = oneEvent(changed, 'shellback-atom-commit');
    changedInput.blur();
    expect((await commit).type).to.equal('shellback-atom-commit');

    const unchanged = await createAtom();
    let commitCount = 0;
    unchanged.addEventListener('shellback-atom-commit', () => {
      commitCount += 1;
    });
    unchanged
      .querySelector('button')!
      .dispatchEvent(
        new MouseEvent('dblclick', { bubbles: true, composed: true }),
      );
    await unchanged.updateComplete;
    const unchangedInput = unchanged.querySelector('input')!;
    unchangedInput.focus();
    unchangedInput.blur();
    await unchanged.updateComplete;

    expect(commitCount).to.equal(0);
    expect(unchanged.querySelector('button')).not.to.equal(null);
  });

  it('rejects an invalid number without emitting a commit', async () => {
    const atom = await createAtom();
    let commitCount = 0;
    atom.addEventListener('shellback-atom-commit', () => {
      commitCount += 1;
    });
    atom
      .querySelector('button')!
      .dispatchEvent(
        new MouseEvent('dblclick', { bubbles: true, composed: true }),
      );
    await atom.updateComplete;
    const input = atom.querySelector('input')!;
    setInputValue(input, 'many');
    input.dispatchEvent(
      new KeyboardEvent('keydown', {
        key: 'Enter',
        bubbles: true,
        composed: true,
      }),
    );
    await atom.updateComplete;

    expect(commitCount).to.equal(0);
    expect(input.getAttribute('aria-invalid')).to.equal('true');
    expect(atom.querySelector('[role="alert"]')!.textContent).to.include(
      'number',
    );
  });

  it('shows an externally supplied invalid state', async () => {
    const atom = await createAtom({
      invalid: true,
      invalidMessage: 'Repeat count must be positive.',
    });

    expect(atom.querySelector('button')!.getAttribute('aria-invalid')).to.equal(
      'true',
    );
    expect(atom.querySelector('[role="alert"]')!.textContent?.trim()).to.equal(
      'Repeat count must be positive.',
    );
  });

  it('renders read-only values without an editing path', async () => {
    const atom = await createAtom({ readonly: true });
    const button = atom.querySelector('button')!;
    expect(button.disabled).to.equal(true);

    button.dispatchEvent(
      new MouseEvent('dblclick', { bubbles: true, composed: true }),
    );
    await atom.updateComplete;

    expect(atom.querySelector('input')).to.equal(null);
    expect(atom.hasAttribute('editing')).to.equal(false);
  });

  it('emits a word drag intent after the pointer threshold', async () => {
    const atom = await createAtom();
    const drag = oneEvent(atom, 'shellback-atom-drag-start');
    const button = atom.querySelector('button')!;

    button.dispatchEvent(
      new window.MouseEvent('pointerdown', {
        bubbles: true,
        button: 0,
        clientX: 10,
        clientY: 10,
      }),
    );
    window.dispatchEvent(
      new window.MouseEvent('pointermove', {
        bubbles: true,
        clientX: 18,
        clientY: 18,
      }),
    );

    const { detail } = (await drag) as CustomEvent;
    expect(detail).to.deep.equal({
      label: 'Repeat count',
      kind: 'number',
      value: '4',
      clientX: 18,
      clientY: 18,
    });
    window.dispatchEvent(new window.MouseEvent('pointerup', { bubbles: true }));
  });
});
