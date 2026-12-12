# AGENTS.md — ha_papaplatte_prediction ("Kommt Kevin Online?")

Custom integration that polls `https://kommtkevinonline.de` and exposes Papaplatte
live-stream predictions as Home Assistant entities, triggers, and conditions.

## Architecture

- `api.py` — `PapaplatteApi` (aiohttp) + `Predictions`/`Prediction` dataclasses.
  Endpoints: `/api/predictions/today` (prediction, nextLivePrediction,
  hasStreamedToday) and `/api/twitch/stream/50985620` (`{"type": "live"|"offline"}`).
  Dates parse with `datetime.fromisoformat` (handles `+00` offsets).
- `coordinator.py` — two coordinators held in `PapaplatteRuntimeData` (stored as
  `entry.runtime_data`): `PapaplattePredictionsCoordinator` (5 min) and
  `PapaplatteLiveStatusCoordinator` (30 s, bool).
- `binary_sensor.py` — `live_today`, `was_live_today` (from predictions coordinator,
  expose `event_type` attribute) and `live_now` (from live status coordinator).
- `sensor.py` — `next_live` timestamp sensor.
- `trigger.py` — `live_started` trigger (fires on transition to on, incl. None→on).
- `condition.py` — six conditions (`live_now_on/off`, `live_today_on/off`,
  `was_live_today_on/off`) built by `_make_binary_sensor_condition`, resolved via the
  entity registry by unique_id `{entry_id}_{sensor_key}`.
- `triggers.yaml` / `conditions.yaml` — required by hassfest when trigger.py /
  condition.py exist; both use a target entity filter on this domain.
- Triggers/conditions only register while a config entry is loaded.

## Gotchyas

- The repo name is "FabianKer/ha-papaplatte-prediction", delimited with dashes ("-") NOT underscores ("_")
