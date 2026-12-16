# Testing and evaluation

## Automated test commands

Run the backend suite from the repository root:

```powershell
python -m unittest discover -s tests -p "test_*.py"
```

Run the browser/state suites:

```powershell
node tests/map-state.test.cjs
node tests/live-buses.test.cjs
node tests/journey-live.test.cjs
node tests/live-alternates.test.cjs
node tests/everyday-features.test.cjs
node tests/kannada-page.test.cjs
```

## Verified result on 16 December 2026

- Backend: 191 tests run, 185 passed, 6 skipped, 0 failures
- Frontend: all six listed suites passed
- Backend wall-clock duration: 17.394 seconds on the development machine

The JSON API adds `X-Response-Time-Ms` and `Server-Timing` headers to API responses. Use these headers when recording Azure response-time measurements so the presentation separates application time from browser/network time.

The skipped tests depend on network or external-feed conditions. A skipped test is not treated as a real-world accuracy result.

## Evaluation measures

The primary measures for this routing system are:

- route success rate
- average and P95 response time
- server-side planner processing time
- transfer count and walking distance
- live-feed freshness agreement
- field task success during a phone/commuter trial

Precision, recall, and F1 are appropriate only for a labelled stop/place-matching or relevance-classification dataset. ROC-AUC is not applicable to the current rule/routing design because it does not output binary-class probabilities. These metrics must not be reported without labelled observations.

## Field-trial requirement

Before the pre-final presentation, record three to five representative journeys on a phone. For each journey, record the origin, destination, route shown, response time, whether the route was usable, live-feed state, assistant response, and any correction made by the commuter. Keep screenshots and the trial sheet with the presentation evidence.
