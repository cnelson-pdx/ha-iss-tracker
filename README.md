# ISS Tracker - Home Assistant Custom Integration

Track the International Space Station in real-time from your Home Assistant dashboard.

## Sensors

| Sensor | State | Attributes |
|--------|-------|------------|
| **People in Space** | Count (e.g. `12`) | Crew names, craft assignments, per-craft breakdowns |
| **ISS Position** | `lat, lon` | Latitude, longitude |
| **ISS Altitude** | km | Also in miles |
| **ISS Velocity** | km/h | Also in mph |
| **ISS Visibility** | `daylight` / `eclipsed` | Footprint diameter |

## Data Sources

- [Open Notify](http://api.open-notify.org/) — people in space
- [Where The ISS At](https://wheretheiss.at/) — position, altitude, velocity, visibility

## Installation

### HACS (Custom Repository)
1. Open HACS → Integrations → ⋮ → Custom repositories
2. Add `https://github.com/cnelson-pdx/ha-iss-tracker` as an Integration
3. Install "ISS Tracker"
4. Restart Home Assistant
5. Go to Settings → Integrations → Add Integration → "ISS Tracker"

### Manual
1. Copy `custom_components/iss_tracker/` to your HA `config/custom_components/` directory
2. Restart Home Assistant
3. Go to Settings → Integrations → Add Integration → "ISS Tracker"

## Configuration

No configuration needed — just add the integration and it starts polling every 30 seconds.

## Example Dashboard Card

```yaml
type: entities
title: "🛰️ ISS Tracker"
entities:
  - entity: sensor.iss_tracker_people_in_space
  - entity: sensor.iss_tracker_iss_position
  - entity: sensor.iss_tracker_iss_altitude
  - entity: sensor.iss_tracker_iss_velocity
  - entity: sensor.iss_tracker_iss_visibility
```

## License

MIT
