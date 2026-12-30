# Live test: a US number answers with the assistant

A one-time check on the live accounts, done by a person after the Twilio
variables are set (docs/LAUNCH.md 4.6, "Номер от платформы"). The tests
cannot do it: they never call Twilio or ElevenLabs. It costs one US local
number for a month (a dollar or two at Twilio, plus the minutes of the
test calls) and takes about 30 minutes. Write the result (date, number, what
passed) in docs/PLAN.md under 21.11.

## 0. Before you start

- [ ] Twilio Console: the account is upgraded (not a trial) and its balance
      is positive (Billing → at least 20 USD).
- [ ] Twilio Console → Phone Numbers → Manage → Active numbers: note what is
      there now, to compare at the end.
- [ ] ElevenLabs: the API key in `ELEVENLABS_API_KEY` can import phone
      numbers (Conversational AI → Phone Numbers).
- [ ] A mobile phone that can call a US number (any phone: international
      calling is fine) and a second phone, the "on-call mobile", for step 5.

## 1. Render variables

Render → `workshop-api` → Environment. The workers take these from it; do
not set them there.

| Variable | Value |
|---|---|
| `PHONE_NUMBER_PROVIDER` | `twilio` |
| `TWILIO_ACCOUNT_SID` | Twilio Console → Account Info → Account SID (`AC…`) |
| `TWILIO_AUTH_TOKEN` | Twilio Console → Account Info → Auth Token |
| `ELEVENLABS_API_KEY` | already set (the demo answers calls) |

Leave `TWILIO_FROM_NUMBER` and `TWILIO_MESSAGING_SERVICE_SID` empty: in the
US no SMS sender before an approved A2P 10DLC campaign.

- [ ] "Save, rebuild, and deploy". Wait until `workshop-api`,
      `workshop-worker` and `workshop-batch-worker` are Live.
- [ ] If the API does not start, its log names the missing variable
      (production refuses `twilio` without the SID, the token or
      `ELEVENLABS_API_KEY`): set it and deploy again.

## 2. A test business

Do not use Demo Barbershop: a test number is given back at the end.

- [ ] Sign in to the cabinet with a second e-mail of yours and create a
      business "Live number test", country United States, a plan with
      phone calls ("Voice + chat" or "Plus"; the trial is enough, renting
      during the trial is not billed).
- [ ] Add one service (e.g. "Haircut", 30 min, 25 USD) and opening hours
      for today.
- [ ] Profile → "Who should the assistant call when it needs a person?":
      the number of the on-call mobile (the second phone), in the +1… or
      +39… form.
- [ ] Assistant → "Apply changes" → check → "Publish" with phone calls on.
      If publishing fails with 400, open ElevenLabs → Request Log and send
      the detail.

## 3. Take a number

- [ ] Channels → Phone → "Get a number" → Country: United States
      ("Get it now"), Kind of number: Local, City: optional (e.g. Raleigh).
- [ ] "Find numbers": a list with a monthly price appears. If it says
      "number arranged by our team" instead, `PHONE_NUMBER_PROVIDER` is not
      set on the running API (step 1).
- [ ] "Take" a number → "Take the number". The card shows "{number} is
      yours", then "Connecting to your assistant…", then within about 5
      minutes "Answers with your assistant".
- [ ] Twilio Console → Active numbers: the number is there. ElevenLabs →
      Phone Numbers: the same number, assigned to the business's agent.

## 4. Call it

- [ ] From your own phone call the number. Expected: the assistant answers
      within about 2 rings, in English, with the business name.
- [ ] Ask "What services do you have?" and "Can I book a haircut today at
      <a free time>?". Expected: it names the service and books it; the
      booking appears in the cabinet's calendar.
- [ ] Hang up. Within a few minutes the call is in the cabinet (Inbox or
      Calls) with a summary.

## 5. The fallback to the on-call mobile

The assistant refuses calls while the business is paused, so the call
must go to the on-call mobile instead of silence.

- [ ] Cabinet → "Pause the assistant" (pause now).
- [ ] Call the number again from your own phone. Expected: you hear
      ringing, the on-call mobile rings within about 15-20 seconds and
      shows the rented number (not yours). Answer: you are connected.
- [ ] Call once more and do not answer on the on-call mobile. Expected:
      the call is recorded as missed, the staff get a "call back" note,
      the owner a note "the assistant could not take a call".
- [ ] Resume the assistant.

If the call stays silent or drops instead, note the time and the caller
number and look at Twilio Console → Monitor → Logs → Calls for that call
(its Request Inspector shows whether the fallback address answered).

## 6. Give the number back

- [ ] Channels → Phone → disconnect the channel (confirm the warning that
      the number goes back for good).
- [ ] Within about 5 minutes the number is gone from Twilio Console →
      Active numbers and from ElevenLabs → Phone Numbers.

## 7. Report

Send: the number used, which steps passed, and for anything that failed
the time, the step and what you saw (a screenshot of the cabinet or the
Twilio call log). Do not send keys or tokens.
