"""Susan Gladstein: "What's done" video (Dec 3, 2026). Andrew: "the final iteration for susan's video".
Brief: Drive folder 1OYHIuoTc7_rCN9dhFwlIrMjMqDl82PmW → 04-Video-Script-Content-Engine.md + video/shotlist.json + video/assets/
(+ screenshots/lifewave/01-human-performance.png full-length scroll). 15 scenes, 16:9 1920x1080 30 fps, about 4:45.
Style: plum #7A2E52, cream #FAF7F4, gold #C9962E, serif headings (Playfair), gentle push-ins and cross-fades, soft acoustic music.
Rules: drafts, so never say or show that anything is published or sent; only the script's numbers.

Built on motion/explainers/susan-walkthrough (v1/v2): kit prep + PII blur, highlight ring, note cards, Claire narrator, mix.
Voice text = the script's words. Three spellings are changed only so Claire says them right (captions show the written form):
  "mail.susangladstein.com" → "mail dot Susan Gladstein dot com" (the script already spells out "mail dot … dot com"),
  "X39" → "X thirty-nine", "X2O" → "X two O".

Coordinates: kit pixels (after prep: 1024x768 browser captures lose the top 88 px of browser chrome and are scaled to 1440x900;
1440x900 and 1920x1080 images stay as they are). Cues: seconds from the scene's voice start, or 'w:word' (first word that starts
with it), 'w:word#2' (second one), optional '+0.3' / '-0.3'; 'end-1.2' = from the end of the line.
"""

TITLE = "Susan Gladstein: here's what's done"

# Voiced with a period instead of the script's question mark (punctuation only): "where … and when should it go up?" is a wh-question,
# which falls in natural speech, but Claire lifted it in all 6 takes + 10 stitched retries. Captions keep the "?".
VOICE_TEXT = {'s13_4': 'Two: where should the LifeWave site live, and when should it go up.'}

# kit images: source file in the brief's assets (or screenshots/lifewave), optional crop in ORIGINAL pixels, blur boxes in KIT pixels
SHOTS = {
    'forms': {'src': '01-forms-list.jpg', 'blur': [[1150, 368, 112, 22], [1150, 436, 112, 22], [1150, 806, 112, 22]]},  # team names
    'regulatory': {'src': '02-phone-regulatory-bundles.jpg'},
    'phone': {'src': '03-phone-numbers.jpg', 'blur': [[828, 252, 96, 22]]},                                          # forwarding number
    'emailsvc': {'src': '04-email-services.jpg'},
    'wfopen': {'src': '05-workflow-arizona-open.jpg'},
    'wflist': {'src': '06-workflows-list.jpg'},
    'products': {'src': '09-products.jpg'},
    'portal': {'src': '13-client-portal.jpg'},
    'community': {'src': '20-community.jpg', 'crop': [0, 88, 770, 640], 'destripe': True},   # capture has column stripes + black edge
    'aistudio': {'src': '21-ai-studio.png'},
    'paylinks': {'src': '24-payment-links.png'},
    'nurture1': {'src': 'emails-nurture-01-10.png'},
    'nurture2': {'src': 'emails-nurture-11-20.png'},
    'guides': {'src': 'emails-quiz-guides.png'},
    'welcomes': {'src': 'emails-welcomes.png'},
    'lwall': {'src': 'lifewave-all-pages.png'},
    'lw1scroll': {'src': 'scroll-01.png', 'scale': 1.125},          # 1280 wide full-length scroll → 1440 wide
    'lw2': {'src': 'lifewave-02-discover-x39.png'},
    'lw3': {'src': 'lifewave-03-opportunity.png'},
    'lw4': {'src': 'lifewave-04-order-pathway.png'},
    'lw5': {'src': 'lifewave-05-privacy-policy.png'},
    'lw6': {'src': 'lifewave-06-schedule-a-call.png'},
    'lw7': {'src': 'lifewave-07-terms.png'},
    'lw8': {'src': 'lifewave-08-thank-you.png'},
    'lw9': {'src': 'lifewave-09-the-model.png'},
}

# caption text for words that are voiced differently from how they're written
CAPTION_FIX = [
    (['mail', 'dot', 'susan', 'gladstein', 'dot', 'com'], 'mail.susangladstein.com'),
    (['x', 'thirty-nine'], 'X39'), (['x', 'thirty', 'nine'], 'X39'),
    (['x', 'two', 'o'], 'X2O'),
]

ROWS = lambda y: [200, y - 15, 730, 30]          # a forms-list row by its centre line
TILE = lambda i: [60 + 363 * (i % 5), 110 + 475 * (i // 5), 345, 457]   # LifeWave grid tile i (0-8)

SCENES = [
    {'id': 's01', 'kind': 'title', 'title': 'Title',
     'vo': "Susan, your new system is built. Here's a quick look at everything we've finished for you.",
     'text': ['Susan Gladstein', "Here's everything that's done"]},

    {'id': 's02', 'kind': 'stats', 'title': 'At a glance',
     'vo': "In one view: your intake and inquiry forms are live. All forty products and prices are checked. Business texting is approved, "
           "and your emails send from your own address. Twenty nurture emails and five quiz guides are written and saved as drafts. "
           "And your LifeWave site is built: nine pages, ready for you to review.",
     'cards': [
         {'at': 'w:intake', 'value': '9', 'label': 'forms live'},
         {'at': 'w:forty', 'value': '40', 'label': 'products, prices checked'},
         {'at': 'w:texting', 'icon': 'check', 'label': 'Texting approved'},
         {'at': 'w:emails', 'icon': 'mail', 'label': 'Email from mail.susangladstein.com'},
         {'at': 'w:twenty', 'value': '20 + 5', 'label': 'nurture emails + quiz guides (drafts)'},
         {'at': 'w:lifewave', 'value': '9', 'label': 'LifeWave site pages (draft)'},
     ]},

    {'id': 's03', 'kind': 'shots', 'title': 'Forms that are live',
     'vo': "These forms are live now: fertility and longevity intake, the LifeWave, X two O and practitioner inquiries, the podcast and "
           "media forms, and the Arizona and Costa Rica forms. Each one tags the person and lets your team know.",
     'segs': [{'shot': 'forms', 'at': -0.6, 'cam': [[0, 720, 470, 1.0], [0.6, 640, 500, 1.2, 3.0]], 'drift': 0.03,
               'rings': [['w:fertility', ROWS(480)], ['w:longevity', ROWS(615)], ['w:lifewave', ROWS(581)],
                         ['w:podcast', ROWS(750)], ['w:arizona', ROWS(244)], ['w:costa', ROWS(412)], ['w:each', None]]}]},

    {'id': 's04', 'kind': 'shots', 'title': 'Texting and email', 'lead': 1.6,
     'vo': "Your business number is approved for texting. And your emails now send from mail dot Susan Gladstein dot com, which is still "
           "warming up, so it builds a good reputation over the next few weeks.",
     'segs': [{'shot': 'regulatory', 'at': -1.6, 'cam': [[0, 860, 330, 1.2], [-0.8, 900, 340, 1.35, 2.0]],
               'rings': [['w:business', [1220, 366, 92, 30]]]},
              {'shot': 'phone', 'at': 'w:approved-0.35', 'cam': [[0, 430, 268, 1.9], ['w:approved', 430, 268, 2.1, 2.5]], 'drift': 0,
               'rings': [['w:approved', [306, 261, 72, 24]]]},
              {'shot': 'emailsvc', 'at': 'w:emails', 'cam': [[0, 800, 420, 1.15], [0.3, 720, 450, 1.5, 2.0]],
               'rings': [['w:mail', [396, 406, 432, 108]]]}]},

    {'id': 's05', 'kind': 'shots', 'title': 'Products and payments',
     'vo': "All forty products are in, with the right prices, like the Arizona Saturday Experience at five ninety-seven and the Costa Rica "
           "deposit at seven fifty. Before anything goes live, every purchase is tested in test mode.",
     'segs': [{'shot': 'products', 'at': -0.6, 'cam': [[0, 800, 280, 1.3], ['w:costa', 800, 620, 1.3, 3.5]], 'drift': 0,
               'rings': [['w:forty', [360, 166, 74, 24]], ['w:arizona', [470, 242, 290, 34]], ['w:costa', None]]},
              {'shot': 'paylinks', 'at': 'w:before', 'cam': [[0, 820, 300, 1.15], [0.2, 820, 300, 1.35, 3]],
               'rings': [['w:every', [318, 303, 704, 38]]]}]},

    {'id': 's06', 'kind': 'shots', 'title': 'The More Life Quiz',
     'vo': "When someone takes the More Life Quiz, they get one of five pathway guides. Community, longevity, fertility, retreats or "
           "podcast. Each guide is written in your voice, with one clear next step, and links to a matching episode of Faith Over Pharma.",
     'segs': [{'shot': 'guides', 'at': -0.6, 'cam': [[0, 960, 540, 1.0], ['w:each', 232, 330, 3.0, 1.8], ['w:links', 232, 610, 3.0, 1.2],
                                                     ['end+0.2', 960, 540, 1.0, 1.6]], 'drift': 0,
               'tags': [['w:community', 232, 960, 'Community'], ['w:longevity', 595, 960, 'Longevity'], ['w:fertility', 958, 960, 'Fertility'],
                        ['w:retreats', 1321, 960, 'Retreats'], ['w:podcast', 1684, 960, 'Podcast'], ['w:each', None]],
               'rings': [['w:links+0.4', [90, 608, 272, 46]], ['end', None]]}]},

    {'id': 's07', 'kind': 'shots', 'title': 'Nurture emails 1–20',
     'vo': "After that, twenty short nurture emails keep in touch over the following weeks, from 'Your More Life Guide is here' to 'Come "
           "to Arizona' and 'Dreaming of Costa Rica'. Every one now has a subject line and preview text. All twenty are drafts, waiting "
           "for Brooke's read-through.",
     'segs': [{'shot': 'nurture1', 'at': -0.6, 'cam': [[0, 960, 540, 1.0]], 'drift': 0.05,
               'rings': [['w:your', [60, 111, 344, 44]]]},
              {'shot': 'nurture2', 'at': 'w:come-0.2', 'trans': 'slide', 'cam': [[0, 960, 540, 1.0], ['w:subject', 232, 620, 2.6, 1.4],
                                                                                 ['w:all', 960, 540, 1.0, 1.4]], 'drift': 0,
               'rings': [['w:come+0.3', [1149, 111, 344, 44]], ['w:dreaming', [60, 586, 344, 44]], ['w:all', None]]}]},

    {'id': 's08', 'kind': 'shots', 'title': 'Welcome emails',
     'vo': "Plus the welcome emails: the Rooted Community welcome, the newsletter welcome, and the two LifeWave welcomes for new customers "
           "and brand partners, now with your logo at the top.",
     'segs': [{'shot': 'welcomes', 'at': -0.6, 'cam': [[0, 560, 470, 1.5], ['w:newsletter', 800, 470, 1.5, 1.6],
                                                       ['w:lifewave', 1330, 470, 1.5, 2.0]], 'drift': 0,
               'rings': [['w:rooted', [104, 171, 348, 74]], ['w:newsletter', [516, 116, 432, 80]], ['w:lifewave', None],
                         ['w:logo', [[1128, 148, 116, 76], [1582, 148, 116, 76]]]]}]},

    {'id': 's09', 'kind': 'shots', 'title': 'Automations',
     'vo': "Behind the scenes, about sixty workflows do the follow-up for you. A few Arizona ones are already on. The rest are drafts, "
           "so nothing sends until your team says yes.",
     'segs': [{'shot': 'wflist', 'at': -0.6, 'cam': [[0, 800, 400, 1.2]],
               'rings': [['w:arizona', [328, 500, 340, 84]]]},
              {'shot': 'wfopen', 'at': 'w:rest', 'cam': [[0, 740, 430, 1.1], ['w:nothing', 740, 560, 1.25, 1.6]],
               'rings': [['w:rest+0.4', [561, 134, 178, 116]], ['w:nothing', [553, 340, 369, 520]]]}]},

    {'id': 's10', 'kind': 'shots', 'title': 'Community, AI Studio and portal',
     'vo': "Your members are inside The Rooted Community with billing set up. Your sites and the fertility app live in AI Studio, and "
           "members find their courses in the client portal.",
     'segs': [{'shot': 'community', 'at': -0.6, 'cam': [[0, 640, 520, 1.0]],
               'rings': [['w:rooted', [812, 468, 228, 430]]]},
              {'shot': 'aistudio', 'at': 'w:sites', 'cam': [[0, 560, 300, 1.3]], 'rings': [['w:sites+0.4', [8, 218, 186, 192]]]},
              {'shot': 'portal', 'at': 'w:members#2', 'cam': [[0, 860, 300, 1.15]],
               'rings': [['w:courses', [718, 86, 144, 62]], ['w:portal', [564, 66, 148, 102]]]}]},

    {'id': 's11', 'kind': 'shots', 'title': 'Your LifeWave site',
     'vo': "Now your LifeWave site. It's built from the Human Performance funnel, nine pages, all with your name, your photos, your phone "
           "and your own LifeWave links.",
     'segs': [{'shot': 'lwall', 'at': -0.6, 'cam': [[0, 960, 560, 1.0]], 'drift': 0.04,
               'pulses': {'from': 'w:built', 'to': 'end-0.4', 'boxes': [TILE(i) for i in range(9)]}}]},

    {'id': 's12', 'kind': 'shots', 'title': 'The 9 pages',
     'vo': "Here's each page. Human Performance welcomes people and invites them to watch and learn. Discover X thirty-nine explains the "
           "technology. Opportunity and The Model show the business side. Order Pathway sends people to your own LifeWave shop and sign-up "
           "links. Schedule a Call books time with you, and the Thank You page has your photo. Your Privacy Policy and Terms are in your "
           "name. It's all a draft and not on a web address yet, so nobody sees it until you choose where it goes.",
     'segs': [{'shot': 'lw1scroll', 'at': -0.6, 'cam': [[0, 720, 360, 1.0], ['w:welcomes', 720, 1700, 1.0, 4.5]], 'drift': 0,
               'label': 'Page 1 of 9 · Human Performance'},
              {'shot': 'lw2', 'at': 'w:discover', 'label': 'Page 2 of 9 · Discover X39', 'cam': [[0, 960, 540, 1.0]]},
              {'shot': 'lw3', 'at': 'w:opportunity', 'label': 'Page 3 of 9 · Opportunity', 'cam': [[0, 960, 540, 1.0]]},
              {'shot': 'lw9', 'at': 'w:model', 'label': 'Page 9 of 9 · The Model', 'cam': [[0, 960, 540, 1.0]]},
              {'shot': 'lw4', 'at': 'w:order', 'label': 'Page 4 of 9 · Order Pathway', 'cam': [[0, 960, 540, 1.0]]},
              {'shot': 'lw6', 'at': 'w:schedule', 'label': 'Page 6 of 9 · Schedule a Call', 'cam': [[0, 960, 540, 1.0]]},
              {'shot': 'lw8', 'at': 'w:thank', 'label': 'Page 8 of 9 · Thank You', 'cam': [[0, 960, 540, 1.0]]},
              {'shot': 'lw5', 'at': 'w:privacy', 'label': 'Page 5 of 9 · Privacy Policy', 'cam': [[0, 960, 540, 1.0]]},
              {'shot': 'lw7', 'at': 'w:terms', 'label': 'Page 7 of 9 · Terms', 'cam': [[0, 960, 540, 1.0]]},
              {'shot': 'lwall', 'at': "w:it's", 'cam': [[0, 960, 560, 1.0]], 'drift': 0.03,
               'rings': [['w:draft', [52, 22, 1070, 66]]]}]},

    {'id': 's13', 'kind': 'decisions', 'title': 'A few decisions from you',
     'vo': "Here's what we need from you. One: can we set up your email security records and the last redirects with you? We recommend "
           "yes. Two: where should the LifeWave site live, and when should it go up? Three: confirm the longevity offer and its price. "
           "Four: send the podcast media kit and links. And five, optional: would you like your personal story added to the LifeWave site?",
     'items': [
         {'at': 'w:one', 'text': 'Set up the email security records (DKIM, DMARC) and the last redirects with us?', 'tag': ['w:recommend', 'Recommended: yes']},
         {'at': 'w:two', 'text': 'LifeWave site: which web address, and when do we publish?'},
         {'at': 'w:three', 'text': 'Longevity: confirm the offer and price so we can finish it'},
         {'at': 'w:four', 'text': 'Podcast: send the media kit files and links'},
         {'at': 'w:five', 'text': 'Optional: add your personal story section to the LifeWave site?'},
     ]},

    {'id': 's14', 'kind': 'actions', 'title': 'Next steps',
     'vo': "Action items. For you, Susan: answer those five decisions and send the podcast details. For Brooke: read and approve the quiz "
           "guides and the twenty nurture emails, review the workflows, and run the test purchases. And for our team: add the Community "
           "Welcome subject line, set up your email records, and publish LifeWave on the address you choose.",
     'cols': [
         {'at': 'w:susan', 'who': 'Susan', 'items': [['w:answer', 'Answer the 5 decisions'], ['w:send', 'Send podcast media kit + episode choice'],
                                                     ['w:send+1.0', 'Confirm the longevity offer and price']]},
         {'at': 'w:brooke', 'who': 'Brooke', 'items': [['w:read', 'Read and approve the 5 quiz guides and Nurture 1-20'],
                                                       ['w:review', 'Review the draft workflows'], ['w:run', 'Run the test purchases (test mode)']]},
         {'at': 'w:team', 'who': 'Our team', 'items': [['w:add', 'Add the Community Welcome subject line'],
                                                         ['w:set', 'Set DKIM/DMARC and redirects once approved'],
                                                         ['w:publish', 'Publish LifeWave on the chosen address']]},
     ]},

    {'id': 's15', 'kind': 'close', 'title': 'Close',
     'vo': "That's everything. It's built, it's checked, and it's ready for your review. Send us your decisions, and we'll take it from there.",
     'text': ["It's built, checked and ready", "Reply with your decisions and we'll take it from there"]},
]
