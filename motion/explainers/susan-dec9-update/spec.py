"""Susan Gladstein: December 9 update video (Dec 9, 2026). From the Dec 9 back-end build report kit (README.md = the report as
slides, EMAIL-REBRAND.md, shot-list.csv, report-data.json, 16 proof screenshots). Same look and engine as susan-whats-done (Dec 3):
plum/cream/gold, Playfair + Inter, Claire narrator (never a clone of Susan; she is named in the third person), rings on the exact
thing, captions from the voice's word stamps, slice render, measured-gain mix.
Rules: only the report's facts and numbers; drafts stay drafts (nothing published, sent or touched in contacts).
Facts the report contradicts itself on are left out (the $490 yearly option on the Community link: slide 13 says not yet, slide 30
says added; the Arizona failed-payment alert "on" vs "draft": we say draft, ready once Susan says yes, as the Next steps slide does).

The capturing browser left a red crosshair cursor in 12 screenshots: 'cursor' = its centre in original pixels (prep finds the red dot near it and paints the dot and the 1-px lines over from their neighbours).
Coordinates: written in ORIGINAL screenshot pixels and converted here to kit pixels:
  O() = 1024x768 browser capture (top 88 px of chrome cropped, scaled x1.40625 to 1440 wide), P() = 1280-wide page preview (x1.125),
  A() = the 1024x681 editor capture without chrome (x1.40625). Cues: seconds from the scene's voice start, 'w:word' (first word
starting with it), 'w:word#2', '+0.3' / '-0.3', 'end-1.2'.
"""

TITLE = "Susan Gladstein: December 9 update"

K = 1440 / 1024
def O(x, y, w, h): return [round(x * K), round((y - 88) * K), round(w * K), round(h * K)]
def P(x, y, w, h): return [round(v * 1.125) for v in (x, y, w, h)]
def A(x, y, w, h): return [round(v * K) for v in (x, y, w, h)]
def OC(x, y): return round(x * K), round((y - 88) * K)          # a camera centre on a browser capture
def PC(x, y): return round(x * 1.125), round(y * 1.125)
def AC(x, y): return round(x * K), round(y * K)

VOICE_TEXT = {}

SHOTS = {
    'quiz': {'src': '01-slide12-quiz-nurture-workflow.jpg', 'cursor': (800, 387)},
    'paylinks': {'src': '02-slide13-payment-links.jpg', 'cursor': (478, 118)},
    'azalert': {'src': '03-slide14-arizona-failed-payment-alert.jpg', 'cursor': (617, 457)},
    'crprod': {'src': '04-slide15-costa-rica-products.jpg', 'cursor': (770, 214)},
    'okinawa': {'src': '05-slide16-okinawa-sequence.jpg', 'cursor': (885, 212)},
    'fert': {'src': '06-slide17-fertility-follow-up.jpg', 'cursor': (886, 732)},
    'long': {'src': '07-slide18-longevity-follow-up.jpg', 'cursor': (530, 607)},
    'x2o': {'src': '08-slide19-x2o-reply.jpg', 'cursor': (805, 600)},
    'hp01': {'src': '09-slide20-01-human-performance.jpg', 'scale': 1.125},
    'hp04': {'src': '10-slide20-04-order-pathway.jpg', 'scale': 1.125},
    'hp09': {'src': '11-slide20-09-the-model.jpg', 'scale': 1.125},
    'pitch': {'src': '12-slide21-guest-pitch-reply.jpg', 'cursor': (805, 550)},
    'snippets': {'src': '13-slide22-event-reminder-snippets.jpg', 'cursor': (265, 121), 'soft': True},
    'emailsvc': {'src': '14-slide23-email-services.jpg', 'cursor': (43, 361), 'soft': True},
    'phone': {'src': '15-slide23-phone-system.jpg', 'blur': [O(588, 294, 100, 16)], 'cursor': (43, 380), 'soft': True},    # forwarding number (a personal line)
    'athlete': {'src': '16-slide40-athlete-quiz-results-saved.jpg', 'scale': K},
}

# caption text for words voiced differently from how they're written (captions show the written form)
CAPTION_FIX = [
    (['mail', 'dot', 'susan', 'gladstein', 'dot', 'com'], 'mail.susangladstein.com'),
    (['x', 'two', 'o'], 'X2O'),
    (['a', 'r', 'w'], 'ARW'),
    (['a', 'two', 'p'], 'A2P'),
]

W = lambda key, cx, cy, z=1.0, d=None: [key, cx, cy, z] + ([d] if d else [])

SCENES = [
    {'id': 's01', 'kind': 'title', 'title': 'Title',
     'vo': "This is the December ninth update on Susan Gladstein's HighLevel account: what's done, what's open, and what comes "
           "next.",
     'text': ['Susan Gladstein · December 9', 'Where things stand']},

    {'id': 's02', 'kind': 'stats', 'title': 'In short',
     'vo': "In short. Susan's checklist has a hundred and five items. Fifteen were already live, and about fifty are built and "
           "waiting as drafts. The other thirty-nine need a person: a decision, a login, or a file only Susan's team has. None of "
           "this latest work was published or sent, and nothing in contacts was touched.",
     'cards': [
         {'at': 'w:checklist', 'value': '105', 'label': 'items on the checklist'},
         {'at': 'w:fifteen', 'value': '15', 'label': 'already live before we started'},
         {'at': 'w:fifty', 'value': '~50', 'label': 'built, waiting as drafts'},
         {'at': 'w:thirty', 'value': '39', 'label': 'need a decision, a login or a file'},
         {'at': 'w:published', 'icon': 'check', 'label': 'Nothing published or sent'},
         {'at': 'w:contacts', 'icon': 'check', 'label': 'Nothing in contacts touched'},
     ]},

    {'id': 's03', 'kind': 'list', 'title': 'Done since last time',
     'vo': "Since the last update, the form clean-up from December fourth to seventh is nearly done. Duplicate drafts "
           "were removed, and the eight follow-up drafts are clean. Every old A R W form is gone: a Forms search for A R W now comes "
           "back empty. And all one hundred and "
           "four email templates have been handled.",
     'items': [
         {'at': 'w:duplicate', 'text': 'Duplicate drafts removed; the 8 follow-up drafts are clean'},
         {'at': 'w:every', 'text': 'Every old ARW form is gone', 'tag': ['w:search', "Forms search for 'ARW': empty"]},
         {'at': 'w:all', 'text': 'All 104 email templates handled', 'tag': ['w:handled', '2 story emails: Needs Susan']},
     ]},

    {'id': 's04', 'kind': 'shots', 'title': 'Email templates',
     'vo': "Here's one, Team Athlete Quiz Results, in Marketing, Emails, Templates. Its Your Light Global line "
           "now says my Education and Resource Platform, and it's saved. Two story emails tell Amanda's own story, so they're "
           "renamed Needs Susan.",
     'segs': [{'shot': 'athlete', 'at': -0.6, 'cam': [W(0, *AC(512, 300), 1.0), W('w:line', *AC(470, 230), 1.6, 1.8),
                                                    W('w:saved', *AC(760, 160), 1.35, 1.4), W('w:two', *AC(512, 330), 1.0, 1.6)], 'drift': 0,
               'rings': [['w:team', A(366, 6, 292, 28)], ['w:line', A(342, 252, 282, 20)], ['w:saved', A(735, 66, 279, 40)],
                         ['w:two', None]]}]},

    {'id': 's05', 'kind': 'shots', 'title': 'The LifeWave site',
     'vo': "The LifeWave site, the Human Performance funnel, is nine pages, still a draft and not on a web address. All nine previews "
           "were checked fresh: no Amanda, no Walstrom, no placeholder text. Page one opens with the quiz, which now "
           "uses Susan's own form. The Order Pathway page sends people to Susan's own LifeWave shop and enrolment links. And the "
           "Privacy Policy and Terms pages are in Susan's name.",
     'segs': [{'shot': 'hp01', 'at': -0.6, 'cam': [W(0, *PC(640, 400), 1.0), W('w:page', *PC(640, 450), 1.25, 1.8)], 'drift': 0.02,
               'label': 'Page 1 of 9 · Human Performance',
               'rings': [['w:quiz', P(280, 186, 720, 528)]]},
              {'shot': 'hp04', 'at': 'w:order', 'cam': [W(0, *PC(640, 400), 1.0), W('w:lifewave#2', *PC(640, 980), 1.0, 3.0)], 'drift': 0,
               'label': 'Page 4 of 9 · Order Pathway',
               'rings': [['w:susan#2', P(50, 40, 295, 140)], ['w:lifewave#2', [P(96, 708, 520, 470), P(664, 708, 520, 470)]]]},
              {'shot': 'hp09', 'at': 'w:privacy', 'cam': [W(0, *PC(640, 400), 1.0)], 'drift': 0.03,
               'label': 'Page 9 of 9 · The Model',
               'rings': [['w:name', P(50, 40, 295, 140)]]}]},

    {'id': 's06', 'kind': 'shots', 'title': 'Quiz',
     'vo': "For the quiz, a follow-up series sends the More Life Guide, then emails on day two, five "
           "and nine. It's in Automation, Workflows, as Quiz, Nurture Sequence. Susan also gets a notice when someone "
           "finishes the quiz. Both are drafts, so nothing is sending yet.",
     'segs': [{'shot': 'quiz', 'at': -0.6, 'cam': [W(0, *OC(512, 420), 1.0), W('w:follow', *OC(530, 470), 1.7, 1.8),
                                                   W("w:it's", *OC(560, 200), 1.6, 1.6), W('w:both', *OC(820, 180), 1.6, 1.6)], 'drift': 0,
               'rings': [['w:follow', O(484, 308, 96, 386)], ["w:it's", O(428, 98, 166, 22)], ['w:notice', None],
                         ['w:both', O(898, 136, 106, 20)]]}]},

    {'id': 's07', 'kind': 'shots', 'title': 'Community',
     'vo': "For the Community, the welcome emails and the alerts for new, cancelled and failed-payment members are built as "
           "drafts. In Payments, Payment Links, the forty-nine dollar Community link is ready "
           "and not shared yet.",
     'segs': [{'shot': 'paylinks', 'at': -0.6, 'cam': [W(0, *OC(560, 260), 1.25), W('w:payments', *OC(570, 280), 1.6, 1.8)], 'drift': 0,
               'rings': [['w:payments', O(240, 132, 270, 34)], ['w:forty', O(252, 278, 636, 22)]]}]},

    {'id': 's08', 'kind': 'shots', 'title': 'Arizona',
     'vo': "For Arizona, four automations, a guest information form and the five ninety-seven Saturday Experience product are "
           "built as drafts. Here's the failed-payment alert, now with Arizona wording only. It's ready once Susan says yes. Her team will need to move the ticket holders over by hand by January twenty-third.",
     'segs': [{'shot': 'azalert', 'at': -0.6, 'cam': [W(0, *OC(540, 420), 1.35), W('w:here', *OC(560, 520), 1.6, 1.8),
                                                      W("w:it's", *OC(800, 170), 1.6, 1.6), W('w:her', *OC(540, 420), 1.35, 1.6)], 'drift': 0,
               'rings': [['w:here', O(428, 92, 166, 18)], ['w:arizona#2', O(528, 438, 144, 230)], ["w:it's", O(938, 118, 76, 18)],
                         ['w:her', None]]}]},

    {'id': 's09', 'kind': 'shots', 'title': 'Costa Rica',
     'vo': "For Costa Rica, the two villas and the seven fifty deposit are in Payments, Products. They're "
           "drafts and not in the online store, and the booking, payment-plan and waitlist automations are drafts too.",
     'segs': [{'shot': 'crprod', 'at': -0.6, 'cam': [W(0, *OC(570, 300), 1.3), W('w:villas', *OC(500, 300), 1.75, 1.8)], 'drift': 0.02,
               'rings': [['w:villas', [O(336, 334, 150, 26), O(336, 297, 156, 26)]], ['w:seven', O(336, 261, 136, 26)],
                         ['w:drafts', O(336, 258, 170, 102)], ['w:booking', None]]}]},

    {'id': 's10', 'kind': 'shots', 'title': 'Okinawa and future retreats',
     'vo': "For Okinawa, the scouting-trip emails now start when someone fills in the Okinawa form. The sequence is in Automation, "
           "Workflows, as a draft.",
     'segs': [{'shot': 'okinawa', 'at': -0.6, 'cam': [W(0, *OC(570, 260), 1.3), W('w:sequence', *OC(420, 280), 1.8, 1.8)], 'drift': 0,
               'rings': [['w:okinawa', O(232, 270, 140, 20)], ['w:draft', O(426, 271, 28, 18)]]}]},

    {'id': 's11', 'kind': 'shots', 'title': 'Fertility and Longevity',
     'vo': "Fertility and Longevity each have a live intake form. Each one sends an automatic email and a note "
           "to Susan. Here's Fertility Intake, Follow-up, with Susan picked to be told, and the same note on Longevity. Their "
           "products and purchase automations are drafts, and we guessed some product names, so please check them.",
     'segs': [{'shot': 'fert', 'at': -0.6, 'cam': [W(0, *OC(512, 420), 1.0), W("w:here's", *OC(760, 300), 1.55, 1.8)], 'drift': 0,
               'rings': [['w:live', O(898, 136, 106, 20)], ['w:automatic', O(442, 462, 160, 50)], ["w:here's", O(628, 306, 354, 30)]]},
              {'shot': 'long', 'at': 'w:same', 'cam': [W(0, *OC(700, 520), 1.5)], 'drift': 0,
               'rings': [['w:same+0.4', [O(442, 582, 160, 50), O(628, 536, 346, 30)]], ['w:products', None]]}]},

    {'id': 's12', 'kind': 'shots', 'title': 'LifeWave, X2O and podcast forms',
     'vo': "The LifeWave, X two O and practitioner inquiry forms are live, each with a warm reply and a note to Susan. Here's the "
           "X two O one. The podcast forms are live too: guest pitch, episode opt-in and media kit request. The media kit files "
           "still need to come from Susan's team.",
     'segs': [{'shot': 'x2o', 'at': -0.6, 'cam': [W(0, *OC(512, 420), 1.0), W("w:here's", *OC(470, 480), 1.5, 1.8)], 'drift': 0,
               'rings': [['w:live', O(898, 136, 106, 20)], ["w:here's", [O(442, 460, 160, 54), O(442, 580, 160, 54)]]]},
              {'shot': 'pitch', 'at': 'w:podcast', 'cam': [W(0, *OC(700, 420), 1.4)], 'drift': 0.02,
               'rings': [['w:guest', O(406, 98, 212, 22)], ['w:media', O(628, 218, 354, 32)], ['w:files', None]]}]},

    {'id': 's13', 'kind': 'shots', 'title': 'Texts and email',
     'vo': "Two event reminder texts, for a day before and an hour before, are saved in Marketing, Snippets. Susan's emails send from mail dot Susan Gladstein dot com, in Settings, "
           "Email Services. It's still warming up, so keep early sends small. And in Phone System, the business number "
           "is A two P verified for texting.",
     'segs': [{'shot': 'snippets', 'at': -0.6, 'cam': [W(0, *OC(400, 250), 1.6)], 'drift': 0.03,
               'rings': [['w:two', O(160, 240, 428, 34)]]},
              {'shot': 'emailsvc', 'at': 'w:susan', 'cam': [W(0, *OC(450, 260), 1.5)], 'drift': 0.03,
               'rings': [['w:mail', O(156, 250, 396, 44)], ['w:email#2', O(138, 128, 112, 20)], ["w:it's", O(156, 250, 396, 44)]]},
              {'shot': 'phone', 'at': 'w:and#2', 'cam': [W(0, *OC(330, 260), 1.6)], 'drift': 0.03,
               'rings': [['w:phone', O(132, 116, 64, 20)], ['w:verified', [O(222, 302, 42, 14), O(136, 150, 300, 20)]]]}]},

    {'id': 's14', 'kind': 'list', 'title': "What's still open, and why", 'icon': 'open',
     'vo': "Here's what's still open. The Order Pathway page still has Amanda's tracking ID and logo, because Susan's aren't "
           "in yet. A form called explore wellness is in the page code but doesn't exist in Susan's account. The "
           "Privacy and Terms pages are waiting on the Scottsdale address. The eight live follow-up emails need Susan to confirm "
           "their content. And the one-hour event reminder needs an event date and Susan's okay before it can send on its own.",
     'items': [
         {'at': 'w:order', 'text': "Order Pathway: Amanda's tracking ID and logo", 'tag': ['w:because', "Need Susan's"]},
         {'at': 'w:form', 'text': "'Explore wellness' form in the page code", 'tag': ['w:exist', 'Not in her account']},
         {'at': 'w:privacy', 'text': 'Privacy and Terms: the Scottsdale address', 'tag': ['w:waiting', 'Waiting on Susan']},
         {'at': 'w:eight', 'text': 'The 8 live follow-up emails', 'tag': ['w:confirm', 'Susan to confirm']},
         {'at': 'w:one', 'text': 'The 1-hour event reminder', 'tag': ['w:date', "Event date + Susan's OK"]},
     ]},

    {'id': 's15', 'kind': 'decisions', 'title': 'Decisions only Susan or Andrew can make',
     'vo': "These are for Susan or Andrew. One: Andrew picks the booking calendar, the LifeWave "
           "Business Interest Call or the twenty-minute Discovery Call. Two: the story emails need Susan's own story, or a "
           "general customer one. Three: the Community reminders send by themselves, or stay a text Susan sends by "
           "hand. Four: Brooke and Andrew pick when the Community products move to Stripe, since it affects billing. And "
           "five: whether to tighten the spoof-protection rule on Susan's email domain.",
     'items': [
         {'at': 'w:one', 'text': 'Booking step: Business Interest Call or the 20-min Discovery Call', 'tag': ['w:andrew', 'Andrew']},
         {'at': 'w:two', 'text': "Story emails: Susan's own story, or a general customer story", 'tag': ['w:own', 'Susan']},
         {'at': 'w:three', 'text': 'Community reminders: automatic, or a text sent by hand', 'tag': ['w:hand', 'Susan']},
         {'at': 'w:four', 'text': 'When the Community products move to Stripe (billing)', 'tag': ['w:brooke', 'Brooke + Andrew']},
         {'at': 'w:five', 'text': 'Tighten the email spoof-protection rule (DMARC)?', 'tag': ['w:domain', 'Susan or Andrew']},
     ]},

    {'id': 's16', 'kind': 'actions', 'title': 'What happens next',
     'vo': "Next steps. Susan: send her logo, the tracking ID and the Scottsdale address, and confirm the eight live follow-up "
           "emails. Her team: to switch a draft on, open it in Automation, Workflows, read it once, flip it to Publish, and "
           "save. They'll also set up the Showit redirect, and move the Arizona ticket holders by January twenty-third. And "
           "Andrew: approve the newsletter test send, add the Calendly token, and sort out the GoDaddy records and Kajabi "
           "access with Susan.",
     'cols': [
         {'at': 'w:susan', 'who': 'Susan', 'items': [['w:logo', 'Send her logo and the tracking ID'], ['w:scottsdale', 'Send the Scottsdale address'],
                                                     ['w:confirm', 'Confirm the 8 live follow-up emails']]},
         {'at': 'w:team', 'who': 'Her team', 'items': [['w:switch', 'Read each draft, flip to Publish, Save'],
                                                       ['w:showit', 'Set up the Showit /retreat redirect'],
                                                       ['w:move', 'Move Arizona ticket holders by Jan 23']]},
         {'at': 'w:andrew', 'who': 'Andrew', 'items': [['w:approve', 'Approve the newsletter test send'],
                                                       ['w:calendly', 'Add the Calendly token'],
                                                       ['w:godaddy', 'GoDaddy records + Kajabi access, with Susan']]},
     ]},

    {'id': 's17', 'kind': 'close', 'title': 'Close',
     'vo': "Nothing goes to customers until the drafts are switched on. Send over the "
           "decisions and files, and we'll finish the rest.",
     'text': ['Nothing goes out until the drafts are switched on', "Send the decisions and files, and we'll finish the rest"]},
]
