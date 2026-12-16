# System overview

## Purpose

Bengaluru Transit AI helps a passenger plan a BMTC journey using scheduled routes, walking links, transfers, route-relevant live buses, step guidance, and natural-language requests.

## Architecture

```text
Browser / mobile UI (MapLibre)
        |
        v
Nginx HTTPS gateway
        |
        v
Python application :8765
   |          |             |
   |          |             +-- Gemini API (optional intent understanding)
   |          +---------------- BMTC live vehicle service (optional)
   +--------------------------- SQLite stop/schedule database
        |
        +---------------------- OpenTripPlanner :8766
                                   |
                                   +-- BMTC GTFS + Bengaluru OSM graph
```

## Source-of-truth rule

OpenTripPlanner and the imported GTFS data provide scheduled journeys, route geometry, stops, and times. Gemini interprets the passenger's request and explains a result. Gemini does not invent route numbers, journey geometry, timetable values, or live positions.

## Main capabilities

- Point-to-point BMTC journey planning with walking and transfers
- Ranking for fastest, fewer transfers, and less walking
- Route geometry and ordered journey steps
- BMTC live-vehicle filtering by route, direction, stop, and freshness
- Fresh, stale, and unavailable states instead of guessed arrivals
- Manual step guidance with optional browser location hints
- Gemini intent understanding with a deterministic fallback assistant
- Saved places, nearby stops, weather, accessibility cues, and Kannada labels

## Known boundaries

The live feed is an external, unofficial dependency and can be unavailable or stale. Scheduled planning remains available when the feed fails. GPS hints do not prove boarding, transfer, or arrival. The project is an educational prototype and is not an official BMTC service.
