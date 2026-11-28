import { css, html, LitElement, nothing } from "lit";
import type { CardConfig, HomeAssistant } from "./types";

export const ELEMENT = "{{element}}";

/** Shows one entity's state; `entity` is required, `name` replaces its friendly name. */
export class Card extends LitElement {
  static override properties = {hass: {attribute: false}, config: {state: true}};
  declare hass?: HomeAssistant;
  declare config?: CardConfig;

  /** Home Assistant calls it with the card's YAML and shows the error in place of the card. */
  setConfig(config: CardConfig) {
    if (!config || typeof config.entity !== "string" || !config.entity.includes(".")) {
      throw new Error("Set entity to an entity id, such as sensor.outside_temperature");
    }
    this.config = config;
  }

  /** The masonry view's height in units of 50 px. */
  getCardSize() {
    return 1;
  }

  /** The sections view's grid: half a section's width, one row. */
  getGridOptions() {
    return {columns: 6, rows: 1, min_columns: 3, min_rows: 1};
  }

  /** The configuration the card picker starts with: the first entity there is. */
  static getStubConfig(hass: HomeAssistant): Omit<CardConfig, "type"> {
    return {entity: Object.keys(hass.states)[0] ?? "sun.sun"};
  }

  static override styles = css`
    .card { padding: 16px; display: flex; justify-content: space-between; gap: 12px; }
    .state { font-weight: 500; }
    .missing { color: var(--error-color, #db4437); }
  `;

  override render() {
    if (!this.config || !this.hass) return nothing;
    const entity = this.hass.states[this.config.entity];
    if (!entity) return html`<ha-card><div class="card missing">Entity not found: ${this.config.entity}</div></ha-card>`;
    const unit = entity.attributes.unit_of_measurement;
    return html`<ha-card>
      <div class="card">
        <span class="name">${this.config.name ?? entity.attributes.friendly_name ?? entity.entity_id}</span>
        <span class="state">${entity.state}${unit ? " " + unit : ""}</span>
      </div>
    </ha-card>`;
  }
}

declare global {
  interface Window {
    customCards?: {type: string; name: string; description: string; preview?: boolean}[];
  }
}

if (!customElements.get(ELEMENT)) customElements.define(ELEMENT, Card);
// The card picker lists the cards in window.customCards.
window.customCards ??= [];
if (!window.customCards.some(card => card.type === ELEMENT)) {
  window.customCards.push({type: ELEMENT, name: {{title|json}}, description: "Shows one entity's state.", preview: true});
}
