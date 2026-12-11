# Kommt Kevin Online?

Custom Home Assistant integration that exposes live-stream predictions for the
Twitch streamer **Papaplatte**, fetched from the public API at
`https://kommtkevinonline.de/api/predictions/today`.

## Features

Entities (grouped under one device):

- `binary_sensor` **Currently live** - whether the stream is live right now
- `binary_sensor` **Will be live today** - whether a stream is predicted for today
- `binary_sensor` **Was live today** - whether a stream already happened today
- `sensor` **Next live date** - timestamp of the next predicted live stream

Automation support:

- Trigger `ha_papaplatte_prediction.live_started` - fires when Papaplatte comes online
- Conditions `ha_papaplatte_prediction.live_now_on` / `live_now_off`,
  `live_today_on` / `live_today_off`, `was_live_today_on` / `was_live_today_off`

## Installation via HACS

1. Add this repository in HACS: **HACS → ⋮ → Custom repositories**,
   enter `https://github.com/FabianKer/ha_papaplatte_prediction`, category **Integration**.
2. Click **Download** on "Kommt Kevin Online?".
3. Restart Home Assistant.
4. Go to **Settings → Devices & Services → Add Integration** and search for
   "Kommt Kevin Online?".

## Configuration

No configuration needed — the integration uses the public API endpoint
`https://kommtkevinonline.de/api/predictions/today` directly.

## Disclaimer

I am not associated with KommtKevinOnline.de or Niklas Lausch, this integration is just accessing their awesome public api service.

