import { css, html, LitElement, nothing } from 'lit';
import { property, state } from 'lit/decorators.js';

export type ShellbackAtomKind = 'number' | 'identifier' | 'text';

export interface ShellbackAtomEditDetail {
  label: string;
  kind: ShellbackAtomKind;
  value: string;
}

export interface ShellbackAtomCommitDetail extends ShellbackAtomEditDetail {
  previousValue: string;
}

export interface ShellbackAtomDragStartDetail extends ShellbackAtomEditDetail {
  clientX: number;
  clientY: number;
}

const unicodeIdentifier = /^[\p{L}\p{N}_][\p{L}\p{N}_-]*$/u;

const atomStyles = css`
  :host {
    display: inline-flex;
    max-width: 100%;
    min-width: 0;
    color: var(--shellback-color-ink, #231f1b);
    font:
      500 1rem/1.25 ui-monospace,
      SFMono-Regular,
      Consolas,
      monospace;
    vertical-align: baseline;
  }

  shellback-atom {
    display: inline-flex;
    max-width: 100%;
    min-width: 0;
    color: var(--shellback-color-ink, #231f1b);
    font:
      500 1rem/1.25 ui-monospace,
      SFMono-Regular,
      Consolas,
      monospace;
    vertical-align: baseline;
  }

  .atom-control,
  .atom-input {
    min-width: 2ch;
    min-height: 2.75rem;
    box-sizing: border-box;
    width: var(--atom-field-width, 8ch);
    max-width: 100%;
    border: 1px solid var(--shellback-color-border, #a98f70);
    border-radius: 0.32rem;
    padding: 0.4rem 0.58rem;
    color: inherit;
    background: var(--shellback-color-surface-raised, #fffdf7);
    font: inherit;
    line-height: 1.25;
  }

  .atom-control {
    overflow: hidden;
    text-align: center;
    text-overflow: ellipsis;
    touch-action: none;
    white-space: nowrap;
    cursor: text;
  }

  .atom-control:hover:not(:disabled) {
    border-color: var(--shellback-color-primary, #6e3b52);
    background: var(--shellback-color-hover, #fff8ea);
  }

  .atom-control:focus-visible,
  .atom-input:focus-visible {
    outline: 3px solid var(--shellback-color-focus, #1f5c52);
    outline-offset: 2px;
  }

  .atom-control:disabled {
    border-style: dashed;
    color: var(--shellback-color-disabled, #756c60);
    background: var(--shellback-color-disabled-surface, #eee7dc);
    cursor: default;
  }

  .atom-input {
    box-shadow: inset 0 0 0 1px var(--shellback-color-primary, #6e3b52);
    text-align: center;
  }

  [aria-invalid='true'] {
    border-color: var(--shellback-color-danger, #9e352e);
    box-shadow: inset 0 0 0 1px var(--shellback-color-danger, #9e352e);
  }

  .atom-shell {
    display: inline-grid;
    width: var(--atom-field-width, 8ch);
    max-width: 100%;
    min-width: 0;
    gap: 0.35rem;
    grid-template-rows: auto 1.1rem;
  }

  .atom-error-slot {
    position: relative;
    min-width: 0;
    height: 1.1rem;
  }

  .atom-error {
    position: absolute;
    top: 0;
    left: 0;
    width: max-content;
    max-width: min(30rem, calc(100vw - 2rem));
    margin: 0;
    color: var(--shellback-color-danger, #8a251f);
    font:
      600 0.78rem/1.35 system-ui,
      sans-serif;
  }

  @media (forced-colors: active) {
    .atom-control,
    .atom-input {
      border: 1px solid ButtonText;
    }

    .atom-control:focus-visible,
    .atom-input:focus-visible {
      outline: 3px solid Highlight;
    }

    [aria-invalid='true'] {
      border: 2px dashed Mark;
    }
  }
`;

export class ShellbackAtom extends LitElement {
  static styles = atomStyles;

  @property({ type: String })
  value = '';

  @property({ type: String })
  kind: ShellbackAtomKind = 'text';

  @property({ type: String })
  label = 'Atom';

  @property({ type: Boolean, reflect: true })
  readonly = false;

  @property({ type: Boolean, reflect: true })
  invalid = false;

  @property({ type: String, attribute: 'invalid-message' })
  invalidMessage = '';

  @property({ type: Boolean, reflect: true })
  editing = false;

  @state()
  private draft = '';

  @state()
  private localInvalidMessage = '';

  private pointerDrag:
    | { pointerId: number; startX: number; startY: number; started: boolean }
    | undefined;

  protected createRenderRoot(): HTMLElement {
    return this;
  }

  disconnectedCallback(): void {
    this.removePointerListeners();
    super.disconnectedCallback();
  }

  private get visibleInvalid(): boolean {
    return this.invalid || this.localInvalidMessage.length > 0;
  }

  private get visibleInvalidMessage(): string {
    return this.localInvalidMessage || this.invalidMessage;
  }

  private get fieldWidthCh(): number {
    return Math.max(7, Math.min([...this.value].length + 4, 48));
  }

  private dispatchAtomEvent<T>(name: string, detail: T): CustomEvent<T> {
    const EventConstructor =
      this.ownerDocument.defaultView?.CustomEvent ?? CustomEvent;
    const event = new EventConstructor<T>(name, {
      bubbles: true,
      composed: true,
      detail,
    });
    this.dispatchEvent(event);
    return event;
  }

  private async startEditing(): Promise<void> {
    if (this.readonly || this.editing) return;

    this.draft = this.value;
    this.localInvalidMessage = '';
    this.editing = true;
    this.dispatchAtomEvent<ShellbackAtomEditDetail>(
      'shellback-atom-edit-start',
      {
        label: this.label,
        kind: this.kind,
        value: this.value,
      },
    );
    await this.updateComplete;
    const input = this.querySelector<HTMLInputElement>('.atom-input');
    input?.focus();
    input?.setSelectionRange(input.value.length, input.value.length);
  }

  private async finishEditing(restoreFocus: boolean): Promise<void> {
    this.editing = false;
    this.draft = '';
    this.localInvalidMessage = '';
    await this.updateComplete;
    if (restoreFocus)
      this.querySelector<HTMLButtonElement>('.atom-control')?.focus();
  }

  private validationMessage(value: string): string {
    if (this.kind === 'number') {
      return value.trim().length > 0 && Number.isFinite(Number(value))
        ? ''
        : 'Enter a finite number.';
    }
    if (this.kind === 'identifier') {
      return unicodeIdentifier.test(value)
        ? ''
        : 'Use letters, numbers, underscores, or hyphens.';
    }
    return value.length > 0 ? '' : 'Enter some text.';
  }

  private async commit(restoreFocus: boolean): Promise<void> {
    if (!this.editing) return;

    const value = this.draft;
    this.localInvalidMessage = this.validationMessage(value);
    if (this.localInvalidMessage) return;
    if (value === this.value) {
      await this.finishEditing(restoreFocus);
      return;
    }

    const previousValue = this.value;
    await this.finishEditing(restoreFocus);
    this.dispatchAtomEvent<ShellbackAtomCommitDetail>('shellback-atom-commit', {
      label: this.label,
      kind: this.kind,
      previousValue,
      value,
    });
  }

  private async cancel(): Promise<void> {
    const detail: ShellbackAtomEditDetail = {
      label: this.label,
      kind: this.kind,
      value: this.value,
    };
    await this.finishEditing(true);
    this.dispatchAtomEvent('shellback-atom-cancel', detail);
  }

  private async handleDisplayKeydown(event: KeyboardEvent): Promise<void> {
    if (event.key !== 'Enter' && event.key !== ' ') return;
    event.preventDefault();
    await this.startEditing();
  }

  private handlePointerDown(event: PointerEvent): void {
    if (this.readonly || this.editing || event.button !== 0) return;
    this.pointerDrag = {
      pointerId: event.pointerId,
      startX: event.clientX,
      startY: event.clientY,
      started: false,
    };
    const view = this.ownerDocument.defaultView;
    view?.addEventListener('pointermove', this.handlePointerMove);
    view?.addEventListener('pointerup', this.handlePointerUp);
    view?.addEventListener('pointercancel', this.handlePointerUp);
  }

  private handlePointerMove = (event: PointerEvent): void => {
    const drag = this.pointerDrag;
    if (!drag || drag.started || event.pointerId !== drag.pointerId) return;
    const distance = Math.hypot(
      event.clientX - drag.startX,
      event.clientY - drag.startY,
    );
    if (distance < 6) return;

    drag.started = true;
    this.dispatchAtomEvent<ShellbackAtomDragStartDetail>(
      'shellback-atom-drag-start',
      {
        label: this.label,
        kind: this.kind,
        value: this.value,
        clientX: event.clientX,
        clientY: event.clientY,
      },
    );
  };

  private handlePointerUp = (event: PointerEvent): void => {
    if (event.pointerId !== this.pointerDrag?.pointerId) return;
    this.removePointerListeners();
  };

  private removePointerListeners(): void {
    const view = this.ownerDocument.defaultView;
    view?.removeEventListener('pointermove', this.handlePointerMove);
    view?.removeEventListener('pointerup', this.handlePointerUp);
    view?.removeEventListener('pointercancel', this.handlePointerUp);
    this.pointerDrag = undefined;
  }

  private handleInput(event: Event): void {
    this.draft = (event.currentTarget as HTMLInputElement).value;
    if (this.localInvalidMessage) this.localInvalidMessage = '';
  }

  private async handleInputKeydown(event: KeyboardEvent): Promise<void> {
    if (event.key === 'Enter') {
      event.preventDefault();
      await this.commit(true);
    } else if (event.key === 'Escape') {
      event.preventDefault();
      event.stopPropagation();
      await this.cancel();
    }
  }

  private async handleBlur(): Promise<void> {
    await this.commit(false);
  }

  render() {
    const error = this.visibleInvalidMessage
      ? html`<p class="atom-error" role="alert">
          ${this.visibleInvalidMessage}
        </p>`
      : nothing;

    return html`
      <style>
        ${atomStyles.cssText}
      </style>
      <span
        class="atom-shell"
        style=${`--atom-field-width: ${this.fieldWidthCh}ch`}
      >
        ${
          this.editing
            ? html`
                <input
                  class="atom-input"
                  type="text"
                  .value=${this.draft}
                  aria-label=${this.label}
                  aria-invalid=${this.visibleInvalid ? 'true' : 'false'}
                  @input=${this.handleInput}
                  @keydown=${this.handleInputKeydown}
                  @blur=${this.handleBlur}
                />
              `
            : html`
                <button
                  class="atom-control"
                  type="button"
                  aria-label=${`${this.label}: ${this.value}`}
                  aria-invalid=${this.visibleInvalid ? 'true' : 'false'}
                  ?disabled=${this.readonly}
                  @pointerdown=${this.handlePointerDown}
                  @dblclick=${this.startEditing}
                  @keydown=${this.handleDisplayKeydown}
                >
                  ${this.value}
                </button>
              `
        }
        <span class="atom-error-slot">${error}</span>
      </span>
    `;
  }
}
