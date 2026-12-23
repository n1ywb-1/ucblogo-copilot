import { css, html, LitElement } from 'lit';
import { property } from 'lit/decorators.js';

export type ShellbackLedgerBarRail = 'procedure' | 'control';
export type ShellbackLedgerBarSnapState = 'none' | 'valid' | 'invalid';

export interface ShellbackLedgerBarChunkDragDetail {
  nodeId: string;
  label: string;
  scope: 'connected-bar';
  clientX: number;
  clientY: number;
}

export interface ShellbackLedgerBarSelectDetail {
  nodeId: string;
  label: string;
}

const barStyles = css`
  shellback-ledger-bar {
    position: relative;
    z-index: 1;
    display: block;
    width: 2.75rem;
    height: 100%;
    min-width: 2.75rem;
    min-height: 2.75rem;
  }

  .bar-hit-target {
    position: relative;
    display: block;
    width: 2.75rem;
    height: 100%;
    min-height: 2.75rem;
    border: 0;
    padding: 0;
    color: var(--bar-color, var(--shellback-color-command, #1f5c52));
    background: transparent;
    cursor: grab;
    touch-action: none;
  }

  .bar-stroke {
    position: absolute;
    top: 0.6rem;
    bottom: 0.6rem;
    left: 0.7rem;
    width: 0.3rem;
    min-width: 0.3rem;
    border-radius: 999px;
    background: currentColor;
  }

  .bar-stroke::before,
  .bar-stroke::after {
    position: absolute;
    left: 0;
    width: 1rem;
    height: 0.24rem;
    border-radius: 999px;
    background: currentColor;
    content: '';
  }

  .bar-stroke::before {
    top: 0;
  }

  .bar-stroke::after {
    bottom: 0;
  }

  .bar-snap-label {
    position: absolute;
    z-index: 3;
    top: 0.2rem;
    left: 2.2rem;
    color: var(--shellback-color-ink, #231f1b);
    background: var(--shellback-color-canvas, #fbf8f1);
    font:
      700 0.65rem/1.2 ui-monospace,
      SFMono-Regular,
      Consolas,
      monospace;
    pointer-events: none;
    white-space: nowrap;
  }

  shellback-ledger-bar[rail='procedure'] {
    --bar-color: var(--shellback-color-procedure, #6e3b52);
  }

  shellback-ledger-bar[rail='control'] {
    --bar-color: var(--shellback-color-control, #b4652a);
  }

  .bar-hit-target:focus-visible {
    outline: 2px dashed var(--shellback-color-focus, #231f1b);
    outline-offset: -2px;
  }

  shellback-ledger-bar[snap-state='valid'] .bar-hit-target {
    outline: 2px dashed var(--shellback-color-drop-valid, #1f5c52);
    outline-offset: -2px;
  }

  shellback-ledger-bar[snap-state='invalid'] .bar-hit-target {
    outline: 3px double var(--shellback-color-drop-invalid, #9e352e);
    outline-offset: -3px;
  }

  .bar-hit-target:disabled {
    cursor: default;
    opacity: 0.45;
  }

  @media (forced-colors: active) {
    .bar-stroke,
    .bar-stroke::before,
    .bar-stroke::after {
      background: CanvasText;
    }

    shellback-ledger-bar[snap-state='valid'] .bar-hit-target {
      outline: 2px dashed Highlight;
    }

    shellback-ledger-bar[snap-state='invalid'] .bar-hit-target {
      outline: 3px double Mark;
    }
  }
`;

export class ShellbackLedgerBar extends LitElement {
  static styles = barStyles;

  @property({ type: String, attribute: 'node-id' })
  nodeId = '';

  @property({ type: String })
  label = '';

  @property({ type: String, reflect: true })
  rail: ShellbackLedgerBarRail = 'procedure';

  @property({ type: String, attribute: 'snap-state', reflect: true })
  snapState: ShellbackLedgerBarSnapState = 'none';

  @property({ type: Boolean, reflect: true })
  selected = false;

  @property({ type: Boolean, reflect: true })
  readonly = false;

  private pointerDrag:
    | {
        pointerId: number;
        startX: number;
        startY: number;
        started: boolean;
      }
    | undefined;

  private suppressNextClick = false;

  protected createRenderRoot(): HTMLElement {
    return this;
  }

  disconnectedCallback(): void {
    this.removePointerListeners();
    super.disconnectedCallback();
  }

  private dispatchChunkDrag(clientX: number, clientY: number): void {
    const EventConstructor =
      this.ownerDocument.defaultView?.CustomEvent ?? CustomEvent;
    this.dispatchEvent(
      new EventConstructor<ShellbackLedgerBarChunkDragDetail>(
        'shellback-ledger-bar-chunk-drag-start',
        {
          bubbles: true,
          composed: true,
          detail: {
            nodeId: this.nodeId,
            label: this.label,
            scope: 'connected-bar',
            clientX,
            clientY,
          },
        },
      ),
    );
  }

  private handlePointerDown = (event: PointerEvent): void => {
    if (this.readonly || event.button !== 0) return;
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
  };

  private handlePointerMove = (event: PointerEvent): void => {
    const drag = this.pointerDrag;
    if (!drag || drag.started || event.pointerId !== drag.pointerId) return;
    if (
      Math.hypot(event.clientX - drag.startX, event.clientY - drag.startY) < 6
    ) {
      return;
    }
    drag.started = true;
    this.suppressNextClick = true;
    this.dispatchChunkDrag(event.clientX, event.clientY);
  };

  private handlePointerUp = (event: PointerEvent): void => {
    if (event.pointerId !== this.pointerDrag?.pointerId) return;
    if (event.type === 'pointercancel') this.suppressNextClick = false;
    this.removePointerListeners();
  };

  private removePointerListeners(): void {
    const view = this.ownerDocument.defaultView;
    view?.removeEventListener('pointermove', this.handlePointerMove);
    view?.removeEventListener('pointerup', this.handlePointerUp);
    view?.removeEventListener('pointercancel', this.handlePointerUp);
    this.pointerDrag = undefined;
  }

  private handleKeydown = (event: KeyboardEvent): void => {
    if (!['Enter', ' '].includes(event.key) || this.readonly) return;
    event.preventDefault();
    this.dispatchChunkDrag(0, 0);
  };

  private handleClick = (): void => {
    if (this.suppressNextClick || this.readonly) {
      this.suppressNextClick = false;
      return;
    }
    const EventConstructor =
      this.ownerDocument.defaultView?.CustomEvent ?? CustomEvent;
    this.dispatchEvent(
      new EventConstructor<ShellbackLedgerBarSelectDetail>(
        'shellback-ledger-bar-select',
        {
          bubbles: true,
          composed: true,
          detail: { nodeId: this.nodeId, label: this.label },
        },
      ),
    );
  };

  render() {
    let snapLabel = '';
    if (this.snapState === 'valid') snapLabel = 'snap here';
    if (this.snapState === 'invalid') snapLabel = 'blocked';

    return html`
      <style>
        ${barStyles.cssText}
      </style>
      <button
        class="bar-hit-target"
        type="button"
        aria-label=${`Select or drag chunk ${this.label}`}
        aria-pressed=${this.selected ? 'true' : 'false'}
        ?disabled=${this.readonly}
        @pointerdown=${this.handlePointerDown}
        @click=${this.handleClick}
        @keydown=${this.handleKeydown}
      >
        <span class="bar-stroke" aria-hidden="true"></span>
        ${
          snapLabel
            ? html`<span class="bar-snap-label">${snapLabel}</span>`
            : ''
        }
      </button>
    `;
  }
}
