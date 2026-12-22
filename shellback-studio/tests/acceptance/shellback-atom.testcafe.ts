import { ClientFunction, Selector } from 'testcafe';
import { applicationUrl, ready } from './testcafe-helpers.js';

const repeatButton = Selector(
  'shellback-atom[data-atom-id="repeat-count"] .atom-control',
);
const identifierButton = Selector(
  'shellback-atom[data-atom-id="procedure-name"] .atom-control',
);
const readonlyButton = Selector(
  'shellback-atom[data-atom-id="readonly"] .atom-control',
);
const activeInput = Selector('shellback-atom input.atom-input').filterVisible();
const validationMessage = Selector(
  'shellback-atom[data-atom-id="repeat-count"] [role="alert"]',
);
const status = Selector('#event-status');
const modelInspector = Selector('#model-inspector');
const activeInputTop = ClientFunction(() =>
  Math.round(
    document
      .querySelector<HTMLInputElement>('[data-atom-id="repeat-count"] input')
      ?.getBoundingClientRect().top ?? 0,
  ),
);
const repeatFieldWidth = ClientFunction(() =>
  Math.round(
    document
      .querySelector<HTMLElement>(
        '[data-atom-id="repeat-count"] .atom-control, ' +
          '[data-atom-id="repeat-count"] .atom-input',
      )
      ?.getBoundingClientRect().width ?? 0,
  ),
);
const repeatFieldTextAlignment = ClientFunction(() => {
  const field = document.querySelector<HTMLElement>(
    '[data-atom-id="repeat-count"] .atom-control, ' +
      '[data-atom-id="repeat-count"] .atom-input',
  );
  return field ? getComputedStyle(field).textAlign : null;
});
const messageOverflow = ClientFunction(() => {
  const button = document.querySelector<HTMLButtonElement>(
    '[data-atom-id="message"] .atom-control',
  );
  return button
    ? {
        clientWidth: button.clientWidth,
        scrollWidth: button.scrollWidth,
        text: button.innerText,
      }
    : null;
});
const activeInputSelection = ClientFunction(() => {
  const input = document.querySelector<HTMLInputElement>(
    'shellback-atom[data-atom-id="repeat-count"] input',
  );
  return input
    ? {
        start: input.selectionStart,
        end: input.selectionEnd,
        length: input.value.length,
      }
    : null;
});
const shortAtomOverflow = ClientFunction((value: string) => {
  const atom = document.querySelector<HTMLElement>(
    '[data-atom-id="repeat-count"]',
  );
  if (!atom) return null;
  Object.assign(atom, { value });
  return Promise.resolve(
    (atom as { updateComplete?: Promise<boolean> }).updateComplete,
  ).then(() => {
    const button = atom.querySelector<HTMLButtonElement>('.atom-control');
    if (!button) return null;
    return {
      clientWidth: button.clientWidth,
      scrollWidth: button.scrollWidth,
      text: button.innerText,
    };
  });
});

fixture('Shellback atom component')
  .page(applicationUrl)
  .beforeEach(async t => {
    await ready(t);
  });

test('ATOM-001 commits a controlled value and exposes the event in the host model', async t => {
  await t
    .expect(repeatButton.innerText)
    .eql('4')
    .click(repeatButton)
    .pressKey('enter')
    .expect(activeInput.value)
    .eql('4')
    .selectText(activeInput)
    .typeText(activeInput, '8')
    .pressKey('enter')
    .expect(repeatButton.innerText)
    .eql('8')
    .expect(status.textContent)
    .contains('shellback-atom-commit')
    .expect(modelInspector.textContent)
    .contains('"repeat-count": "8"');
});

test('ATOM-002 cancels and validates edits without changing the model', async t => {
  await t
    .doubleClick(repeatButton)
    .expect(activeInput.visible)
    .ok()
    .selectText(activeInput)
    .typeText(activeInput, '9')
    .pressKey('esc')
    .expect(repeatButton.innerText)
    .eql('4')
    .expect(status.textContent)
    .contains('shellback-atom-cancel')
    .doubleClick(repeatButton)
    .selectText(activeInput)
    .typeText(activeInput, 'many')
    .pressKey('enter')
    .expect(activeInput.getAttribute('aria-invalid'))
    .eql('true')
    .expect(validationMessage.textContent)
    .contains('finite number')
    .expect(modelInspector.textContent)
    .contains('"repeat-count": "4"');
});

test('ATOM-003 supports Unicode identifiers, reset, and read-only state', async t => {
  await t
    .expect(identifierButton.innerText)
    .eql('tortuga_海')
    .doubleClick(identifierButton)
    .selectText(activeInput)
    .typeText(activeInput, 'côte_海', { paste: true })
    .pressKey('enter')
    .expect(identifierButton.innerText)
    .eql('côte_海')
    .expect(readonlyButton.hasAttribute('disabled'))
    .ok()
    .doubleClick(readonlyButton)
    .expect(activeInput.count)
    .eql(0)
    .click(Selector('#reset-demo'))
    .expect(identifierButton.innerText)
    .eql('tortuga_海');
});

test('ATOM-004 keeps the input anchored when validation appears', async t => {
  const displayWidth = await repeatFieldWidth();
  const displayTextAlignment = await repeatFieldTextAlignment();
  await t
    .doubleClick(repeatButton)
    .expect(activeInput.visible)
    .ok()
    .selectText(activeInput);
  const topBeforeError = await activeInputTop();
  const editWidth = await repeatFieldWidth();
  await t
    .expect(editWidth)
    .eql(displayWidth)
    .expect(repeatFieldTextAlignment())
    .eql(displayTextAlignment);
  await t
    .typeText(activeInput, 'many')
    .pressKey('enter')
    .expect(validationMessage.visible)
    .ok()
    .expect(activeInputTop())
    .eql(topBeforeError)
    .expect(repeatFieldWidth())
    .eql(editWidth);
});

test('ATOM-005 short values leave room for the full text', async t => {
  const one = await shortAtomOverflow('1');
  await t
    .expect(one?.text)
    .eql('1')
    .expect(one?.scrollWidth)
    .lte(one?.clientWidth ?? 0);
  const word = await shortAtomOverflow('dsaf');
  await t
    .expect(word?.text)
    .eql('dsaf')
    .expect(word?.scrollWidth)
    .lte(word?.clientWidth ?? 0);
  const turtle = await messageOverflow();
  await t
    .expect(turtle?.text)
    .eql('Tortue, draw a shell! 🐢')
    .expect(turtle?.scrollWidth)
    .lte(turtle?.clientWidth ?? 0);
});

test('ATOM-006 double-click places the caret at the end', async t => {
  await t.doubleClick(repeatButton).expect(activeInput.visible).ok();
  const selection = await activeInputSelection();
  await t
    .expect(selection?.start)
    .eql(selection?.length)
    .expect(selection?.end)
    .eql(selection?.length);
});

test.meta('requires', 'screenshots')(
  'ATOM-007 visual states are captured for regression review',
  async t => {
    await t
      .resizeWindow(1440, 900)
      .takeScreenshot('current/shellback-atom/desktop-default.png')
      .click(repeatButton)
      .takeScreenshot('current/shellback-atom/desktop-focused.png')
      .doubleClick(repeatButton)
      .expect(activeInput.visible)
      .ok()
      .takeScreenshot('current/shellback-atom/desktop-editing.png')
      .pressKey('esc')
      .doubleClick(repeatButton)
      .selectText(activeInput)
      .typeText(activeInput, 'many')
      .pressKey('enter')
      .expect(validationMessage.visible)
      .ok()
      .takeScreenshot('current/shellback-atom/desktop-invalid.png')
      .pressKey('esc')
      .resizeWindow(390, 844)
      .takeScreenshot('current/shellback-atom/mobile-default.png');
  },
);
