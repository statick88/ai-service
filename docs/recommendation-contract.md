# Supply recommendation contract

This contract defines validation boundaries only. It does not claim a trained model, approved metric, explanation quality, or production data source.

## Endpoint

`POST /recommendations`

## Request

```json
{
  "referenceDate": "2026-12-04",
  "items": [
    {
      "productId": "string",
      "locationId": "string",
      "currentStock": 0,
      "demandWindow": 0,
      "leadTimeDays": 0
    }
  ]
}
```

All numeric values must be non-negative. An empty `items` array is valid and produces no recommendations.

## Response

```json
{
  "recommendations": [
    {
      "productId": "string",
      "locationId": "string",
      "action": "REVIEW",
      "explanation": "string"
    }
  ]
}
```

`action` is an agreed action label, not a forecast or business metric. `explanation` must describe only the inputs and rules available to the implementation; it must not claim model confidence, inventory targets, demand forecasts, or unvalidated formulas.

## Validation

An invalid request returns HTTP 422 and must not reach inference. A response that does not match this schema must not be delivered as a valid recommendation to the backend.

## Follow-up

Before inference is implemented, the project must approve the data source, decision rules or model, evaluation baseline, and the meaning of every action label.
