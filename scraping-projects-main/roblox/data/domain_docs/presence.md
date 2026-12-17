---
name: "presence-api"
last_updated: 2026-12-04T01:47:53Z
type: legacy
versions: [v1]
endpoints: 1
auth: [cookie]
---

# presence-api

> **Warning:** Legacy APIs with cookie authentication can incorporate breaking changes without notice. We don't recommend them for production applications.

**Versions:** v1

## Endpoints

### POST /v1/presence/users

**Request Body:** `application/json` — Type: `UserPresenceRequest`

See [UserPresenceRequest](#userpresencerequest) in Models.

**Request example:**
```json
{
  "userIds": [
    0
  ]
}
```

**Responses:**

- `200`: Success → `UserPresencesResponse`
- `400`: Bad Request → `ErrorResponse`
- `403`: Forbidden → `ErrorResponse`
- `429`: Too Many Requests → `ErrorResponse`

**Response fields** (`UserPresencesResponse`)

See [UserPresencesResponse](#userpresencesresponse) in Models.

**Response example:**
```json
{
  "userPresences": [
    {
      "userPresenceType": "...",
      "lastLocation": "...",
      "placeId": "...",
      "rootPlaceId": "...",
      "gameId": "...",
      "universeId": "...",
      "userId": "..."
    }
  ]
}
```

**Error handling:** `400`: The request has an invalid argument. Check the field named in the error message against the parameter and request body tables above. `403`: Verify your API key has the required scopes listed above. `429`: Retry with exponential backoff (start at 1s). 

**Example:**
```bash
curl -X POST -H "Authorization: Bearer $ROBLOX_ACCESS_TOKEN" \
  "/v1/presence/users" \
  -H "Content-Type: application/json" \
  -d '{
  "userIds": [
    0
  ]
}'
```

## Models

### Error

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `code` | `integer` | No |  |
| `message` | `string` | No |  |

### ErrorResponse

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `errors` | `Error[]` | No |  |

### PresenceType

Values: `0`, `1`, `2`, `3`

### UserPresence

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `userPresenceType` | `PresenceType` | No |  |
| `lastLocation` | `string` | No |  |
| `placeId` | `integer` | No |  |
| `rootPlaceId` | `integer` | No |  |
| `gameId` | `string` | No |  |
| `universeId` | `integer` | No |  |
| `userId` | `integer` | No |  |

### UserPresenceRequest

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `userIds` | `integer[]` | No |  |

### UserPresencesResponse

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `userPresences` | `UserPresence[]` | No |  |