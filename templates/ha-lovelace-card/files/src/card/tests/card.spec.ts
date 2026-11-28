import { beforeAll, describe, expect, it } from "vitest";
import type { HomeAssistant } from "../types";

let Card: typeof import("../card").Card;
beforeAll(async () => { ({Card} = await import("../card")); });

const hass: HomeAssistant = {states: {
  "sensor.outside": {entity_id: "sensor.outside", state: "21.5", attributes: {friendly_name: "Outside", unit_of_measurement: "°C"}},
}};

async function shown(config: {entity: string; name?: string}) {
  const card = document.createElement("{{element}}") as InstanceType<typeof Card>;
  card.setConfig({type: "custom:{{element}}", ...config});
  card.hass = hass;
  document.body.append(card);
  await card.updateComplete;
  return card.shadowRoot!.querySelector(".card")!.textContent!.replace(/\s+/g, " ").trim();
}

describe("the card", () => {
  it("is registered under its element name and in the card picker", () => {
    expect(customElements.get("{{element}}")).toBe(Card);
    expect(window.customCards).toEqual([{type: "{{element}}", name: {{title|json}}, description: "Shows one entity's state.", preview: true}]);
  });

  it("refuses a configuration without an entity id", () => {
    const card = new Card();
    expect(() => card.setConfig({type: "custom:{{element}}", entity: ""})).toThrow("Set entity to an entity id");
    expect(() => card.setConfig({type: "custom:{{element}}", entity: "outside"})).toThrow("Set entity to an entity id");
  });

  it("shows the entity's name, state and unit", async () => {
    expect(await shown({entity: "sensor.outside"})).toBe("Outside 21.5 °C");
    expect(await shown({entity: "sensor.outside", name: "Garden"})).toBe("Garden 21.5 °C");
  });

  it("says when the entity is not there", async () => {
    expect(await shown({entity: "sensor.gone"})).toBe("Entity not found: sensor.gone");
  });

  it("starts the card picker with the first entity and takes one row", () => {
    expect(Card.getStubConfig(hass)).toEqual({entity: "sensor.outside"});
    expect(Card.getStubConfig({states: {}})).toEqual({entity: "sun.sun"});
    expect(new Card().getCardSize()).toBe(1);
    expect(new Card().getGridOptions()).toEqual({columns: 6, rows: 1, min_columns: 3, min_rows: 1});
  });
});
