import { css, html, LitElement } from 'lit';
import { property } from 'lit/decorators.js';
import {
  ShellbackLedgerBarChunkDragDetail,
  ShellbackLedgerBarSelectDetail,
  ShellbackLedgerBarRail,
  ShellbackLedgerBarSnapState,
} from './ShellbackLedgerBar.js';
import './shellback-ledger-bar.js';

const hunkStyles = css`
  :host {
    position: relative;
    display: block;
    min-width: 0;
  }

  :host([hierarchy-selection][selection-level='1']) {
    --hunk-selection-surface: var(--shellback-color-selection-hunk-1, #679bc6);
  }

  :host([hierarchy-selection][selection-level='2']) {
    --hunk-selection-surface: var(--shellback-color-selection-hunk-2, #98bfdc);
  }

  :host([hierarchy-selection][selection-level='3']) {
    --hunk-selection-surface: var(--shellback-color-selection-hunk-3, #c7ddef);
  }

  :host([hierarchy-selection][selection-level='4']),
  :host([hierarchy-selection][selection-level='5']) {
    --hunk-selection-surface: var(--shellback-color-selection-hunk-4, #e1edf8);
  }

  shellback-ledger-bar {
    position: absolute;
    inset-block: 0;
    inset-inline-start: 2.25rem;
  }

  .hunk-content {
    margin-inline-start: 2.75rem;
    min-width: 0;
    background: var(--hunk-selection-surface, transparent);
  }

  :host([selected]) .hunk-content {
    background: var(--shellback-color-selection, #e1edf8);
    outline: 2px solid var(--shellback-color-selection-border, #004488);
    outline-offset: -2px;
  }
`;

export class ShellbackLedgerHunk extends LitElement {
  static styles = hunkStyles;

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

  @property({ type: Boolean, attribute: 'hierarchy-selection', reflect: true })
  hierarchySelection = false;

  @property({ attribute: false })
  selectedLevel = 0;

  @property({ type: Boolean, reflect: true })
  readonly = false;

  connectedCallback(): void {
    super.connectedCallback();
    this.addEventListener(
      'shellback-ledger-bar-chunk-drag-start',
      this.handleChunkDrag,
    );
    this.addEventListener('shellback-ledger-bar-select', this.handleSelect);
  }

  disconnectedCallback(): void {
    this.removeEventListener(
      'shellback-ledger-bar-chunk-drag-start',
      this.handleChunkDrag,
    );
    this.removeEventListener('shellback-ledger-bar-select', this.handleSelect);
    super.disconnectedCallback();
  }

  protected updated(): void {
    this.setAttribute('role', 'group');
    this.setAttribute('aria-label', `Chunk ${this.label}`);
    if (this.selectedLevel === 0) {
      this.removeAttribute('selection-level');
    } else {
      this.setAttribute('selection-level', String(this.selectedLevel));
    }
  }

  private handleChunkDrag = (event: Event): void => {
    event.stopPropagation();
    const EventConstructor =
      this.ownerDocument.defaultView?.CustomEvent ?? CustomEvent;
    this.dispatchEvent(
      new EventConstructor<ShellbackLedgerBarChunkDragDetail>(
        'shellback-ledger-hunk-chunk-drag-start',
        {
          bubbles: true,
          composed: true,
          detail: (event as CustomEvent<ShellbackLedgerBarChunkDragDetail>)
            .detail,
        },
      ),
    );
  };

  private handleSelect = (event: Event): void => {
    event.stopPropagation();
    const EventConstructor =
      this.ownerDocument.defaultView?.CustomEvent ?? CustomEvent;
    this.dispatchEvent(
      new EventConstructor<ShellbackLedgerBarSelectDetail>(
        'shellback-ledger-hunk-select',
        {
          bubbles: true,
          composed: true,
          detail: (event as CustomEvent<ShellbackLedgerBarSelectDetail>).detail,
        },
      ),
    );
  };

  render() {
    return html`
      <shellback-ledger-bar
        .nodeId=${this.nodeId}
        .label=${this.label}
        .rail=${this.rail}
        .snapState=${this.snapState}
        .selected=${this.selected}
        ?readonly=${this.readonly}
      ></shellback-ledger-bar>
      <div class="hunk-content">
        <slot></slot>
      </div>
    `;
  }
}
