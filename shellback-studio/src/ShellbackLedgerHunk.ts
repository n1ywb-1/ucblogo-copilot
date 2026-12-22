import { css, html, LitElement } from 'lit';
import { property } from 'lit/decorators.js';
import {
  ShellbackLedgerBarChunkDragDetail,
  ShellbackLedgerBarRail,
  ShellbackLedgerBarSnapState,
} from './ShellbackLedgerBar.js';
import './shellback-ledger-bar.js';

const hunkStyles = css`
  :host {
    display: grid;
    grid-template-columns: 2.75rem minmax(0, 1fr);
    min-width: 0;
  }

  .hunk-content {
    min-width: 0;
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

  @property({ type: Boolean, reflect: true })
  readonly = false;

  connectedCallback(): void {
    super.connectedCallback();
    this.addEventListener(
      'shellback-ledger-bar-chunk-drag-start',
      this.handleChunkDrag,
    );
  }

  disconnectedCallback(): void {
    this.removeEventListener(
      'shellback-ledger-bar-chunk-drag-start',
      this.handleChunkDrag,
    );
    super.disconnectedCallback();
  }

  protected updated(): void {
    this.setAttribute('role', 'group');
    this.setAttribute('aria-label', `Chunk ${this.label}`);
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
