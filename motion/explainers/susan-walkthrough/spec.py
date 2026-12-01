"""Susan Gladstein: team walkthrough (Dec 1, 2026). Kit: Drive folder 1R_42ohCJOAF9aT3ImhjwJjqq_Z8loYjw (script 02, direction 03,
screenshots/). Style pack: styles/client-walkthrough. One beat = one voiced line + one screenshot + one target (or none = wide).

Narrator: a calm guide voice, NOT Susan's (we don't voice-clone a real person without her OK). The kit's first-person lines that
say who is speaking ("Hi, I'm Susan", "my website", "I'll do those") are changed to name Susan; everything else is the kit's words.
Boxes are in the ORIGINAL screenshot pixels ([x, y, w, h]); prep.py crops browser chrome off 1024x768 shots and rescales to 1440x900.
"""

TITLE = 'Your account, one step at a time'
KICKER = 'Team training · Susan Gladstein'
LOWER = ('Susan Gladstein', 'Team training: running the account')
OUTRO = ("That's it.", 'Start with the dashboard tomorrow, and you are on your way.')

# PII: blurred in prep (emails, phones). Original pixels.
BLUR = {
    '15-contacts.png': [[425, 216, 170, 592], [597, 216, 162, 592]],
    '16-conversations.png': [[1180, 500, 190, 98]],
    '03-phone-numbers.jpg': [[590, 265, 72, 22]],
}

CHAPTERS = [
    ('Welcome', [
        ('c1a', "Hi, and welcome. I'm so glad you're here. In the next few minutes I'll walk you through Susan's account, one screen at a time.", '14-dashboard.png', None),
        ('c1b', "Nothing we look at today is going live. Everything new is a draft, and Brooke checks it before it goes anywhere.", '14-dashboard.png', None),
        ('c1c', "Let's start where Susan starts every morning. I click Dashboard in the left menu.", '14-dashboard.png', [18, 220, 163, 31]),
        ('c1d', "You can see the cards across the top. This one shows how many open leads we have.", '14-dashboard.png', [212, 120, 488, 330]),
        ('c1e', "This one shows their value.", '14-dashboard.png', [718, 120, 390, 330]),
        ('c1f', "And this one shows how many turned into customers.", '14-dashboard.png', [1123, 120, 288, 330]),
        ('c1g', "At the top, I can click Last 30 days to change the range.", '14-dashboard.png', [873, 48, 145, 28]),
        ('c1h', "I only need a quick look here. If a number surprises me, I dig in. That's the whole idea of the dashboard. It tells me where to look next.", '14-dashboard.png', None),
        ('c1i', "Before we go on, a tip. If a page ever looks blank, don't worry. Just wait ten seconds and refresh. Or click the same item again in the left menu. That fixes it almost every time.", '14-dashboard.png', [18, 220, 163, 31]),
        ('c1j', "I also keep the browser a little zoomed out so more fits on the screen. You can do the same. Press the control key and the minus key once. Now you can see more cards at once, and it's easier to read along.", '14-dashboard.png', None, {'keys': ['Ctrl', '−']}),
    ]),
    ('Contacts', [
        ('c2a', "Next, I click Contacts, right under Calendars. This is everyone we know.", '15-contacts.png', [18, 316, 163, 31]),
        ('c2b', "There are about four hundred and sixty-eight people here.", '15-contacts.png', [380, 145, 85, 24]),
        ('c2c', "Each row is one person, with their email, when they joined, and tags.", '15-contacts.png', [226, 216, 1195, 29]),
        ('c2d', "To find someone, I click the search box and type a name. I click the box. I type the name. And there they are.", '15-contacts.png', [1198, 144, 224, 28]),
        ('c2e', "When I click a name, their whole story opens: messages, notes and tasks.", '15-contacts.png', [262, 216, 160, 29]),
        ('c2f', "The tags matter a lot. They tell the system where a person came from, like a referral or the quiz.", '15-contacts.png', [1255, 215, 166, 60]),
        ('c2g', "So please don't change a tag unless Brooke says so. And never delete anyone. If something looks off, tell Brooke.", '15-contacts.png', [1255, 215, 166, 60]),
        ('c2h', "One more thing about contacts. When a new person joins from the quiz or a form, they show up at the top of this list. I like to glance at the newest ones each Monday.", '15-contacts.png', [226, 216, 1195, 58]),
        ('c2i', "I look at the tags and the date. If a tag looks missing, I tell Brooke instead of fixing it myself. That way, the system keeps working the way we planned.", '15-contacts.png', [920, 186, 500, 90]),
        ('c2j', "And remember, we are looking and learning here. We are not sending anything.", '15-contacts.png', None),
    ]),
    ('Conversations', [
        ('c3a', "Now I click Conversations. This is our shared inbox.", '16-conversations.png', [18, 252, 163, 31]),
        ('c3b', "On the left, the Unread tab shows messages waiting for us.", '16-conversations.png', [258, 122, 58, 42]),
        ('c3c', "I click one, and the chat opens in the middle.", '16-conversations.png', [255, 208, 248, 70]),
        ('c3d', "On the right are the contact's details and tags.", '16-conversations.png', [1172, 90, 198, 190]),
        ('c3e', "Here's one important thing. If someone writes the word Stop, they've asked us not to text them. The system marks it for us. We never message them again.", '16-conversations.png', [540, 505, 455, 95]),
        ('c3f', "To reply, I click the box at the bottom, type my answer, and check the name once more before I press send.", '16-conversations.png', [541, 853, 595, 32]),
        ('c3g', "Our goal is simple. Every unread message gets an answer within a working day.", '16-conversations.png', [258, 122, 58, 42]),
        ('c3h', "A small habit that helps. Star any conversation that needs Susan's personal answer. Then Brooke can answer the rest. We sort the inbox in two minutes.", '16-conversations.png', [455, 122, 55, 42]),
        ('c3i', "Also, look at the tags on each chat. They show whether this person came from the quiz, a retreat form, or the community.", '16-conversations.png', [1180, 210, 150, 60]),
        ('c3j', "That tells us what tone to use. Warm, curious, and never pushy. That's how we'd want to be treated too.", '16-conversations.png', None),
    ]),
    ('Calendars', [
        ('c4a', "Let's look at Calendars. I click Calendars in the left menu.", '17-calendars.png', [18, 284, 163, 31]),
        ('c4b', "This is the week view. Today is highlighted at the top.", '17-calendars.png', [520, 132, 128, 30]),
        ('c4c', "On the right, the Manage view panel lets me pick whose calendar I'm looking at. I can choose Brooke, Kristen, Vanessa or Susan.", '17-calendars.png', [1196, 355, 210, 105]),
        ('c4d', "I click Calendar settings to see each booking calendar. But I won't change anything there, because the hours are set.", '17-calendars.png', [566, 42, 132, 28]),
        ('c4e', "Each morning, I just check today and tomorrow, so nobody is surprised.", '17-calendars.png', [520, 132, 258, 30]),
        ('c4f', "If you need to book someone, always use the booking link, not a manual entry. That way the reminders go out the way we set them.", '17-calendars.png', None),
        ('c4g', "And if a time looks wrong, check the time zone at the top left of the grid. It says GMT minus seven for us. If you see a different one, tell Brooke.", '17-calendars.png', [203, 132, 55, 32]),
        ('c4h', "Small things like this can cause missed calls, and nobody likes that.", '17-calendars.png', None),
    ]),
    ('Opportunities', [
        ('c5a', "Now Opportunities. I click it in the left menu.", '11-opportunities.jpg', [23, 522, 194, 40]),
        ('c5b', "Each column is a stage: New Lead, Follow-Up Needed, Call Booked, and so on.", '11-opportunities.jpg', [276, 350, 748, 56]),
        ('c5c', "Each card is one person.", '11-opportunities.jpg', [276, 425, 305, 113]),
        ('c5d', "When something happens, like a booked call, I drag their card to the next column. It takes a second, and it keeps the dashboard honest.", '11-opportunities.jpg', [276, 350, 620, 190], {'drag': [740, 470]}),
        ('c5e', "Once a week, Brooke and Susan move any cards that changed.", '11-opportunities.jpg', None),
        ('c5f', "Here is why this matters. A tidy board shows who needs a follow-up today.", '11-opportunities.jpg', None),
        ('c5g', "If a card sits in New Lead for a week, send a kind note.", '11-opportunities.jpg', [276, 350, 305, 190]),
        ('c5h', "If a card is in Call Booked, prepare for the call.", '11-opportunities.jpg', [904, 350, 120, 56]),
        ('c5i', "The board is the to-do list. And because the dashboard reads it, the numbers stay true. It takes five minutes a week, and it saves hours.", '11-opportunities.jpg', None),
    ]),
    ('Forms and the quiz', [
        ('c6a', "Now the fun part: the quiz. First I click Sites, then Forms.", '01-forms-list.jpg', [539, 112, 32, 20]),
        ('c6b', "These are our live forms for intake and inquiries.", '01-forms-list.jpg', [141, 228, 866, 475]),
        ('c6c', "The More Life quiz was built in AI Studio, not in this quiz builder. Right now it lives on a preview address.", '18-quizzes-page.png', [990, 42, 62, 28]),
        ('c6d', "Our next step is to publish it on Susan's own website, and Susan will give the yes on that.", '10-live-homepage.jpg', [145, 210, 363, 46]),
        ('c6e', "Each quiz result leads to one of five pathway guides. Each guide has its own follow-up email.", '19-nurture-templates.png', [226, 297, 1180, 190]),
        ('c6f', "When someone finishes the quiz, they get the guide that fits them. That's how we make every person feel seen.", '19-nurture-templates.png', [226, 297, 1180, 190]),
        ('c6g', "Let me add what happens after the quiz. The result page shows the person's pathway. The follow-up email carries the matching guide.", '19-nurture-templates.png', [226, 450, 1180, 38]),
        ('c6h', "Then the nurture emails keep in touch with short, useful notes over the next weeks.", '19-nurture-templates.png', [226, 527, 1180, 310]),
        ('c6i', "Every one of those is a draft today. So when we turn them on, we do it on purpose, together, after Brooke's review. That's how we protect the trust our people give us.", '19-nurture-templates.png', None),
    ]),
    ('Emails and the nurture drafts', [
        ('c7a', "Now emails. I click Marketing, then Emails, then Templates.", '08-email-templates.jpg', [319, 140, 52, 20]),
        ('c7b', "In the search box I type Nurture.", '19-nurture-templates.png', [1256, 190, 158, 26]),
        ('c7c', "And here are our twenty nurture emails, Nurture one through twenty. Every one is a draft. That means none can send by itself.", '19-nurture-templates.png', [226, 527, 1180, 310]),
        ('c7d', "I click one to open it. Here's an example, our Quiz Day nine email. I read the subject, the preview line, the body, and the button.", '07-quiz-day9-email.jpg', [438, 153, 302, 540]),
        ('c7e', "Then I read it out loud. If it sounds like Susan, warm and simple, it passes.", '07-quiz-day9-email.jpg', [462, 375, 255, 170]),
        ('c7f', "Brooke does this for all twenty. When she approves them, she tells Susan. Only after that do we place them in a workflow.", '07-quiz-day9-email.jpg', None),
        ('c7g', "When you review, ask three questions. Does it sound like Susan? Is there one clear next step? Do all the links work?", None, None,
         {'note': {'title': 'Three questions for every email', 'items': ['Does it sound like Susan?', 'Is there one clear next step?', 'Do all the links work?']}}),
        ('c7h', "The old community link was broken, and we fixed it, so check any link that says community. It should go to The Rooted Community's real page.", '07-quiz-day9-email.jpg', [462, 495, 255, 50]),
        ('c7i', "If something is off, write the template's name and what's wrong, and send it to Brooke. Please don't edit it on the spot unless she says so.", '08-email-templates.jpg', None),
    ]),
    ('Workflows', [
        ('c8a', "Next, Automation, then Workflows. A workflow is a set of steps that runs on its own.", '06-workflows-list.jpg', [192, 112, 46, 22]),
        ('c8b', "We have about sixty-two of them. Most are drafts for now.", '06-workflows-list.jpg', [190, 240, 767, 265]),
        ('c8c', "I click one, the Arizona guest details workflow, and the builder opens.", '06-workflows-list.jpg', [190, 477, 767, 26]),
        ('c8d', "At the top is the trigger, the thing that starts it.", '05-workflow-arizona-open.jpg', [403, 187, 120, 75]),
        ('c8e', "Below are the steps: wait, send an email, add a tag.", '05-workflow-arizona-open.jpg', [465, 337, 185, 355]),
        ('c8f', "I check that each email step names a real template.", '05-workflow-arizona-open.jpg', [531, 577, 118, 35]),
        ('c8g', "And I never press Publish. Brooke approves first. That's our rule.", '05-workflow-arizona-open.jpg', [940, 118, 72, 18]),
        ('c8h', "Let me explain the steps a little more. A wait step just pauses the workflow, for example for two days.", '05-workflow-arizona-open.jpg', [466, 337, 118, 35]),
        ('c8i', "An email step sends a template. A tag step adds a label to the person.", '05-workflow-arizona-open.jpg', [531, 577, 118, 115]),
        ('c8j', "Together they make a little journey. When you open a workflow, read it from top to bottom like a story.", '05-workflow-arizona-open.jpg', [400, 185, 252, 575]),
        ('c8k', "If the story makes sense and the emails are right, it's ready for Brooke's review. And again, we only look. We don't turn it on today.", '05-workflow-arizona-open.jpg', None),
    ]),
    ('Community, AI Studio and the apps', [
        ('c9a', "Now, our community and our apps. In Memberships, then Communities, our members are already inside The Rooted Community, and their billing is set up.", '13-client-portal.jpg', [619, 150, 130, 40]),
        ('c9b', "Our website buttons now take people to the community's real page.", '10-live-homepage.jpg', [222, 152, 100, 26]),
        ('c9c', "Then I click AI Studio. These are Susan's projects: the main site, the community site, and the apps, including the fertility app.", '21-ai-studio.png', [10, 220, 180, 185]),
        ('c9d', "We can open one and ask for a change in the chat. But we don't publish anything until we agree.", '21-ai-studio.png', [561, 277, 500, 88]),
        ('c9e', "And the LifeWave site came with our snapshot. It still needs Susan's name, photo and story, so it stays unpublished.", '21-ai-studio.png', [818, 618, 276, 200]),
        ('c9f', "The Client Portal is where members find their courses and the fertility app. It's a separate area, so please don't change its settings.", '13-client-portal.jpg', [404, 137, 98, 66]),
        ('c9g', "If a member says they can't get in, check that they're in the community list, then ask Brooke.", '13-client-portal.jpg', [619, 150, 130, 40]),
        ('c9h', "About LifeWave: Susan will add her story and her links herself, or tell the team exactly what to put. We never invent a link or an ID. If one is missing, we leave a clear placeholder.", '23-lifewave-site-funnels-list.png', [226, 200, 1188, 300]),
    ]),
    ('Payments and test purchases', [
        ('c10a', "Let's talk payments. I click Payments, then Products.", '09-products.jpg', [620, 112, 52, 20]),
        ('c10b', "We have about forty products.", '09-products.jpg', [258, 207, 50, 14]),
        ('c10c', "Before we test any purchase, we switch to test mode. We use a test card. We check the confirmation email and the access. Then we write down pass or fail.", None, None,
         {'note': {'title': 'Every test purchase', 'items': ['Switch to test mode', 'Pay with a test card', 'Check the email and the access', 'Write down pass or fail']}}),
        ('c10d', "We never use a real card, and nothing goes live until the team confirms every test passed.", '09-products.jpg', None),
        ('c10e', "A test purchase takes about five minutes. Open the payment link in a private window.", '24-payment-links.png', [550, 255, 230, 25]),
        ('c10f', "Pay with the test card. Check the email. Check the access. Then write pass or fail with the date.", '24-payment-links.png', [309, 242, 1022, 160]),
        ('c10g', "We do this for every offer, including the yearly community option and the retreat payment plans.", '24-payment-links.png', [309, 242, 1022, 160]),
        ('c10h', "When every row says pass, the team confirms, and only then do we talk about going live. Not before.", '24-payment-links.png', None),
    ]),
    ("Settings, reporting and what's left", [
        ('c11a', "Last, Settings and Reporting. In Settings, Phone Numbers shows our number", '03-phone-numbers.jpg', [140, 258, 870, 38]),
        ('c11b', "and the validated address bundle.", '02-phone-regulatory-bundles.jpg', [865, 345, 65, 26]),
        ('c11c', "Email Services shows our mail domain.", '04-email-services.jpg', [283, 378, 305, 75]),
        ('c11d', "Domains shows our website addresses.", '12-domains.jpg', [503, 137, 83, 42]),
        ('c11e', "Then I click Reporting. Here I can build a report, or open the Appointment and Attribution reports.", '25-reporting.png', [727, 42, 415, 28]),
        ('c11f', "Once a week I look at those and note anything for Brooke.", '25-reporting.png', None),
        ('c11g', "A few things are still Susan's: the DKIM and DMARC settings, the podcast, and the longevity offer. Everything else is ready for review.", None, None,
         {'note': {'title': "Still Susan's to do", 'items': ['DKIM and DMARC records', 'The podcast', 'The longevity offer']}}),
        ('c11h', "A last word on settings. The email domain proves our emails really come from us, and two small records called DKIM and DMARC finish that job.", '04-email-services.jpg', [283, 378, 305, 75]),
        ('c11i', "They live in Susan's domain provider, so that part is hers. The same goes for the last website redirects. She'll do those.", '12-domains.jpg', [596, 137, 115, 42]),
        ('c11j', "The podcast and the longevity offer are her decisions too. Everything else, we've built together, and it's ready for your review.", '12-domains.jpg', None),
    ]),
]
OUTRO_LINE = "That's it. Thank you for watching. Start with the dashboard tomorrow morning, and you're on your way."
