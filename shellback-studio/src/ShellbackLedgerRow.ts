import { css, html, LitElement, nothing, TemplateResult } from 'lit';
import { property, state } from 'lit/decorators.js';
import {
  ShellbackAtom,
  ShellbackAtomCommitDetail,
  ShellbackAtomDragStartDetail,
} from './ShellbackAtom.js';
import './shellback-atom.js';

export type ShellbackLedgerLanguage = 'snapscript' | 'logo' | 'sexpr';
export type ShellbackLedgerWordTarget = 'none' | 'compatible' | 'incompatible';
export type ShellbackLedgerNodeKind =
  | 'define'
  | 'repeat'
  | 'forward'
  | 'turn-right'
  | 'pen-state'
  | 'say'
  | 'call'
  | 'end-repeat'
  | 'end-define'
  | 'hat-green-flag'
  | 'end-hat';

export interface ShellbackLedgerRowNode {
  id: string;
  kind: ShellbackLedgerNodeKind;
  fields: Record<string, string>;
  wordTokens?: Partial<Record<ShellbackLedgerLanguage, Record<string, string>>>;
  depth?: number;
}

export interface ShellbackLedgerWordCommitDetail {
  nodeId: string;
  language: ShellbackLedgerLanguage;
  field: string;
  previousValue: string;
  value: string;
}

export interface ShellbackLedgerWordSwapDetail {
  language: ShellbackLedgerLanguage;
  sourceNodeId: string;
  sourceField: string;
  sourceValue: string;
  targetNodeId: string;
  targetField: string;
  targetValue: string;
}

export interface ShellbackLedgerWordDropRejectedDetail {
  sourceNodeId: string;
  sourceField: string;
  targetNodeId: string;
  targetField: string;
  reason: string;
}

export interface ShellbackLedgerWordValidation {
  valid: boolean;
  reason?: string;
  sourceValue?: string;
  targetValue?: string;
}

export interface ShellbackLedgerRowAtomCommitDetail extends ShellbackAtomCommitDetail {
  nodeId: string;
  field: string;
}

export interface ShellbackLedgerRowWordDragDetail extends ShellbackAtomDragStartDetail {
  nodeId: string;
  field: string;
}

export interface ShellbackLedgerRowLineDragDetail {
  nodeId: string;
  clientX: number;
  clientY: number;
}

type LedgerWordRole = 'keyword' | 'suffix' | 'punctuation';

interface LedgerWordSpec {
  value: string;
  aliases: string[];
}

interface LedgerRowHost extends HTMLElement {
  node: ShellbackLedgerRowNode;
  language: ShellbackLedgerLanguage;
  readonly: boolean;
  setWordDropPreview(
    preview: { field: string; valid: boolean; message: string } | undefined,
  ): void;
}

function expectedWordSpecs(
  node: ShellbackLedgerRowNode,
  language: ShellbackLedgerLanguage,
): Record<string, LedgerWordSpec> {
  const specs: Record<string, LedgerWordSpec> = {};
  const add = (field: string, value: string, ...aliases: string[]): void => {
    specs[field] = { value, aliases: [value, ...aliases] };
  };
  const addSExpressionOpen = (): void => {
    if (language === 'sexpr') add('punctuation-open', '(');
  };

  switch (node.kind) {
    case 'define':
      addSExpressionOpen();
      add('verb', language === 'sexpr' ? 'define' : 'to');
      if (language === 'snapscript') {
        add('first-connector', 'of');
        add('second-connector', 'with');
      }
      break;
    case 'repeat':
      if (language === 'sexpr') add('punctuation-open', '(');
      if (language === 'logo') add('punctuation-open', '[');
      add('verb', 'repeat');
      break;
    case 'forward': {
      addSExpressionOpen();
      let forwardVerb = 'move';
      if (language === 'logo') forwardVerb = 'fd';
      if (language === 'sexpr') forwardVerb = 'forward';
      add('verb', forwardVerb, ...(language === 'logo' ? ['forward'] : []));
      if (language === 'snapscript') add('unit', 'steps');
      break;
    }
    case 'turn-right':
      addSExpressionOpen();
      if (language === 'logo') add('verb', 'rt', 'right');
      else add('verb', 'right');
      if (language === 'snapscript') add('unit', 'degrees');
      break;
    case 'pen-state':
      add('verb', 'pen');
      break;
    case 'say':
      addSExpressionOpen();
      add(
        'verb',
        language === 'logo' ? 'print' : 'say',
        ...(language === 'logo' ? ['pr'] : []),
      );
      if (language === 'snapscript') {
        add('text-open-0', 'text');
        add('text-close-0', 'end');
        add('text-close-1', 'text');
      }
      break;
    case 'call':
      if (language !== 'snapscript') add('punctuation-open', '(');
      if (language === 'snapscript') {
        add('connector', 'of');
        add('second-connector', 'with');
      }
      break;
    case 'end-repeat':
      if (language === 'logo') add('punctuation-close', ']');
      else if (language === 'sexpr') add('punctuation-close', ')');
      else add('verb', 'end');
      break;
    case 'end-define':
      if (language === 'sexpr') {
        add('punctuation-close-0', ')');
        add('punctuation-close-1', ')');
      } else add('verb', 'end');
      break;
    case 'hat-green-flag':
      add('when', 'when');
      add('green', 'green');
      add('flag', 'flag');
      add('clicked', 'clicked');
      break;
    case 'end-hat':
      add('verb', 'end');
      break;
    default:
      break;
  }
  return specs;
}

export function validateShellbackLedgerWordTokens(
  node: ShellbackLedgerRowNode,
  language: ShellbackLedgerLanguage,
  tokens: Record<string, string>,
): ShellbackLedgerWordValidation {
  const specs = expectedWordSpecs(node, language);
  for (const [field, spec] of Object.entries(specs)) {
    const value = tokens[field] ?? spec.value;
    if (
      !spec.aliases.some(alias => alias.toLowerCase() === value.toLowerCase())
    ) {
      return {
        valid: false,
        reason: `Expected "${spec.aliases.join('" or "')}" here; received "${value}".`,
      };
    }
  }
  return { valid: true };
}

export function validateShellbackLedgerWordSwap(
  source: ShellbackLedgerRowNode,
  sourceLanguage: ShellbackLedgerLanguage,
  sourceField: string,
  target: ShellbackLedgerRowNode,
  targetLanguage: ShellbackLedgerLanguage,
  targetField: string,
): ShellbackLedgerWordValidation {
  const sourceSpecs = expectedWordSpecs(source, sourceLanguage);
  const targetSpecs = expectedWordSpecs(target, targetLanguage);
  const sourceSpec = sourceSpecs[sourceField];
  const targetSpec = targetSpecs[targetField];
  if (!sourceSpec || !targetSpec) {
    return { valid: false, reason: 'A word token is no longer available.' };
  }

  const sourceTokens = { ...source.wordTokens?.[sourceLanguage] };
  const targetTokens = { ...target.wordTokens?.[targetLanguage] };
  const sourceValue = sourceTokens[sourceField] ?? sourceSpec.value;
  const targetValue = targetTokens[targetField] ?? targetSpec.value;
  sourceTokens[sourceField] = targetValue;
  targetTokens[targetField] = sourceValue;

  const sourceValidation = validateShellbackLedgerWordTokens(
    source,
    sourceLanguage,
    sourceTokens,
  );
  if (!sourceValidation.valid) return sourceValidation;
  const targetValidation = validateShellbackLedgerWordTokens(
    target,
    targetLanguage,
    targetTokens,
  );
  if (!targetValidation.valid) return targetValidation;
  return { valid: true, sourceValue, targetValue };
}

const rowStyles = css`
  shellback-ledger-row {
    position: relative;
    display: grid;
    grid-template-columns:
      calc(3.25rem + var(--row-hunk-depth) * 2.75rem)
      minmax(0, 1fr);
    align-items: center;
    margin-inline-start: calc(var(--row-hunk-depth) * -2.75rem);
    min-height: 3.5rem;
    color: var(--shellback-color-ink, #231f1b);
    background: transparent;
    outline: 0;
  }

  shellback-ledger-row::after {
    position: absolute;
    right: 0;
    bottom: 0;
    left: 0;
    height: 1px;
    background: var(--shellback-color-border-subtle, #ddd1bf);
    content: '';
  }

  shellback-ledger-row:hover {
    background: transparent;
  }

  shellback-ledger-row[selected] .row-expression {
    position: relative;
    z-index: 1;
    background: var(--shellback-color-selection, #e1edf8);
    outline: 2px solid var(--shellback-color-selection-border, #1f5c52);
    outline-offset: -2px;
  }

  shellback-ledger-row[hierarchy-selection][selected] .row-expression {
    background: var(--shellback-color-selection-hierarchy, #3d77aa);
  }

  shellback-ledger-row:focus-visible {
    z-index: 2;
    outline: 3px solid var(--shellback-color-focus, #1f5c52);
    outline-offset: -3px;
  }

  shellback-ledger-row[selected] .ledger-word {
    border-color: var(--shellback-color-border, #6e7f79);
    background: var(--shellback-color-surface-raised, #fffdf7);
  }

  .ledger-gutter {
    align-self: stretch;
    display: flex;
    min-width: 3.25rem;
    min-height: 2.75rem;
    align-items: center;
    justify-content: start;
    box-sizing: border-box;
    border: 0;
    border-right: 1px solid var(--shellback-color-border-subtle, #d2c6b4);
    padding: 0 0.65rem 0 0.35rem;
    color: var(--shellback-color-ink-muted, #756c60);
    background: var(--shellback-color-surface-muted, #e9e2d2);
    font:
      0.7rem/1 ui-monospace,
      SFMono-Regular,
      Consolas,
      monospace;
    cursor: grab;
    touch-action: none;
  }

  .ledger-gutter:focus-visible {
    outline: 3px solid var(--shellback-color-focus, #1f5c52);
    outline-offset: -3px;
  }

  .ledger-gutter:disabled {
    color: var(--shellback-color-disabled, GrayText);
    background: var(--shellback-color-disabled-surface, #e9e2d2);
    cursor: default;
  }

  .line-number {
    position: absolute;
    left: 0.35rem;
    white-space: pre;
  }

  .row-expression {
    display: flex;
    align-items: center;
    gap: 0.45rem;
    min-width: 0;
    min-height: 2.75rem;
    align-self: stretch;
    padding: 0.35rem 1rem 0.35rem 0.25rem;
    background: var(
      --hunk-selection-surface,
      var(--shellback-color-canvas, #fbf8f1)
    );
  }

  .row-expression shellback-atom {
    transform: translateY(calc((1.1rem + 0.35rem) / 2));
  }

  shellback-ledger-row[data-word-target='compatible'] shellback-atom {
    filter: drop-shadow(0 0 0.25rem var(--shellback-color-drop-valid, #1f5c52));
  }

  shellback-ledger-row[data-word-target='incompatible'] shellback-atom {
    filter: drop-shadow(
      0 0 0.25rem var(--shellback-color-drop-invalid, #9e352e)
    );
  }

  shellback-ledger-row[data-rail='procedure'] {
    --rail-color: var(--shellback-color-procedure, #6e3b52);
  }

  shellback-ledger-row[data-rail='control'] {
    --rail-color: var(--shellback-color-control, #6e3b52);
  }

  shellback-ledger-row[data-rail='command'] {
    --rail-color: var(--shellback-color-command, #6e3b52);
  }

  .keyword,
  .suffix,
  .punctuation {
    flex: 0 0 auto;
    font:
      500 1rem/1.25 ui-monospace,
      SFMono-Regular,
      Consolas,
      monospace;
  }

  .keyword {
    color: var(--rail-color, #6e3b52);
  }

  .ledger-word {
    display: inline-flex;
    min-width: 2.75rem;
    min-height: 2.75rem;
    align-items: center;
    justify-content: center;
    box-sizing: border-box;
    border: 1px solid transparent;
    border-radius: 0.25rem;
    padding: 0 0.15rem;
    color: inherit;
    background: transparent;
    font:
      500 1rem/1.25 ui-monospace,
      SFMono-Regular,
      Consolas,
      monospace;
    cursor: grab;
    touch-action: none;
  }

  shellback-ledger-row[hierarchy-selection] .ledger-word.keyword,
  shellback-ledger-row[hierarchy-selection] .ledger-word.suffix,
  shellback-ledger-row[hierarchy-selection] .ledger-word.punctuation {
    text-shadow:
      -0.1rem 0 0.02rem var(--shellback-color-canvas, #fbf8f1),
      0 0.1rem 0.02rem var(--shellback-color-canvas, #fbf8f1),
      0.1rem 0 0.02rem var(--shellback-color-canvas, #fbf8f1),
      0 -0.1rem 0.02rem var(--shellback-color-canvas, #fbf8f1);
  }

  shellback-ledger-hunk[selected] .row-expression {
    background: var(--shellback-color-selection, #e1edf8);
  }

  shellback-ledger-hunk[selected] shellback-ledger-row::after {
    display: none;
  }

  .ledger-word:focus-visible {
    outline: 3px solid var(--shellback-color-focus, #1f5c52);
    outline-offset: 1px;
  }

  .ledger-word.punctuation {
    min-width: 1.75rem;
    color: var(--shellback-color-literal, #2255aa);
  }

  .word-editor {
    position: relative;
    display: inline-grid;
    flex: 0 0 auto;
  }

  .word-input {
    min-width: 2ch;
    min-height: 2.25rem;
    box-sizing: border-box;
    border: 1px solid var(--shellback-color-primary, #004488);
    border-radius: 0.25rem;
    padding: 0.25rem 0.4rem;
    color: var(--shellback-color-ink, #111111);
    background: var(--shellback-color-surface-raised, #ffffff);
    font: inherit;
  }

  .word-input:focus-visible {
    outline: 3px solid var(--shellback-color-focus, #004488);
    outline-offset: 2px;
  }

  .word-input[aria-invalid='true'] {
    border: 2px solid var(--shellback-color-danger, #882244);
  }

  .word-error {
    position: absolute;
    z-index: 4;
    top: calc(100% + 0.1rem);
    left: 0;
    width: max-content;
    max-width: min(18rem, calc(100vw - 2rem));
    border: 1px solid var(--shellback-color-danger, #882244);
    border-radius: 0.2rem;
    padding: 0.2rem 0.35rem;
    color: var(--shellback-color-danger, #882244);
    background: var(--shellback-color-danger-surface, #ffbbcc);
    font:
      600 0.7rem/1.3 system-ui,
      sans-serif;
    white-space: normal;
  }

  .ledger-word.keyword {
    color: var(--rail-color, #6e3b52);
    font-weight: 700;
  }

  .ledger-word.suffix {
    color: var(--shellback-color-ink-muted, #756c60);
    font-weight: 500;
  }

  .suffix,
  .punctuation {
    color: var(--shellback-color-ink-muted, #756c60);
    font-weight: 500;
  }

  .word-target-label {
    position: absolute;
    z-index: 5;
    top: 0.25rem;
    right: 0.75rem;
    border: 1px solid currentColor;
    border-radius: 999px;
    padding: 0.1rem 0.4rem;
    color: var(--shellback-color-drop-invalid, #9e352e);
    background: var(--shellback-color-danger-surface, #fffdf7);
    font-size: 0.65rem;
    font-weight: 800;
    letter-spacing: 0.06em;
    text-transform: uppercase;
  }

  .word-drop-label {
    position: absolute;
    z-index: 5;
    top: 0.25rem;
    left: 50%;
    max-width: calc(100% - 1rem);
    border: 1px solid currentColor;
    border-radius: 999px;
    padding: 0.1rem 0.4rem;
    color: var(--shellback-color-drop-invalid, #882244);
    background: var(--shellback-color-danger-surface, #ffbbcc);
    font-size: 0.65rem;
    font-weight: 800;
    transform: translateX(-50%);
  }

  shellback-ledger-row[data-word-drop-state='valid'] .word-drop-label {
    color: var(--shellback-color-drop-valid, #006644);
    background: var(--shellback-color-success-surface, #bbddbb);
  }

  shellback-ledger-row[data-word-drop-state='valid']
    .ledger-word.word-drop-target {
    outline: 2px dashed var(--shellback-color-drop-valid, #006644);
    outline-offset: 1px;
    background: var(--shellback-color-success-surface, #bbddbb);
  }

  shellback-ledger-row[data-word-drop-state='invalid']
    .ledger-word.word-drop-target {
    outline: 3px double var(--shellback-color-drop-invalid, #882244);
    outline-offset: 1px;
    background: var(--shellback-color-danger-surface, #ffbbcc);
  }

  shellback-ledger-row[data-word-target='compatible'] .word-target-label {
    color: var(--shellback-color-drop-valid, #1f5c52);
    background: var(--shellback-color-success-surface, #fffdf7);
  }

  @media (forced-colors: active) {
    shellback-ledger-row[selected],
    shellback-ledger-row:focus-visible,
    shellback-ledger-row[data-word-target='compatible'],
    shellback-ledger-row[data-word-target='incompatible'] {
      outline: 2px solid Highlight;
    }

    .word-input[aria-invalid='true'],
    shellback-ledger-row[data-word-drop-state='invalid']
      .ledger-word.word-drop-target {
      outline: 3px double Mark;
    }

    shellback-ledger-row[data-word-drop-state='valid']
      .ledger-word.word-drop-target {
      outline: 2px dashed Highlight;
    }
  }
`;

export class ShellbackLedgerRow extends LitElement {
  static styles = rowStyles;

  @property({ type: Object })
  node: ShellbackLedgerRowNode = {
    id: '',
    kind: 'say',
    fields: { text: '' },
    depth: 0,
  };

  @property({ type: String })
  language: ShellbackLedgerLanguage = 'snapscript';

  @property({ type: Number })
  depth = 0;

  @property({ type: Number, attribute: 'line-number' })
  lineNumber = 1;

  @property({ type: Boolean, reflect: true })
  selected = false;

  @property({ type: Boolean, attribute: 'hierarchy-selection', reflect: true })
  hierarchySelection = false;

  @property({ type: Boolean, reflect: true })
  readonly = false;

  @property({ type: String, attribute: 'word-target', reflect: true })
  wordTarget: ShellbackLedgerWordTarget = 'none';

  @state()
  private editingWordField = '';

  @state()
  private wordDraft = '';

  @state()
  private wordError = '';

  @state()
  private wordDropPreview:
    { field: string; valid: boolean; message: string } | undefined;

  private previousWordValue = '';

  private lastTouchTap:
    { field: string; at: number; x: number; y: number } | undefined;

  private pointerDrag:
    | {
        type: 'line' | 'word';
        pointerId: number;
        startX: number;
        startY: number;
        started: boolean;
        field?: string;
        word?: string;
        pointerType?: string;
        targetRow?: LedgerRowHost;
        targetField?: string;
      }
    | undefined;

  protected createRenderRoot(): HTMLElement {
    return this;
  }

  connectedCallback(): void {
    super.connectedCallback();
    this.addEventListener('click', this.handleClick);
    this.addEventListener('keydown', this.handleKeydown);
    this.addEventListener('pointerdown', this.handleRowPointerDown);
    this.addEventListener('shellback-atom-commit', this.handleAtomCommit);
    this.addEventListener(
      'shellback-atom-drag-start',
      this.handleAtomDragStart,
    );
  }

  disconnectedCallback(): void {
    this.removePointerListeners();
    this.removeEventListener('click', this.handleClick);
    this.removeEventListener('keydown', this.handleKeydown);
    this.removeEventListener('pointerdown', this.handleRowPointerDown);
    this.removeEventListener('shellback-atom-commit', this.handleAtomCommit);
    this.removeEventListener(
      'shellback-atom-drag-start',
      this.handleAtomDragStart,
    );
    super.disconnectedCallback();
  }

  protected updated(): void {
    this.setAttribute('role', 'treeitem');
    this.tabIndex = 0;
    this.dataset.nodeId = this.node.id;
    this.dataset.wordTarget = this.wordTarget;
    this.dataset.rail = this.rail;
    this.dataset.container = String(
      this.node.kind === 'define' || this.node.kind === 'repeat',
    );
    this.style.setProperty(
      '--row-hunk-depth',
      String(this.enclosingHunkDepth()),
    );
    this.setAttribute('aria-level', String(this.depth + 1));
    this.setAttribute('aria-posinset', String(this.lineNumber));
    this.setAttribute('aria-selected', String(this.selected));
    const validation = validateShellbackLedgerWordTokens(
      this.node,
      this.language,
      this.node.wordTokens?.[this.language] ?? {},
    );
    const syntaxInvalid = Boolean(this.wordError) || !validation.valid;
    this.dataset.syntaxInvalid = String(syntaxInvalid);
    if (this.wordDropPreview) {
      this.dataset.wordDropState = this.wordDropPreview.valid
        ? 'valid'
        : 'invalid';
    } else {
      delete this.dataset.wordDropState;
    }
    if (syntaxInvalid) this.setAttribute('aria-invalid', 'true');
    else this.removeAttribute('aria-invalid');
    this.setAttribute(
      'aria-label',
      syntaxInvalid ? `${this.speakable}; syntax error` : this.speakable,
    );
  }

  private get rail(): string {
    if (this.node.kind === 'define') return 'procedure';
    if (this.node.kind === 'repeat') return 'control';
    return 'command';
  }

  private get speakable(): string {
    switch (this.node.kind) {
      case 'define':
        if (this.language === 'snapscript') {
          return `to ${this.node.fields.name} of ${this.node.fields.firstArgument} with ${this.node.fields.secondArgument}`;
        }
        return `${this.wordValue('verb', this.language === 'sexpr' ? 'define' : 'to')} ${this.node.fields.name}`;
      case 'repeat':
        return `${this.wordValue('verb', 'repeat')} ${this.node.fields.count}`;
      case 'forward': {
        let defaultVerb = 'move';
        if (this.language === 'logo') defaultVerb = 'fd';
        if (this.language === 'sexpr') defaultVerb = 'forward';
        return `${this.wordValue('verb', defaultVerb)} ${this.node.fields.amount} ${this.wordValue('unit', 'steps')}`;
      }
      case 'turn-right':
        return `${this.wordValue('verb', this.language === 'logo' ? 'rt' : 'right')} ${this.node.fields.angle} ${this.wordValue('unit', 'degrees')}`;
      case 'pen-state':
        return `${this.wordValue('verb', 'pen')} ${this.node.fields.state}`;
      case 'say':
        if (this.language === 'snapscript') {
          return `say text ${this.node.fields.text} end text`;
        }
        return `${this.wordValue('verb', this.language === 'logo' ? 'print' : 'say')} ${this.node.fields.text}`;
      case 'call':
        if (this.language === 'snapscript') {
          return `${this.node.fields.name} of ${this.node.fields.firstArgument} with ${this.node.fields.secondArgument}`;
        }
        return `${this.node.fields.name} of ${this.node.fields.firstArgument}`;
      case 'end-repeat':
      case 'end-define':
        return 'end';
      case 'hat-green-flag':
        return 'when green flag clicked';
      case 'end-hat':
        return 'end';
      default:
        return '';
    }
  }

  private wordValue(field: string, fallback: string): string {
    return this.node.wordTokens?.[this.language]?.[field] ?? fallback;
  }

  private wordErrorId(field: string): string {
    return `word-error-${encodeURIComponent(this.node.id)}-${encodeURIComponent(field)}`;
  }

  private wordDropLabelId(): string {
    return `word-drop-${encodeURIComponent(this.node.id)}`;
  }

  private enclosingHunkDepth(): number {
    let depth = 0;
    let ancestor = this.parentElement;
    while (ancestor) {
      if (ancestor.localName === 'shellback-ledger-hunk') depth += 1;
      ancestor = ancestor.parentElement;
    }
    return depth;
  }

  private atom(
    field: string,
    label: string,
    kind: 'number' | 'identifier' | 'text',
  ): TemplateResult {
    return html`
      <shellback-atom
        data-field=${field}
        label=${label}
        kind=${kind}
        .value=${this.node.fields[field] ?? ''}
        ?readonly=${this.readonly}
      ></shellback-atom>
    `;
  }

  private word(
    field: string,
    value: string,
    className: LedgerWordRole,
  ): TemplateResult {
    const currentValue = this.wordValue(field, value);
    if (this.editingWordField === field) {
      const errorId = this.wordErrorId(field);
      return html`
        <span class="word-editor ${className}">
          <input
            class="word-input"
            data-word-field=${field}
            aria-label=${`Edit ${className} ${currentValue}`}
            aria-describedby=${this.wordError ? errorId : nothing}
            aria-invalid=${this.wordError ? 'true' : nothing}
            .value=${this.wordDraft}
            size=${Math.max(1, this.wordDraft.length)}
            ?readonly=${this.readonly}
            @input=${this.handleWordInput}
            @keydown=${(event: KeyboardEvent) =>
              this.handleWordEditKeydown(event, field)}
            @blur=${() => this.commitWordEdit(field)}
          />
          ${
            this.wordError
              ? html`<span class="word-error" id=${errorId} role="status"
                  >${this.wordError}</span
                >`
              : nothing
          }
        </span>
      `;
    }
    const dropTarget = this.wordDropPreview?.field === field;
    return html`
      <button
        class=${`ledger-word ${className}${dropTarget ? ' word-drop-target' : ''}`}
        type="button"
        data-word-field=${field}
        data-word=${currentValue}
        data-word-expected=${value}
        aria-describedby=${dropTarget ? this.wordDropLabelId() : nothing}
        aria-label=${`Edit or drag ${className} ${currentValue}`}
        title=${
          dropTarget
            ? this.wordDropPreview?.message
            : 'Double-click or double-tap to edit; drag to swap'
        }
        ?disabled=${this.readonly}
        @pointerdown=${(event: PointerEvent) =>
          this.startWordPointerDrag(event, field, currentValue)}
        @dblclick=${(event: MouseEvent) =>
          this.startWordEditing(event, field, currentValue)}
        @keydown=${(event: KeyboardEvent) =>
          this.handleWordKeydown(event, field, currentValue)}
      >
        ${currentValue}
      </button>
    `;
  }

  private words(
    field: string,
    phrase: string,
    className: 'keyword' | 'suffix',
  ): TemplateResult[] {
    return phrase
      .split(/\s+/)
      .filter(Boolean)
      .map((value, index) => this.word(`${field}-${index}`, value, className));
  }

  private renderExpression(): TemplateResult {
    switch (this.node.kind) {
      case 'define':
        if (this.language === 'sexpr') {
          return html`${this.word('punctuation-open', '(', 'punctuation')}${this.word(
            'verb',
            'define',
            'keyword',
          )}${this.atom('name', 'Procedure name', 'identifier')}`;
        }
        return this.language === 'snapscript'
          ? html`${this.word('verb', 'to', 'keyword')}${this.atom(
              'name',
              'Procedure name',
              'identifier',
            )}${this.word('first-connector', 'of', 'suffix')}${this.atom(
              'firstArgument',
              'First parameter',
              'identifier',
            )}${this.word('second-connector', 'with', 'suffix')}${this.atom(
              'secondArgument',
              'Second parameter',
              'identifier',
            )}`
          : html`${this.word('verb', 'to', 'keyword')}${this.atom(
              'name',
              'Procedure name',
              'identifier',
            )}`;
      case 'repeat':
        if (this.language === 'logo') {
          return html`${this.word('verb', 'repeat', 'keyword')}${this.atom(
            'count',
            'Repeat count',
            'number',
          )}${this.word('punctuation-open', '[', 'punctuation')}`;
        }
        if (this.language === 'sexpr') {
          return html`${this.word('punctuation-open', '(', 'punctuation')}${this.word(
            'verb',
            'repeat',
            'keyword',
          )}${this.atom('count', 'Repeat count', 'number')}`;
        }
        return html`${this.word('verb', 'repeat', 'keyword')}${this.atom(
          'count',
          'Repeat count',
          'number',
        )}`;
      case 'forward': {
        let keyword = 'move';
        if (this.language === 'logo') keyword = 'fd';
        if (this.language === 'sexpr') keyword = 'forward';
        return html`${
          this.language === 'sexpr'
            ? this.word('punctuation-open', '(', 'punctuation')
            : ''
        }${this.word('verb', keyword, 'keyword')}${this.atom(
          'amount',
          'Forward amount',
          'text',
        )}${
          this.language === 'snapscript'
            ? this.word('unit', 'steps', 'suffix')
            : ''
        }`;
      }
      case 'turn-right': {
        let keyword = 'right';
        if (this.language === 'logo') keyword = 'rt';
        return html`${
          this.language === 'sexpr'
            ? this.word('punctuation-open', '(', 'punctuation')
            : ''
        }${this.word('verb', keyword, 'keyword')}${this.atom(
          'angle',
          'Turn angle',
          'number',
        )}${
          this.language === 'snapscript'
            ? this.word('unit', 'degrees', 'suffix')
            : ''
        }`;
      }
      case 'pen-state':
        return html`${this.word('verb', 'pen', 'keyword')}${this.atom(
          'state',
          'Pen state',
          'identifier',
        )}`;
      case 'say': {
        if (this.language === 'snapscript') {
          return html`${this.word('verb', 'say', 'keyword')}${this.words(
            'text-open',
            'text',
            'suffix',
          )}${this.atom('text', 'Message', 'text')}${this.words(
            'text-close',
            'end text',
            'suffix',
          )}`;
        }
        return html`${
          this.language === 'sexpr'
            ? this.word('punctuation-open', '(', 'punctuation')
            : ''
        }${this.word(
          'verb',
          this.language === 'logo' ? 'print' : 'say',
          'keyword',
        )}${this.atom('text', 'Message', 'text')}`;
      }
      case 'call': {
        if (this.language === 'snapscript') {
          return html`${this.atom(
            'name',
            'Procedure name',
            'identifier',
          )}${this.word('connector', 'of', 'suffix')}${this.atom(
            'firstArgument',
            'First argument',
            'text',
          )}${this.word('second-connector', 'with', 'suffix')}${this.atom(
            'secondArgument',
            'Second argument',
            'text',
          )}`;
        }
        return html`${this.word('punctuation-open', '(', 'punctuation')}${this.atom(
          'name',
          'Procedure name',
          'identifier',
        )}${this.atom('firstArgument', 'First argument', 'text')}`;
      }
      case 'end-repeat':
        if (this.language === 'logo') {
          return this.word('punctuation-close', ']', 'punctuation');
        }
        if (this.language === 'sexpr') {
          return this.word('punctuation-close', ')', 'punctuation');
        }
        return this.word('verb', 'end', 'keyword');
      case 'end-define':
        if (this.language === 'sexpr') {
          return html`${this.word(
            'punctuation-close-0',
            ')',
            'punctuation',
          )}${this.word('punctuation-close-1', ')', 'punctuation')}`;
        }
        return this.word('verb', 'end', 'keyword');
      case 'hat-green-flag':
        return html`${this.word('when', 'when', 'keyword')}${this.word(
          'green',
          'green',
          'suffix',
        )}${this.word('flag', 'flag', 'suffix')}${this.word(
          'clicked',
          'clicked',
          'suffix',
        )}`;
      case 'end-hat':
        return this.word('verb', 'end', 'keyword');
      default:
        return html``;
    }
  }

  private dispatchRowEvent<T>(name: string, detail: T): void {
    const EventConstructor =
      this.ownerDocument.defaultView?.CustomEvent ?? CustomEvent;
    this.dispatchEvent(
      new EventConstructor<T>(name, {
        bubbles: true,
        composed: true,
        detail,
      }),
    );
  }

  private startWordEditing(
    event: Event,
    field: string,
    currentValue: string,
  ): void {
    event.preventDefault();
    event.stopPropagation();
    if (this.readonly || this.editingWordField) return;
    this.editingWordField = field;
    this.previousWordValue = currentValue;
    this.wordDraft = currentValue;
    this.wordError = '';
    this.updateComplete.then(() => {
      this.querySelector<HTMLInputElement>('.word-input')?.focus();
    });
  }

  private handleWordInput = (event: Event): void => {
    this.wordDraft = (event.currentTarget as HTMLInputElement).value;
    const tokens = {
      ...this.node.wordTokens?.[this.language],
      [this.editingWordField]: this.wordDraft,
    };
    const validation = validateShellbackLedgerWordTokens(
      this.node,
      this.language,
      tokens,
    );
    this.wordError = validation.reason ?? '';
  };

  private handleWordEditKeydown(event: KeyboardEvent, field: string): void {
    if (event.key === 'Enter') {
      event.preventDefault();
      this.commitWordEdit(field);
    } else if (event.key === 'Escape') {
      event.preventDefault();
      this.cancelWordEdit(field);
    }
  }

  private commitWordEdit(field: string): void {
    if (this.editingWordField !== field || this.readonly) return;
    const tokens = {
      ...this.node.wordTokens?.[this.language],
      [field]: this.wordDraft,
    };
    const validation = validateShellbackLedgerWordTokens(
      this.node,
      this.language,
      tokens,
    );
    if (!validation.valid) {
      this.wordError = validation.reason ?? 'Invalid syntax.';
      return;
    }
    if (this.wordDraft !== this.previousWordValue) {
      this.dispatchRowEvent<ShellbackLedgerWordCommitDetail>(
        'shellback-ledger-row-word-commit',
        {
          nodeId: this.node.id,
          language: this.language,
          field,
          previousValue: this.previousWordValue,
          value: this.wordDraft,
        },
      );
    }
    this.finishWordEditing(field);
  }

  private cancelWordEdit(field: string): void {
    if (this.editingWordField !== field) return;
    this.finishWordEditing(field);
  }

  private finishWordEditing(field: string): void {
    this.editingWordField = '';
    this.wordDraft = '';
    this.wordError = '';
    this.updateComplete.then(() => {
      for (const button of this.querySelectorAll<HTMLButtonElement>(
        '.ledger-word',
      )) {
        if (button.dataset.wordField === field) {
          button.focus();
          break;
        }
      }
    });
  }

  setWordDropPreview(
    preview: { field: string; valid: boolean; message: string } | undefined,
  ): void {
    if (
      this.wordDropPreview?.field === preview?.field &&
      this.wordDropPreview?.valid === preview?.valid &&
      this.wordDropPreview?.message === preview?.message
    ) {
      return;
    }
    this.wordDropPreview = preview;
  }

  private previewWordDropAt(clientX: number, clientY: number): void {
    const drag = this.pointerDrag;
    if (!drag?.started || drag.type !== 'word' || !drag.field) return;
    const target = this.ownerDocument
      .elementFromPoint(clientX, clientY)
      ?.closest<HTMLButtonElement>('.ledger-word[data-word-field]');
    const targetRow = target?.closest<LedgerRowHost>('shellback-ledger-row');
    const targetField = target?.dataset.wordField;
    if (
      !targetRow ||
      !targetField ||
      targetRow.readonly ||
      (targetRow === this && targetField === drag.field)
    ) {
      drag.targetRow?.setWordDropPreview(undefined);
      drag.targetRow = undefined;
      drag.targetField = undefined;
      return;
    }
    if (drag.targetRow && drag.targetRow !== targetRow) {
      drag.targetRow.setWordDropPreview(undefined);
    }
    const validation = validateShellbackLedgerWordSwap(
      this.node,
      this.language,
      drag.field,
      targetRow.node,
      targetRow.language,
      targetField,
    );
    const message = validation.valid
      ? 'Word swap available.'
      : `Swap blocked: ${validation.reason}`;
    targetRow.setWordDropPreview({
      field: targetField,
      valid: validation.valid,
      message,
    });
    drag.targetRow = targetRow;
    drag.targetField = targetField;
  }

  private finishWordDrop(): void {
    const drag = this.pointerDrag;
    const targetRow = drag?.targetRow;
    const targetField = drag?.targetField;
    if (!drag?.started || drag.type !== 'word' || !drag.field) return;
    if (!targetRow || !targetField) return;

    const validation = validateShellbackLedgerWordSwap(
      this.node,
      this.language,
      drag.field,
      targetRow.node,
      targetRow.language,
      targetField,
    );
    if (!validation.valid) {
      const reason = validation.reason ?? 'The word swap is invalid.';
      targetRow.setWordDropPreview({
        field: targetField,
        valid: false,
        message: `Swap blocked: ${reason}`,
      });
      this.dispatchRowEvent<ShellbackLedgerWordDropRejectedDetail>(
        'shellback-ledger-row-word-drop-rejected',
        {
          sourceNodeId: this.node.id,
          sourceField: drag.field,
          targetNodeId: targetRow.node.id,
          targetField,
          reason,
        },
      );
      return;
    }

    targetRow.setWordDropPreview(undefined);
    this.dispatchRowEvent<ShellbackLedgerWordSwapDetail>(
      'shellback-ledger-row-word-swap',
      {
        language: this.language,
        sourceNodeId: this.node.id,
        sourceField: drag.field,
        sourceValue: validation.sourceValue ?? '',
        targetNodeId: targetRow.node.id,
        targetField,
        targetValue: validation.targetValue ?? '',
      },
    );
  }

  private startPointerDrag(
    event: PointerEvent,
    type: 'line' | 'word',
    field?: string,
    word?: string,
  ): void {
    if (this.readonly || event.button !== 0) return;
    this.pointerDrag = {
      type,
      field,
      word,
      pointerId: event.pointerId,
      startX: event.clientX,
      startY: event.clientY,
      started: false,
      pointerType: event.pointerType,
    };
    this.dataset.dragKind = type;
    const view = this.ownerDocument.defaultView;
    view?.addEventListener('pointermove', this.handlePointerMove);
    view?.addEventListener('pointerup', this.handlePointerUp);
    view?.addEventListener('pointercancel', this.handlePointerCancel);
  }

  private startWordPointerDrag(
    event: PointerEvent,
    field: string,
    word: string,
  ): void {
    this.startPointerDrag(event, 'word', field, word);
  }

  private startLinePointerDrag = (event: PointerEvent): void => {
    this.startPointerDrag(event, 'line');
  };

  private handlePointerMove = (event: PointerEvent): void => {
    const drag = this.pointerDrag;
    if (!drag || event.pointerId !== drag.pointerId) return;
    if (!drag.started) {
      if (
        Math.hypot(event.clientX - drag.startX, event.clientY - drag.startY) < 6
      ) {
        return;
      }
      drag.started = true;
      if (drag.type === 'line') {
        this.dispatchRowEvent<ShellbackLedgerRowLineDragDetail>(
          'shellback-ledger-row-line-drag-start',
          {
            nodeId: this.node.id,
            clientX: event.clientX,
            clientY: event.clientY,
          },
        );
        return;
      }
      this.dispatchRowEvent<ShellbackLedgerRowWordDragDetail>(
        'shellback-ledger-row-word-drag-start',
        {
          nodeId: this.node.id,
          field: drag.field ?? '',
          label: drag.word ?? '',
          kind: 'text',
          value: drag.word ?? '',
          clientX: event.clientX,
          clientY: event.clientY,
        },
      );
    }
    if (drag.type === 'word') {
      this.previewWordDropAt(event.clientX, event.clientY);
    }
  };

  private handlePointerUp = (event: PointerEvent): void => {
    if (event.pointerId !== this.pointerDrag?.pointerId) return;
    const drag = this.pointerDrag;
    if (drag?.type === 'word' && drag.started) {
      this.previewWordDropAt(event.clientX, event.clientY);
      this.finishWordDrop();
    } else if (
      drag?.type === 'word' &&
      drag.pointerType === 'touch' &&
      !drag.started
    ) {
      const previousTap = this.lastTouchTap;
      const isDoubleTap =
        previousTap !== undefined &&
        previousTap.field === drag.field &&
        event.timeStamp - previousTap.at < 400 &&
        Math.hypot(
          event.clientX - previousTap.x,
          event.clientY - previousTap.y,
        ) < 28;
      this.lastTouchTap = isDoubleTap
        ? undefined
        : {
            field: drag.field ?? '',
            at: event.timeStamp,
            x: event.clientX,
            y: event.clientY,
          };
      if (isDoubleTap && drag.field) {
        this.startWordEditing(event, drag.field, drag.word ?? '');
      }
    }
    this.removePointerListeners();
  };

  private handlePointerCancel = (event: PointerEvent): void => {
    const drag = this.pointerDrag;
    if (event.pointerId !== drag?.pointerId) return;
    drag.targetRow?.setWordDropPreview(undefined);
    this.removePointerListeners();
  };

  private removePointerListeners(): void {
    const view = this.ownerDocument.defaultView;
    view?.removeEventListener('pointermove', this.handlePointerMove);
    view?.removeEventListener('pointerup', this.handlePointerUp);
    view?.removeEventListener('pointercancel', this.handlePointerCancel);
    this.pointerDrag = undefined;
    delete this.dataset.dragKind;
  }

  private handleWordKeydown(
    event: KeyboardEvent,
    field: string,
    word: string,
  ): void {
    if (!['Enter', ' '].includes(event.key) || this.readonly) return;
    event.preventDefault();
    this.dispatchRowEvent<ShellbackLedgerRowWordDragDetail>(
      'shellback-ledger-row-word-drag-start',
      {
        nodeId: this.node.id,
        field,
        label: word,
        kind: 'text',
        value: word,
        clientX: 0,
        clientY: 0,
      },
    );
  }

  private handleLineKeydown = (event: KeyboardEvent): void => {
    if (!['Enter', ' '].includes(event.key) || this.readonly) return;
    event.preventDefault();
    this.dispatchRowEvent<ShellbackLedgerRowLineDragDetail>(
      'shellback-ledger-row-line-drag-start',
      {
        nodeId: this.node.id,
        clientX: 0,
        clientY: 0,
      },
    );
  };

  private handleLineClick = (event: MouseEvent): void => {
    if (this.readonly) return;
    event.stopPropagation();
    this.dispatchRowEvent('shellback-ledger-row-select', {
      nodeId: this.node.id,
    });
  };

  private handleAtomCommit = (event: Event): void => {
    const atom = (event.target as Element).closest<ShellbackAtom>(
      'shellback-atom',
    );
    const field = atom?.dataset.field;
    if (!atom || !field) return;
    event.stopPropagation();
    this.dispatchRowEvent<ShellbackLedgerRowAtomCommitDetail>(
      'shellback-ledger-row-atom-commit',
      {
        nodeId: this.node.id,
        field,
        ...(event as CustomEvent<ShellbackAtomCommitDetail>).detail,
      },
    );
  };

  private handleAtomDragStart = (event: Event): void => {
    const atom = (event.target as Element).closest<ShellbackAtom>(
      'shellback-atom',
    );
    const field = atom?.dataset.field;
    if (!atom || !field || this.readonly) return;
    event.stopPropagation();
    this.dispatchRowEvent<ShellbackLedgerRowWordDragDetail>(
      'shellback-ledger-row-word-drag-start',
      {
        nodeId: this.node.id,
        field,
        ...(event as CustomEvent<ShellbackAtomDragStartDetail>).detail,
      },
    );
  };

  private handleClick = (event: Event): void => {
    if ((event.target as Element).closest('shellback-atom, button, input')) {
      return;
    }
    this.dispatchRowEvent('shellback-ledger-row-select', {
      nodeId: this.node.id,
    });
  };

  private handleRowPointerDown = (event: PointerEvent): void => {
    if (
      event.defaultPrevented ||
      (event.target as Element).closest('shellback-atom, button, input')
    ) {
      return;
    }
    this.startPointerDrag(event, 'line');
  };

  private handleKeydown = (event: KeyboardEvent): void => {
    if (event.target !== this || !['Enter', ' '].includes(event.key)) return;
    event.preventDefault();
    this.dispatchRowEvent('shellback-ledger-row-select', {
      nodeId: this.node.id,
    });
  };

  render() {
    let targetLabel = '';
    if (this.wordTarget === 'compatible') targetLabel = 'Compatible word';
    if (this.wordTarget === 'incompatible') targetLabel = 'Incompatible word';

    return html`
      <style>
        ${rowStyles.cssText}
      </style>
      <button
        class="ledger-gutter line-drag-target"
        type="button"
        data-drag-kind="line"
        aria-label=${`Drag line ${this.speakable}`}
        style=${`--row-hunk-depth: ${this.enclosingHunkDepth()}`}
        ?disabled=${this.readonly}
        @pointerdown=${(event: PointerEvent) =>
          this.startLinePointerDrag(event)}
        @click=${this.handleLineClick}
        @keydown=${this.handleLineKeydown}
      >
        <span class="line-number"
          >${String(this.lineNumber).padStart(3, ' ')}</span
        >
      </button>
      <span class="row-expression"> ${this.renderExpression()} </span>
      ${
        targetLabel
          ? html`<span class="word-target-label" aria-hidden="true"
              >${targetLabel}</span
            >`
          : ''
      }
      ${
        this.wordDropPreview
          ? html`<span
              class="word-drop-label"
              id=${this.wordDropLabelId()}
              role="status"
              aria-live="polite"
              >${this.wordDropPreview.message}</span
            >`
          : ''
      }
    `;
  }
}
