# Prompt for Your Software Agent: texting me for Your Content System

Your Content System (YCS) is connected to you (connection id c68484d7, YSA connection b259ccf3) and sends you signed events so you can text me. Right now I'm not getting those texts. Please fix that, then support the new review loop below.

## 1. Find out why I'm not getting texts (do this first)
- YCS sent you a `text.check_in` event on Dec 8 at 8:00 am Central (14:00 UTC). You answered 2xx, but no text reached my phone.
- Look at your logs for every event from source `your-content-system` in the last 7 days: did it arrive, did the signature check pass, did you try to send an SMS, to which number, and what did the SMS provider say?
- Tell me in one short message what broke and what you fixed.

## 2. What to do with every YCS event
- Events arrive as a POST with JSON and a signature (same secret as our connection). Fields that matter: `event`, `send_text` (true = text the account owner), `message` (send it word for word), `link`, `media` (pictures to attach when present, as MMS), `reply.url` + `reply.body`, `rules`, `priority`.
- Text the account owner's mobile number on file in YSA. If there is no number, answer 409 with `{"error":"no phone"}` so YCS can show it. Never answer 2xx unless the text was handed to the SMS provider.
- Answer within 10 seconds with `{"ok":true,"messageId":"<provider id>"}`. If sending fails, answer 5xx with the provider's error so YCS can log it and retry.
- Follow `rules` (for example "never more than one an hour"; `priority: "now"` is never skipped or merged). Don't text between 9 pm and 8 am Central unless `priority` is "now".

## 3. Replies
- When I reply to one of these texts, POST my reply word for word to `reply.url` with `reply.body`, replacing `<their reply, word for word>` with my text. Include any picture I send as a URL in `media`.
- Keep the most recent YCS conversation as "open" for 72 hours, so a reply goes to the last YCS text I got. If I'm replying to something older, use the reply link from that text.
- Pass STOP, SLOW and START through as they are. YCS handles them.
- YCS answers your reply POST with `result.say` when it has something to tell me ("Got it, making 3 new thumbnails"). Text that back to me right away.

## 4. New: review before posting (`review.request`)
YCS will start texting me about 24 hours before anything goes live: YouTube videos, reels, carousels, LinkedIn, podcasts. It sends numbered thumbnail options as a picture and a link to a review page.
- Event `review.request`: text `message`, attach every `media` item as MMS (thumbnail options with numbers 1–N), and include `link`.
- My replies ("yes", "thumb 3", "redo the intro, less music") go to `reply.url` like any reply. YCS works out what I meant and sends back only the part I asked to change.
- Event `text.send`: a plain follow-up. Text `message`, with `media` if present.
- Every event is signed the same way as `text.check_in`: header `X-YSA-Signature` = HMAC-SHA256 of the raw body with our connection secret.
- `review.request` kinds: review, batch (several posts the same day, numbered), revised (only the part I asked to change), auto (it's going live on a winning streak; I can reply HOLD). `text.send` kinds: hold, live, welcome, notlive, test.
- Return 2xx only once the text is queued with the SMS provider, with `message_id` when you have one. YCS handles quiet hours and limits for these, so send them right away (`priority: "now"`).
- The full format with JSON examples is in andrewpreneur/content-hq at `docs/sms-review-loop.md`. Read it and tell me if anything in it can't work on your side.

## 5. Test
When you're done, send me one test text that says "YSA texting works", and confirm the next `text.check_in` from YCS reaches my phone.
