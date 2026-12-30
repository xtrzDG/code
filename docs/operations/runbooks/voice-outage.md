# Voice outage: ElevenLabs or Zadarma

**Alert:** `voice_health` (SEV2): more than 2 ElevenLabs API calls failed
in the last 15-30 minutes, or no finished-call report arrived in the last
3 hours while each of the 7 days before had at least 3 in the same hours.

**Other signals:** owners report unanswered calls; Sentry errors from the
ElevenLabs client or the voice webhooks; no `process_post_call` jobs;
missed-call text-backs (`send_text_back`) suddenly frequent.

**Target:** callers reach a person within **15 minutes** of detection:
the fallback to the businesses' forwarding phones is on and the status
page says so (the SLA draft, `docs/legal/drafts/sla.md`, section 3). Do
that before looking for the cause.

## Which half fired

The alert's detail line names both figures:

- **API calls fail** (`N of M voice platform API calls failed`): agent
  setup on publish and the hourly `resync_voice_agents`, recording
  playback, `archive_call_recording`, `discard_call_recording` (a caller
  who declined the recording) and processor erasures call ElevenLabs. A
  401 is a revoked `ELEVENLABS_API_KEY`; 5xx and timeouts are theirs.
  Those jobs retry with backoff: check the dead letters, and the
  `discard_call_recording` ones first (a declined recording must go).
- **Reports stopped** (`0 finished-call reports arrived in the last 3
  hours`): calls happen but their reports do not reach us (the post-call
  webhook's URL or `ELEVENLABS_WEBHOOK_SECRET` changed: 401s in the API
  logs on `/v1/voice/webhooks/post-call`), or calls no longer reach the
  agents (Zadarma forwarding, a disabled agent).

## How it shows

- **ElevenLabs** (the voice agent): calls connect and drop, or the agent
  is silent; its webhooks (`/v1/voice/...`) fail or stop.
- **Zadarma** (the numbers): calls never reach the agent; the PBX webhook
  stops; numbers ring out.

## Check

One explicit ElevenLabs account or credit refusal triggers the next check even at low volume. Check the ElevenLabs API key and available credits. Transient throttles retain the existing threshold.

1. status.elevenlabs.io and Zadarma's notices (my.zadarma.com, support).
2. Sentry: 401 from ElevenLabs means `ELEVENLABS_API_KEY` was revoked;
   region errors mean `ELEVENLABS_API_BASE_URL` points outside the EU
   while `ELEVENLABS_ALLOW_NON_EU_REGION` is false.
3. One business or all: one business's agent disabled or its number's
   forwarding changed by the owner.

## Mitigate

- Numbers rented through the platform (Twilio, `PHONE_NUMBER_PROVIDER`)
  fall back by themselves when the voice platform does not take a call:
  Twilio's voice fallback puts the caller through to the staff mobile on
  duty (`app/gateways/http/twilio_voice_routes.py`), and an unanswered one
  becomes a missed call with its text-back. Check the fallback dials show
  in the missed calls; when the agent answers but fails inside calls, the
  fallback does not fire, so treat those numbers like the next bullet.
- Tell affected owners (template in `../incident.md`) to forward their
  number to a person for the duration: in Zadarma's cabinet (call
  forwarding) or their phone's own forwarding.
- Missed calls are texted back by WhatsApp or SMS when the business has it
  enabled (Settings → Calls): check those jobs run and are not dead.
- **Key revoked:** new key in ElevenLabs (EU residency workspace), set
  `ELEVENLABS_API_KEY` on `workshop-api`. In the Blueprint the workers
  copy it; workers created through Render's API hold their own copy
  (`../go-live.md`, step 4, item 5), so set it on both of them as well.
  Redeploy.

## Fix and recover

- Post-call jobs (summaries, recordings) that died: retry them from the
  dead letters once the provider answers; recordings are archived from the
  provider while it keeps them.

### Interrupted number purchase

The API commits a receipt in `phone_number_purchase_intents` before it
asks Twilio to buy a number. Its ID becomes the number's Twilio
`FriendlyName`. Every five minutes `maintain_phone_numbers` checks
outstanding receipts against the account's inventory. It closes a receipt
for an existing rental and returns a verified orphan by its immutable
Twilio SID. A phone number claimed by a rental or channel is left alone.

An unanswered purchase can appear in inventory later. Its receipt stays
open across worker restarts and tenant deletion. When investigating an
old receipt, check its non-secret account SID, ID and full E.164 number
against that account's inventory and check current channel ownership. A worker
configured for a different account leaves the receipt pending. Restore carrier access
or resolve an ownership conflict before the next maintenance tick.

## Afterwards

- Postmortem for SEV2: how many calls were missed (Zadarma call log), and
  whether text-back covered them.

## Private onboarding test calls

A new owner may request one interactive test call per rolling 24 hours. The
whole platform admits at most 100 of these requests in the same window.
Delivery uses a dedicated ElevenLabs agent and its Twilio-backed line. Set
`ELEVENLABS_PREVIEW_AGENT_ID` and `ELEVENLABS_PREVIEW_PHONE_NUMBER_ID`
only after configuring both. Clearing either setting disables the feature.

Configure the agent to identify the call as an assistant test and describe
only the saved service `{{service}}` at `{{price}}` in `{{language}}`.
Set its maximum call duration to two minutes. Disable tools, transfers,
recordings, callbacks and data retention for this agent. The test line
must be separate from the live customer and staff lines.

The server takes the destination from the signed-in owner's verified phone
login, checks the normal outbound destination rules and checks the business
and platform spend stops before placing the call. An ambiguous provider
failure still consumes the daily allowance. The cabinet confirms a request
only when the provider accepts it.
