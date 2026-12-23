import { ClientFunction, Selector } from 'testcafe';
import { ledgerRowApplicationUrl } from './testcafe-helpers.js';

const demoReady = ClientFunction(
  () =>
    document.querySelector('main')?.getAttribute('data-ready') === 'true' &&
    Boolean(customElements.get('shellback-ledger-row')),
);
const rows = Selector('shellback-ledger-row');
const repeatRow = Selector('[data-demo-row="repeat"]');
const repeatAtomButton = repeatRow.find('shellback-atom .atom-control');
const repeatAtomInput = repeatRow.find('shellback-atom .atom-input');
const definitionRow = Selector('[data-demo-row="definition"]');
const status = Selector('#event-status');
const inspector = Selector('#model-inspector');
const triggerWordDrag = ClientFunction(() => {
  const button = document.querySelector<HTMLButtonElement>(
    '[data-demo-row="repeat"] shellback-atom .atom-control',
  );
  if (!button) return false;
  button.dispatchEvent(
    new PointerEvent('pointerdown', {
      bubbles: true,
      pointerId: 7,
      clientX: 100,
      clientY: 100,
      button: 0,
    }),
  );
  window.dispatchEvent(
    new PointerEvent('pointermove', {
      bubbles: true,
      pointerId: 7,
      clientX: 112,
      clientY: 112,
      buttons: 1,
    }),
  );
  window.dispatchEvent(
    new PointerEvent('pointerup', {
      bubbles: true,
      pointerId: 7,
      clientX: 112,
      clientY: 112,
    }),
  );
  return true;
});

const triggerStaticWordDrag = ClientFunction(() => {
  const button = document.querySelector<HTMLButtonElement>(
    '[data-demo-row="repeat"] .ledger-word[data-word="repeat"]',
  );
  if (!button) return false;
  button.dispatchEvent(
    new PointerEvent('pointerdown', {
      bubbles: true,
      pointerId: 8,
      clientX: 100,
      clientY: 100,
      button: 0,
    }),
  );
  window.dispatchEvent(
    new PointerEvent('pointermove', {
      bubbles: true,
      pointerId: 8,
      clientX: 112,
      clientY: 112,
      buttons: 1,
    }),
  );
  window.dispatchEvent(
    new PointerEvent('pointerup', {
      bubbles: true,
      pointerId: 8,
      clientX: 112,
      clientY: 112,
    }),
  );
  return true;
});
const triggerWordDoubleTap = ClientFunction((field: string) => {
  const button = document.querySelector<HTMLButtonElement>(
    `[data-demo-row="repeat"] .ledger-word[data-word-field="${field}"]`,
  );
  if (!button) return false;
  for (let index = 0; index < 2; index += 1) {
    const pointerId = 20 + index;
    button.dispatchEvent(
      new PointerEvent('pointerdown', {
        bubbles: true,
        pointerId,
        pointerType: 'touch',
        clientX: 100,
        clientY: 100,
        button: 0,
      }),
    );
    window.dispatchEvent(
      new PointerEvent('pointerup', {
        bubbles: true,
        pointerId,
        pointerType: 'touch',
        clientX: 100,
        clientY: 100,
      }),
    );
  }
  return true;
});
const triggerWordDrop = ClientFunction(
  (sourceSelector: string, targetSelector: string) => {
    const source = document.querySelector<HTMLButtonElement>(sourceSelector);
    const target = document.querySelector<HTMLButtonElement>(targetSelector);
    if (!source || !target) return false;
    const sourceRect = source.getBoundingClientRect();
    const targetRect = target.getBoundingClientRect();
    const startX = sourceRect.left + sourceRect.width / 2;
    const startY = sourceRect.top + sourceRect.height / 2;
    const endX = targetRect.left + targetRect.width / 2;
    const endY = targetRect.top + targetRect.height / 2;
    source.dispatchEvent(
      new PointerEvent('pointerdown', {
        bubbles: true,
        pointerId: 30,
        clientX: startX,
        clientY: startY,
        button: 0,
      }),
    );
    window.dispatchEvent(
      new PointerEvent('pointermove', {
        bubbles: true,
        pointerId: 30,
        clientX: endX,
        clientY: endY,
        buttons: 1,
      }),
    );
    window.dispatchEvent(
      new PointerEvent('pointerup', {
        bubbles: true,
        pointerId: 30,
        clientX: endX,
        clientY: endY,
      }),
    );
    return true;
  },
);
const triggerLineDrag = ClientFunction(() => {
  const target = document.querySelector<HTMLButtonElement>(
    '[data-demo-row="repeat"] .line-drag-target',
  );
  if (!target)
    return {
      ok: false,
      downSeen: false,
      disabled: true,
      button: -2,
      kind: '',
      activeKind: '',
    };
  let downSeen = false;
  let button = -2;
  target.addEventListener(
    'pointerdown',
    event => {
      downSeen = true;
      button = (event as PointerEvent).button;
    },
    { once: true },
  );
  target.dispatchEvent(
    new PointerEvent('pointerdown', {
      bubbles: true,
      pointerId: 9,
      clientX: 100,
      clientY: 100,
      button: 0,
    }),
  );
  window.dispatchEvent(
    new PointerEvent('pointermove', {
      bubbles: true,
      pointerId: 9,
      clientX: 112,
      clientY: 112,
      buttons: 1,
    }),
  );
  const activeKind =
    target.closest('shellback-ledger-row')?.getAttribute('data-drag-kind') ??
    '';
  window.dispatchEvent(
    new PointerEvent('pointerup', {
      bubbles: true,
      pointerId: 9,
      clientX: 112,
      clientY: 112,
    }),
  );
  return {
    ok: true,
    downSeen,
    disabled: target.disabled,
    button,
    kind: target.dataset.dragKind ?? '',
    activeKind,
  };
});
const triggerWholeRowDrag = ClientFunction(() => {
  const row = document.querySelector<HTMLElement>('[data-demo-row="repeat"]');
  if (!row) return false;
  row.dispatchEvent(
    new PointerEvent('pointerdown', {
      bubbles: true,
      pointerId: 11,
      clientX: 500,
      clientY: 100,
      button: 0,
    }),
  );
  window.dispatchEvent(
    new PointerEvent('pointermove', {
      bubbles: true,
      pointerId: 11,
      clientX: 512,
      clientY: 112,
      buttons: 1,
    }),
  );
  window.dispatchEvent(
    new PointerEvent('pointerup', {
      bubbles: true,
      pointerId: 11,
      clientX: 512,
      clientY: 112,
    }),
  );
  return true;
});
const chunkRailInfo = ClientFunction(() => {
  const hunk = document.querySelector<HTMLElement>('[data-demo-hunk="repeat"]');
  const hitTarget =
    hunk?.shadowRoot?.querySelector<HTMLButtonElement>('.bar-hit-target');
  return hitTarget
    ? {
        aria: hitTarget.getAttribute('aria-label'),
        hasThumb: Boolean(hitTarget.querySelector('.bar-thumb')),
        strokeWidth: Number.parseFloat(
          getComputedStyle(hitTarget.querySelector<HTMLElement>('.bar-stroke')!)
            .width,
        ),
        width: Math.round(hitTarget.getBoundingClientRect().width),
      }
    : null;
});
const chunkSnapInfo = ClientFunction(() => {
  const hunk = document.querySelector<HTMLElement>('[data-demo-hunk="repeat"]');
  const label = hunk?.shadowRoot?.querySelector<HTMLElement>('.bar-snap-label');
  return {
    state: hunk?.getAttribute('snap-state'),
    label: label?.textContent?.trim() ?? '',
  };
});
const triggerChunkDrag = ClientFunction(() => {
  const hunk = document.querySelector<HTMLElement>('[data-demo-hunk="repeat"]');
  const target =
    hunk?.shadowRoot?.querySelector<HTMLButtonElement>('.bar-hit-target');
  if (!target) return false;
  target.dispatchEvent(
    new PointerEvent('pointerdown', {
      bubbles: true,
      pointerId: 10,
      clientX: 80,
      clientY: 100,
      button: 0,
    }),
  );
  window.dispatchEvent(
    new PointerEvent('pointermove', {
      bubbles: true,
      pointerId: 10,
      clientX: 92,
      clientY: 112,
      buttons: 1,
    }),
  );
  window.dispatchEvent(
    new PointerEvent('pointerup', {
      bubbles: true,
      pointerId: 10,
      clientX: 92,
      clientY: 112,
    }),
  );
  return true;
});
const mobileTargetSizes = ClientFunction(() => {
  const row = document.querySelector('[data-demo-row="repeat"]');
  const atom = row?.querySelector<HTMLElement>('shellback-atom .atom-control');
  const word = row?.querySelector<HTMLElement>('.ledger-word');
  const line = row?.querySelector<HTMLElement>('.line-drag-target');
  const hunk = document.querySelector('[data-demo-hunk="repeat"]');
  const bar = hunk?.shadowRoot?.querySelector<HTMLElement>('.bar-hit-target');
  return [atom, word, line, bar].map(element =>
    element
      ? {
          width: Math.round(element.getBoundingClientRect().width),
          height: Math.round(element.getBoundingClientRect().height),
        }
      : null,
  );
});
const lineNumberTarget = ClientFunction(() => {
  const target = document.querySelector<HTMLElement>(
    '[data-demo-row="repeat"] .ledger-gutter',
  );
  const row = target?.closest<HTMLElement>('shellback-ledger-row');
  return target
    ? {
        text:
          target.querySelector<HTMLElement>('.line-number')?.textContent ??
          target.textContent,
        align: getComputedStyle(target).justifyContent,
        width: Math.round(target.getBoundingClientRect().width),
        height: Math.round(target.getBoundingClientRect().height),
        separatorHeight: row
          ? getComputedStyle(row, '::after').height
          : undefined,
      }
    : null;
});
const lineNumberGeometry = ClientFunction(() => {
  const geometry: Array<{
    left: number;
    width: number;
    numberLeft: number;
    expressionLeft: number;
    separatorLeft: number;
    separatorRight: number;
  } | null> = [];
  for (const name of ['definition', 'repeat', 'forward', 'readonly']) {
    const target = document.querySelector<HTMLElement>(
      `[data-demo-row="${name}"] .ledger-gutter`,
    );
    const expression = document.querySelector<HTMLElement>(
      `[data-demo-row="${name}"] .row-expression`,
    );
    const box = target?.getBoundingClientRect();
    const numberBox = target
      ?.querySelector<HTMLElement>('.line-number')
      ?.getBoundingClientRect();
    const row = target?.closest<HTMLElement>('shellback-ledger-row');
    const rowBox = row?.getBoundingClientRect();
    const separatorLeft = row
      ? Number.parseFloat(getComputedStyle(row, '::after').left)
      : Number.NaN;
    geometry.push(
      box && expression && numberBox && rowBox && Number.isFinite(separatorLeft)
        ? {
            left: Math.round(box.left),
            width: Math.round(box.width),
            numberLeft: Math.round(numberBox.left),
            expressionLeft: Math.round(expression.getBoundingClientRect().left),
            separatorLeft: Math.round(rowBox.left + separatorLeft),
            separatorRight: Math.round(rowBox.right),
          }
        : null,
    );
  }
  return geometry;
});
const chunkHandleGeometry = ClientFunction(() => {
  const positions: Array<number | null> = [];
  for (const name of ['definition', 'repeat']) {
    const hunk = document.querySelector<HTMLElement>(
      `[data-demo-hunk="${name}"]`,
    );
    const box = hunk?.shadowRoot
      ?.querySelector<HTMLElement>('.bar-hit-target')
      ?.getBoundingClientRect();
    positions.push(box ? Math.round(box.left) : null);
  }
  return positions;
});
const snapScriptProjection = ClientFunction(() => {
  const lines: Array<string | null> = [];
  for (const row of document.querySelectorAll<HTMLElement>('[data-demo-row]')) {
    lines.push(row.getAttribute('aria-label'));
  }
  return lines;
});
const selectedWordBox = ClientFunction(() => {
  const word = document.querySelector<HTMLElement>(
    '[data-demo-row="repeat"] .ledger-word',
  );
  return word
    ? {
        style: getComputedStyle(word).borderTopStyle,
        width: getComputedStyle(word).borderTopWidth,
      }
    : null;
});
const selectedRowOutline = ClientFunction(() => {
  const row = document.querySelector<HTMLElement>('[data-demo-row="repeat"]');
  const expression = row?.querySelector<HTMLElement>('.row-expression');
  return row && expression
    ? {
        rowStyle: getComputedStyle(row).outlineStyle,
        expressionStyle: getComputedStyle(expression).outlineStyle,
        width: getComputedStyle(expression).outlineWidth,
      }
    : null;
});
const ancestorWordHalo = ClientFunction(() => {
  const word = document.querySelector<HTMLElement>(
    '[data-demo-row="definition"] .ledger-word',
  );
  return word ? getComputedStyle(word).textShadow : null;
});
const selectionLuminance = ClientFunction(() => {
  const row = document.querySelector<HTMLElement>('[data-demo-row="forward"]');
  const inner = document.querySelector<HTMLElement>(
    '[data-demo-hunk="repeat"]',
  );
  const outer = document.querySelector<HTMLElement>(
    '[data-demo-hunk="definition"]',
  );
  const colors = [
    row ? getComputedStyle(row).backgroundColor : '',
    inner
      ? getComputedStyle(inner).getPropertyValue('--hunk-selection-surface')
      : '',
    outer
      ? getComputedStyle(outer).getPropertyValue('--hunk-selection-surface')
      : '',
  ];
  const luminance = [];
  for (const color of colors) {
    const hex = color
      .trim()
      .match(/^#([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/iu);
    const rgb = color.match(/\d+(?:\.\d+)?/gu);
    const channels = hex
      ? hex.slice(1).map(channel => Number.parseInt(channel, 16))
      : (rgb ?? []).slice(0, 3).map(Number);
    luminance.push(
      channels[0]! * 0.2126 + channels[1]! * 0.7152 + channels[2]! * 0.0722,
    );
  }
  return luminance;
});
const forwardGeometry = ClientFunction(() => {
  const row = document.querySelector('[data-demo-row="forward"]');
  if (!row) return null;
  const origin = row.getBoundingClientRect();
  const geometry = [];
  for (const element of row.querySelectorAll('.ledger-word, .atom-control')) {
    const rect = element.getBoundingClientRect();
    geometry.push({
      x: Math.round(rect.x - origin.x),
      y: Math.round(rect.y - origin.y),
      width: Math.round(rect.width),
      height: Math.round(rect.height),
    });
  }
  return geometry;
});
const repeatBaseline = ClientFunction(() => {
  const row = document.querySelector('[data-demo-row="repeat"]');
  const keyword = row?.querySelector<HTMLElement>('.keyword');
  const atom = row?.querySelector<HTMLButtonElement>(
    'shellback-atom .atom-control',
  );
  if (!keyword || !atom) return null;
  const keywordRect = keyword.getBoundingClientRect();
  const atomRect = atom.getBoundingClientRect();
  return {
    difference: Math.round(
      keywordRect.top +
        keywordRect.height / 2 -
        (atomRect.top + atomRect.height / 2),
    ),
  };
});

fixture('Shellback ledger row component')
  .page(ledgerRowApplicationUrl)
  .beforeEach(async t => {
    await t.expect(demoReady()).ok('Ledger row demo must be ready', {
      timeout: 10000,
    });
  });

test('ROW-001 renders semantic rows that embed controlled atoms', async t => {
  await t
    .expect(rows.count)
    .eql(10)
    .expect(repeatRow.getAttribute('role'))
    .eql('treeitem')
    .expect(repeatRow.getAttribute('aria-level'))
    .eql('2')
    .expect(repeatRow.getAttribute('aria-selected'))
    .eql('true')
    .expect(repeatAtomButton.innerText)
    .eql('4')
    .expect(
      Selector('[data-demo-row="readonly"] shellback-atom button').hasAttribute(
        'disabled',
      ),
    )
    .ok();
});

test('ROW-002 forwards atom edits with node and field identity', async t => {
  await t
    .doubleClick(repeatAtomButton)
    .selectText(repeatAtomInput)
    .typeText(repeatAtomInput, '6')
    .pressKey('enter')
    .expect(repeatAtomButton.innerText)
    .eql('6')
    .expect(status.textContent)
    .contains('shellback-ledger-row-atom-commit')
    .expect(status.textContent)
    .contains('"nodeId":"repeat-1"')
    .expect(status.textContent)
    .contains('"field":"count"')
    .expect(inspector.textContent)
    .contains('"count": "6"');
});

test('ROW-003 projects the same rows and preserves selection', async t => {
  await t
    .click(Selector('#language'))
    .click(Selector('#language option').withText('Logo'))
    .expect(repeatRow.textContent)
    .contains('repeat')
    .click(definitionRow, { offsetX: 500, offsetY: 40 })
    .expect(definitionRow.getAttribute('aria-selected'))
    .eql('true')
    .expect(repeatRow.getAttribute('aria-selected'))
    .eql('false');
});

test('ROW-004 drags words instead of whole Ledger rows', async t => {
  await t
    .expect(repeatRow.find('.chunk-handle').count)
    .eql(0)
    .expect(triggerWordDrag())
    .ok()
    .expect(status.textContent)
    .contains('shellback-ledger-row-word-drag-start')
    .expect(status.textContent)
    .contains('"nodeId":"repeat-1"')
    .expect(status.textContent)
    .contains('"field":"count"');
  await t
    .expect(triggerStaticWordDrag())
    .ok()
    .expect(status.textContent)
    .contains('shellback-ledger-row-word-drag-start')
    .expect(status.textContent)
    .contains('"value":"repeat"')
    .expect(triggerLineDrag())
    .eql({
      ok: true,
      downSeen: true,
      disabled: false,
      button: 0,
      kind: 'line',
      activeKind: 'line',
    })
    .expect(status.textContent)
    .contains('shellback-ledger-row-line-drag-start')
    .expect(status.textContent)
    .contains('"nodeId":"repeat-1"')
    .expect(triggerWholeRowDrag())
    .ok()
    .expect(status.textContent)
    .contains('shellback-ledger-row-line-drag-start');
});

test('ROW-005 exposes chunk and line targets without relying on color', async t => {
  const repeatCue = repeatRow.find('.line-drag-target');
  const forwardCue = Selector('[data-demo-row="forward"] .line-drag-target');
  const chunk = await chunkRailInfo();
  await t
    .expect(repeatCue.getAttribute('data-drag-kind'))
    .eql('line')
    .expect(repeatCue.getAttribute('aria-label'))
    .contains('line')
    .expect(repeatCue.find('.line-number').textContent)
    .eql('  2')
    .expect(chunk?.aria)
    .contains('chunk')
    .expect(chunk?.hasThumb)
    .notOk()
    .expect(chunk?.strokeWidth)
    .gt(4)
    .expect(chunk?.width)
    .gte(44)
    .expect(triggerChunkDrag())
    .ok()
    .expect(status.textContent)
    .contains('shellback-ledger-hunk-chunk-drag-start')
    .expect(forwardCue.getAttribute('data-drag-kind'))
    .eql('line')
    .expect(forwardCue.getAttribute('aria-label'))
    .contains('line')
    .expect(forwardCue.find('.line-number').textContent)
    .eql('  3');
});

test('ROW-006 previews compatible and incompatible word targets', async t => {
  await t
    .click(Selector('#word-target'))
    .click(Selector('#word-target option').withText('Compatible word'))
    .expect(repeatRow.getAttribute('data-word-target'))
    .eql('compatible')
    .click(Selector('#word-target'))
    .click(Selector('#word-target option').withText('Incompatible word'))
    .expect(repeatRow.getAttribute('data-word-target'))
    .eql('incompatible');
});

test('ROW-007 previews valid and blocked chunk snapping', async t => {
  await t
    .click(Selector('#chunk-snap'))
    .click(Selector('#chunk-snap option').withText('Valid snap'));
  const valid = await chunkSnapInfo();
  await t
    .expect(valid.state)
    .eql('valid')
    .expect(valid.label)
    .eql('snap here')
    .click(Selector('#chunk-snap'))
    .click(Selector('#chunk-snap option').withText('Blocked snap'));
  const blocked = await chunkSnapInfo();
  await t
    .expect(blocked.state)
    .eql('invalid')
    .expect(blocked.label)
    .eql('blocked');
});

test('ROW-008 centers atoms with their row text', async t => {
  const baseline = await repeatBaseline();
  await t.expect(baseline).ok().expect(baseline?.difference).eql(0);
});

test('ROW-009 provides mobile pointer targets for atoms, words, lines, and chunks', async t => {
  await t.resizeWindow(390, 844);
  const sizes = await mobileTargetSizes();
  await t
    .expect(sizes[0]?.width)
    .gte(44)
    .expect(sizes[0]?.height)
    .gte(44)
    .expect(sizes[1]?.width)
    .gte(44)
    .expect(sizes[1]?.height)
    .gte(44)
    .expect(sizes[2]?.width)
    .gte(44)
    .expect(sizes[2]?.height)
    .gte(44)
    .expect(sizes[3]?.width)
    .gte(44)
    .expect(sizes[3]?.height)
    .gte(44);
  const gutter = await lineNumberTarget();
  await t
    .expect(gutter?.text)
    .eql('  2')
    .expect(gutter?.align)
    .eql('start')
    .expect(gutter?.width)
    .gte(44)
    .expect(gutter?.height)
    .gte(44)
    .expect(gutter?.separatorHeight)
    .eql('1px');
});

test('ROW-010 selected rows box plain draggable words only', async t => {
  const box = await selectedWordBox();
  const outline = await selectedRowOutline();
  await t
    .expect(box?.style)
    .eql('solid')
    .expect(box?.width)
    .eql('1px')
    .expect(outline?.rowStyle)
    .eql('none')
    .expect(outline?.expressionStyle)
    .eql('solid')
    .expect(outline?.width)
    .eql('2px')
    .expect(repeatRow.find('shellback-atom').getStyleProperty('box-shadow'))
    .eql('none');
});

test('ROW-010A line numbers fill indentation from the left margin', async t => {
  const geometry = await lineNumberGeometry();
  const handles = await chunkHandleGeometry();
  const [definition, repeat, forward, readonly] = geometry;
  const [definitionHandle, repeatHandle] = handles;
  await t
    .expect(definition?.left)
    .eql(repeat?.left)
    .expect(repeat?.left)
    .eql(forward?.left)
    .expect(forward?.left)
    .eql(readonly?.left)
    .expect(definition?.numberLeft)
    .eql(repeat?.numberLeft)
    .expect(repeat?.numberLeft)
    .eql(forward?.numberLeft)
    .expect(forward?.numberLeft)
    .eql(readonly?.numberLeft)
    .expect(definition?.separatorLeft)
    .eql(repeat?.separatorLeft)
    .expect(repeat?.separatorLeft)
    .eql(forward?.separatorLeft)
    .expect(forward?.separatorLeft)
    .eql(readonly?.separatorLeft)
    .expect(definition?.separatorRight)
    .eql(repeat?.separatorRight)
    .expect(repeat?.separatorRight)
    .eql(forward?.separatorRight)
    .expect(forward?.separatorRight)
    .eql(readonly?.separatorRight)
    .expect(repeat!.width - definition!.width)
    .eql(44)
    .expect(forward!.width - repeat!.width)
    .eql(0)
    .expect(repeat!.expressionLeft - definition!.expressionLeft)
    .eql(44)
    .expect(forward!.expressionLeft - repeat!.expressionLeft)
    .eql(0)
    .expect(repeat!.expressionLeft)
    .eql(repeat!.left + repeat!.width)
    .expect(forward!.expressionLeft)
    .eql(forward!.left + forward!.width)
    .expect(definitionHandle! - definition!.left)
    .eql(36)
    .expect(repeatHandle! - definitionHandle!)
    .eql(44);
});

test('ROW-018 renders a complete PEG-valid SnapScript program', async t => {
  await t
    .expect(snapScriptProjection())
    .eql([
      'to poly of size with angle',
      'repeat 4',
      'move size steps',
      'right 90 degrees',
      'end',
      'say text Tortue, draw a shell! 🐢 end text',
      'end',
      'when green flag clicked',
      'poly of 80 with 90',
      'end',
    ]);
});

test('ROW-011 selection does not move words or atoms', async t => {
  const forward = Selector('[data-demo-row="forward"]');
  const before = await forwardGeometry();
  await t
    .expect(before?.length)
    .eql(3)
    .click(forward, { offsetX: 500, offsetY: 40 })
    .expect(forward.getAttribute('aria-selected'))
    .eql('true')
    .expect(forwardGeometry())
    .eql(before);
});

test('ROW-019 toggles line selection and marks ancestor hierarchy', async t => {
  const definition = Selector('[data-demo-hunk="definition"]');
  const repeat = Selector('[data-demo-hunk="repeat"]');
  const forward = Selector('[data-demo-row="forward"]');
  const forwardLine = forward.find('.ledger-gutter');
  const hierarchySelection = Selector('#hierarchy-selection');

  await t
    .expect(hierarchySelection.checked)
    .eql(false)
    .expect(repeatRow.hasAttribute('hierarchy-selection'))
    .notOk()
    .expect(ancestorWordHalo())
    .eql('none')
    .click(hierarchySelection)
    .expect(hierarchySelection.checked)
    .eql(true)
    .click(forwardLine)
    .expect(forward.getAttribute('aria-selected'))
    .eql('true')
    .expect(repeat.getAttribute('selection-level'))
    .eql('1')
    .expect(definition.getAttribute('selection-level'))
    .eql('2')
    .expect(ancestorWordHalo())
    .notEql('none')
    .expect(
      repeat
        .shadowRoot()
        .find('.bar-hit-target')
        .getStyleProperty('outline-style'),
    )
    .eql('none');
  const hierarchy = await selectionLuminance();
  await t
    .expect(hierarchy[0]!)
    .lt(hierarchy[1]!)
    .expect(hierarchy[1]!)
    .lt(hierarchy[2]!)
    .click(forwardLine)
    .expect(forward.getAttribute('aria-selected'))
    .eql('false')
    .expect(repeat.getAttribute('selection-level'))
    .eql(null)
    .expect(definition.getAttribute('selection-level'))
    .eql(null);
});

test('ROW-020 Ledger scrolls only when its content exceeds the pane', async t => {
  await t.resizeWindow(800, 900);
  const dimensions = ClientFunction(() => {
    const scroller = document.querySelector<HTMLElement>('.ledger-scroll');
    return scroller
      ? {
          clientWidth: scroller.clientWidth,
          scrollWidth: scroller.scrollWidth,
        }
      : null;
  });
  const wide = await dimensions();
  await t.expect(wide?.scrollWidth).eql(wide?.clientWidth);

  await t.resizeWindow(390, 844);
  const narrow = await dimensions();
  await t.expect(narrow!.scrollWidth).gt(narrow!.clientWidth);
});

test('ROW-021 rail taps toggle hunk selection without selecting a row', async t => {
  const repeat = Selector('[data-demo-hunk="repeat"]');
  const selectedRepeatRow = Selector('[data-demo-row="repeat"]');
  const rail = repeat.shadowRoot().find('.bar-hit-target');

  await t
    .resizeWindow(800, 900)
    .click(rail)
    .expect(repeat.getAttribute('selected'))
    .notEql(null)
    .expect(selectedRepeatRow.getAttribute('aria-selected'))
    .eql('false')
    .expect(
      repeat
        .shadowRoot()
        .find('.hunk-content')
        .getStyleProperty('outline-style'),
    )
    .eql('solid')
    .expect(
      repeat
        .shadowRoot()
        .find('.hunk-content')
        .getStyleProperty('background-color'),
    )
    .eql('rgb(225, 237, 248)')
    .expect(
      ClientFunction(() => {
        const selectedHunk = document.querySelector<HTMLElement>(
          '[data-demo-hunk="repeat"]',
        );
        const colors: string[] = [];
        for (const element of selectedHunk?.querySelectorAll<HTMLElement>(
          '.row-expression',
        ) ?? []) {
          colors.push(getComputedStyle(element).backgroundColor);
        }
        return colors;
      })(),
    )
    .eql([
      'rgb(225, 237, 248)',
      'rgb(225, 237, 248)',
      'rgb(225, 237, 248)',
      'rgb(225, 237, 248)',
    ])
    .expect(
      ClientFunction(() => {
        const selectedHunk = document.querySelector<HTMLElement>(
          '[data-demo-hunk="repeat"]',
        );
        const displays: string[] = [];
        for (const element of selectedHunk?.querySelectorAll<HTMLElement>(
          'shellback-ledger-row',
        ) ?? []) {
          displays.push(getComputedStyle(element, '::after').display);
        }
        return displays;
      })(),
    )
    .eql(['none', 'none', 'none', 'none'])
    .click(rail)
    .expect(repeat.getAttribute('selected'))
    .eql(null);
});

test('ROW-022 reads the selected Ledger scope with optional line numbers', async t => {
  const installSpeechMock = ClientFunction(() => {
    const state = {
      paused: false,
      spoken: [] as string[],
      lines: [] as string[],
      cancelCount: 0,
      pauseCount: 0,
      resumeCount: 0,
      voiceUri: '',
      utteranceLang: '',
    };
    class MockUtterance {
      text: string;

      lang = '';

      rate = 1;

      voice: { voiceURI: string } | null = null;

      onstart: (() => void) | null = null;

      onend: (() => void) | null = null;

      onerror: (() => void) | null = null;

      constructor(text: string) {
        this.text = text;
      }
    }
    const synthesis = {
      paused: false,
      speaking: false,
      pending: false,
      getVoices: () => [
        {
          default: true,
          lang: 'en-US',
          localService: true,
          name: 'Mock English',
          voiceURI: 'mock-english',
        },
      ],
      addEventListener() {},
      removeEventListener() {},
      speak(utterance: MockUtterance) {
        state.spoken.push(utterance.text);
        state.voiceUri = utterance.voice?.voiceURI ?? '';
        state.utteranceLang = utterance.lang;
        utterance.onstart?.();
      },
      cancel() {
        state.cancelCount += 1;
      },
      pause() {
        state.paused = true;
        state.pauseCount += 1;
      },
      resume() {
        state.paused = false;
        state.resumeCount += 1;
      },
    };
    Object.defineProperty(window, 'SpeechSynthesisUtterance', {
      configurable: true,
      value: MockUtterance,
    });
    Object.defineProperty(window, 'speechSynthesis', {
      configurable: true,
      value: synthesis,
    });
    (
      window as unknown as { __shellbackSpeechMock: typeof state }
    ).__shellbackSpeechMock = state;
    window.addEventListener('shellback-ledger-speech-start', event => {
      state.lines = (event as CustomEvent<{ lines: string[] }>).detail.lines;
    });
  });
  const speechLines = ClientFunction(() =>
    JSON.parse(
      document.querySelector<HTMLElement>('#speech-status')?.dataset.lines ??
        '[]',
    ),
  );
  const lineNumbers = Selector('#speak-line-numbers');
  const readCode = Selector('#read-ledger');
  const voice = Selector('#speech-voice');
  const selectedVoice = ClientFunction(
    () =>
      (
        window as unknown as {
          __shellbackSpeechMock: {
            voiceUri: string;
            utteranceLang: string;
          };
        }
      ).__shellbackSpeechMock.voiceUri,
  );
  const spokenLanguage = ClientFunction(
    () =>
      (
        window as unknown as {
          __shellbackSpeechMock: { utteranceLang: string };
        }
      ).__shellbackSpeechMock.utteranceLang,
  );
  const selectMockVoice = ClientFunction(() => {
    const select = document.querySelector<HTMLSelectElement>('#speech-voice');
    if (!select) return false;
    select.value = 'mock-english';
    select.dispatchEvent(new Event('change', { bubbles: true }));
    return select.value === 'mock-english';
  });
  const selectRepeatHunk = ClientFunction(() => {
    const hunk = document.querySelector<HTMLElement>(
      '[data-demo-hunk="repeat"]',
    );
    hunk?.dispatchEvent(
      new CustomEvent('shellback-ledger-hunk-select', {
        bubbles: true,
        detail: { nodeId: 'repeat-1' },
      }),
    );
    return Boolean(hunk);
  });

  await installSpeechMock();
  await t.resizeWindow(800, 900);
  await t
    .expect(lineNumbers.checked)
    .eql(false)
    .expect(voice.value)
    .eql('')
    .click(readCode)
    .expect(Selector('#speech-status').textContent)
    .eql('Reading line 1 of 1.')
    .expect(speechLines())
    .eql(['repeat 4'])
    .expect(selectedVoice())
    .eql('')
    .expect(spokenLanguage())
    .eql('');

  await t
    .click(lineNumbers)
    .expect(selectMockVoice())
    .ok()
    .click(readCode)
    .expect(speechLines())
    .eql(['Line 2, repeat 4'])
    .expect(selectedVoice())
    .eql('mock-english')
    .expect(spokenLanguage())
    .eql('');

  await t
    .click(Selector('#pause-ledger'))
    .expect(Selector('#pause-ledger').textContent)
    .eql('Resume')
    .click(Selector('#pause-ledger'))
    .expect(Selector('#pause-ledger').textContent)
    .eql('Pause')
    .click(Selector('#stop-ledger'))
    .expect(Selector('#pause-ledger').hasAttribute('disabled'))
    .eql(true);

  await t
    .expect(selectRepeatHunk())
    .ok()
    .click(readCode)
    .expect(speechLines())
    .eql([
      'Line 2, repeat 4',
      'Line 3, move size steps',
      'Line 4, right 90 degrees',
      'Line 5, end',
    ]);
});

test('ROW-013 applies theme colors and inherits scoped overrides', async t => {
  const definitionWord = definitionRow.find('.ledger-word.keyword');
  const repeatWord = repeatRow.find('.ledger-word.keyword');
  const forwardWord = Selector(
    '[data-demo-row="forward"] .ledger-word.keyword',
  );
  const readonlyAtom = Selector('[data-demo-row="readonly"] .atom-control');
  const overrideTheme = ClientFunction(() => {
    const row = document.querySelector<HTMLElement>('[data-demo-row="repeat"]');
    row?.style.setProperty('--shellback-color-selection', '#eeeebb');
    row?.style.setProperty('--shellback-color-ink', '#004488');
  });

  await t
    .expect(
      repeatRow.find('.row-expression').getStyleProperty('background-color'),
    )
    .eql('rgb(225, 237, 248)')
    .expect(definitionWord.getStyleProperty('color'))
    .eql('rgb(153, 51, 102)')
    .expect(repeatWord.getStyleProperty('color'))
    .eql('rgb(119, 85, 0)')
    .expect(forwardWord.getStyleProperty('color'))
    .eql('rgb(0, 102, 68)')
    .expect(readonlyAtom.getStyleProperty('border-top-style'))
    .eql('dashed')
    .expect(readonlyAtom.getStyleProperty('background-color'))
    .eql('rgb(221, 221, 221)');

  await overrideTheme();
  await t
    .expect(
      repeatRow.find('.row-expression').getStyleProperty('background-color'),
    )
    .eql('rgb(238, 238, 187)')
    .expect(repeatAtomButton.getStyleProperty('color'))
    .eql('rgb(0, 68, 136)');
});

test('ROW-014 edits words on double-click and keeps invalid drafts repairable', async t => {
  const repeatVerb = repeatRow.find('.ledger-word[data-word-field="verb"]');
  const editor = repeatRow.find('.word-input');

  await t
    .doubleClick(repeatVerb)
    .expect(editor.visible)
    .ok()
    .selectText(editor)
    .typeText(editor, 'loop')
    .pressKey('enter')
    .expect(editor.visible)
    .ok()
    .expect(editor.getAttribute('aria-invalid'))
    .eql('true')
    .expect(repeatRow.find('.word-error').textContent)
    .contains('Expected "repeat"')
    .selectText(editor)
    .typeText(editor, 'repeat')
    .pressKey('enter')
    .expect(repeatVerb.visible)
    .ok()
    .expect(repeatRow.getAttribute('aria-invalid'))
    .eql(null);
});

test('ROW-015 supports double-tap word editing on a mobile viewport', async t => {
  await t
    .resizeWindow(390, 844)
    .expect(triggerWordDoubleTap('verb'))
    .ok()
    .expect(repeatRow.find('.word-input').visible)
    .ok();
});

test('ROW-016 renders Logo and S-expression punctuation as editable tokens', async t => {
  await t
    .click(Selector('#language'))
    .click(Selector('#language option').withText('Logo'))
    .doubleClick(
      Selector(
        '[data-demo-row="forward"] .ledger-word[data-word-field="verb"]',
      ),
    )
    .selectText(Selector('[data-demo-row="forward"] .word-input'))
    .typeText(Selector('[data-demo-row="forward"] .word-input'), 'forward')
    .pressKey('enter')
    .expect(status.textContent)
    .contains('shellback-ledger-row-word-commit')
    .expect(inspector.textContent)
    .contains('"verb": "forward"')
    .expect(
      Selector('[data-demo-row="repeat"] [data-word-field="punctuation-open"]')
        .innerText,
    )
    .eql('[')
    .doubleClick(
      Selector('[data-demo-row="repeat"] [data-word-field="punctuation-open"]'),
    )
    .selectText(repeatRow.find('.word-input'))
    .typeText(repeatRow.find('.word-input'), '(')
    .pressKey('enter')
    .expect(repeatRow.find('.word-input').getAttribute('aria-invalid'))
    .eql('true')
    .pressKey('esc')
    .click(Selector('#language'))
    .click(Selector('#language option').withText('S-expression'))
    .expect(
      Selector('[data-demo-row="repeat"] [data-word-field="punctuation-open"]')
        .innerText,
    )
    .eql('(');
});

test('ROW-017 rejects a word snap that would make either row invalid', async t => {
  await t
    .expect(
      triggerWordDrop(
        '[data-demo-row="definition"] .ledger-word[data-word-field="verb"]',
        '[data-demo-row="repeat"] .ledger-word[data-word-field="verb"]',
      ),
    )
    .ok()
    .expect(repeatRow.getAttribute('data-word-drop-state'))
    .eql('invalid')
    .expect(repeatRow.find('.word-drop-label').textContent)
    .contains('Swap blocked: Expected')
    .expect(status.textContent)
    .contains('shellback-ledger-row-word-drop-rejected')
    .expect(inspector.textContent)
    .contains('"kind": "repeat"');
});

test.meta('requires', 'screenshots')(
  'ROW-012 visual states are captured for regression review',
  async t => {
    await t
      .resizeWindow(1440, 900)
      .takeScreenshot('current/shellback-ledger-row/desktop-default.png')
      .click(Selector('#word-target'))
      .click(Selector('#word-target option').withText('Incompatible word'))
      .takeScreenshot(
        'current/shellback-ledger-row/desktop-incompatible-target.png',
      )
      .click(Selector('#chunk-snap'))
      .click(Selector('#chunk-snap option').withText('Blocked snap'))
      .takeScreenshot('current/shellback-ledger-row/desktop-chunk-snap.png')
      .resizeWindow(390, 844)
      .takeScreenshot('current/shellback-ledger-row/mobile-default.png');
  },
);
