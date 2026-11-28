/** The part of Home Assistant's frontend objects the card reads; the full types live in Home Assistant's frontend. */
export type EntityState = {
  entity_id: string;
  state: string;
  attributes: {friendly_name?: string; unit_of_measurement?: string; [key: string]: unknown};
};

export type HomeAssistant = {states: Record<string, EntityState | undefined>};

/** What a dashboard's YAML gives the card. */
export type CardConfig = {type: string; entity: string; name?: string};
