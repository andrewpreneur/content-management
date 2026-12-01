"""Susan Gladstein: team walkthrough (Dec 1, 2026). Kit: Drive folder 1R_42ohCJOAF9aT3ImhjwJjqq_Z8loYjw (script 02, direction 03,
screenshots/). Style pack: styles/client-walkthrough. One beat = one voiced line + one screenshot + one target (or none = wide).

Narrator: a calm guide voice, NOT Susan's (we don't voice-clone a real person without her OK). The kit's first-person lines that
say who is speaking ("Hi, I'm Susan", "my website", "I'll do those") are changed to name Susan; everything else is the kit's words.
Boxes are in the ORIGINAL screenshot pixels ([x, y, w, h]); prep.py crops browser chrome off 1024x768 shots and rescales to 1440x900.
"""

TITLE = 'Your account, one step at a time'
KICKER = 'Team training · Susan Gladstein'
LOWER = ('Susan Gladstein', 'Team training: running the account')
OUTRO = ("That's the account.", 'Start with the dashboard tomorrow morning.')

# PII: blurred in prep (emails, phones). Original pixels.
BLUR = {
    '15-contacts.png': [[425, 216, 170, 592], [597, 216, 162, 592]],
    '16-conversations.png': [[1180, 500, 190, 98]],
    '03-phone-numbers.jpg': [[590, 265, 72, 22]],
}

# v2 (Dec 1, Andrew): the team knows HighLevel, so no "what is a trigger" basics. Say where things are in THIS account, how
# they're wired, what's done, what's left for Susan and what needs approval. About half the length of v1.
CHAPTERS = [
    ('Welcome', [
        ('c1a', "This is a quick tour of Susan's account: where everything lives, what's done, what's left for Susan, and what still needs approval.", '14-dashboard.png', None),
        ('c1b', "One rule first. Everything new is a draft. Nothing goes live until Brooke approves it.", '14-dashboard.png', None),
        ('c1c', "The dashboard shows open leads, their value, and how many became customers. It reads straight from the pipeline.", '14-dashboard.png', [212, 120, 1199, 330]),
    ]),
    ('Contacts', [
        ('c2a', "Contacts has about four hundred and sixty-eight people, imported and tagged.", '15-contacts.png', [380, 145, 85, 24]),
        ('c2b', "The tags drive the automations. Referral, quiz and community tags each start a different path, so leave tags alone unless Brooke says so.", '15-contacts.png', [1255, 215, 166, 60]),
        ('c2c', "New quiz and form leads land at the top. Check the newest ones each Monday, and flag a missing tag to Brooke.", '15-contacts.png', [226, 216, 1195, 58]),
    ]),
    ('Conversations', [
        ('c3a', "Conversations is the shared inbox. Work the Unread tab, and answer everything within a working day.", '16-conversations.png', [258, 122, 58, 42]),
        ('c3b', "Star anything that needs Susan personally. Brooke takes the rest.", '16-conversations.png', [455, 122, 55, 42]),
        ('c3c', "Stop replies are marked automatically. Those people are never texted again.", '16-conversations.png', [540, 505, 455, 95]),
    ]),
    ('Calendars', [
        ('c4a', "Calendars are set up for Brooke, Kristen, Vanessa and Susan. Switch between them in the Manage view panel.", '17-calendars.png', [1196, 355, 210, 105]),
        ('c4b', "Booking hours are done, so don't change Calendar settings. Book through the booking link so the reminders fire.", '17-calendars.png', [566, 42, 132, 28]),
        ('c4c', "The account runs on GMT minus seven. If you see another time zone, tell Brooke.", '17-calendars.png', [203, 132, 55, 32]),
    ]),
    ('Opportunities', [
        ('c5a', "The pipeline in Opportunities runs New Lead, Follow-Up Needed, Call Booked, and on to customer.", '11-opportunities.jpg', [276, 350, 748, 56]),
        ('c5b', "Drag a card when something changes. The dashboard numbers come from this board, so keep it current.", '11-opportunities.jpg', [276, 350, 620, 190], {'drag': [740, 470]}),
        ('c5c', "Brooke and Susan review the board once a week. A card sitting in New Lead for a week gets a follow-up.", '11-opportunities.jpg', [276, 350, 305, 190]),
    ]),
    ('Forms and the quiz', [
        ('c6a', "The intake and inquiry forms are live, under Sites, then Forms.", '01-forms-list.jpg', [141, 228, 866, 475]),
        ('c6b', "The More Life quiz is not in the quiz builder. It's built in AI Studio, and right now it runs on a preview address.", '18-quizzes-page.png', [990, 42, 62, 28]),
        ('c6c', "Left to do: publish it on Susan's own website. That needs Susan's yes.", '10-live-homepage.jpg', [145, 210, 363, 46]),
        ('c6d', "Each result maps to one of five pathway guides, and each guide has its own follow-up email. Those are built, and they're drafts.", '19-nurture-templates.png', [226, 297, 1180, 190]),
    ]),
    ('Emails and the nurture drafts', [
        ('c7a', "The emails are under Marketing, Emails, Templates. Search Nurture to see all twenty.", '19-nurture-templates.png', [1256, 190, 158, 26]),
        ('c7b', "All twenty are written and saved as drafts, so none can send. They need Brooke's review before they go into a workflow.", '19-nurture-templates.png', [226, 527, 1180, 310]),
        ('c7c', "The broken community link is fixed. Every community link now goes to The Rooted Community's real page.", '07-quiz-day9-email.jpg', [462, 495, 255, 50]),
        ('c7d', "If an email needs a change, send Brooke the template name and the fix. Don't edit in place.", '08-email-templates.jpg', None),
    ]),
    ('Workflows', [
        ('c8a', "Automation, then Workflows. About sixty-two are built, and most are drafts.", '06-workflows-list.jpg', [190, 240, 767, 265]),
        ('c8b', "The Arizona guest details workflow is a good example. Its email steps point at real templates and it's ready for review.", '05-workflow-arizona-open.jpg', [400, 185, 252, 575]),
        ('c8c', "Nobody presses Publish on a workflow. Brooke approves each one first.", '05-workflow-arizona-open.jpg', [940, 118, 72, 18]),
    ]),
    ('Community, AI Studio and the apps', [
        ('c9a', "Memberships, then Communities. Members are already in The Rooted Community, billing is set up, and the website buttons link to it.", '13-client-portal.jpg', [619, 150, 130, 40]),
        ('c9b', "AI Studio holds the main site, the community site, and the apps, including the fertility app. Changes there wait for approval too.", '21-ai-studio.png', [10, 220, 180, 185]),
        ('c9c', "The Client Portal is where members get their courses and the fertility app. Leave its settings as they are.", '13-client-portal.jpg', [404, 137, 98, 66]),
        ('c9d', "The LifeWave site came in with the snapshot and stays unpublished. Susan still needs to add her name, photo, story and links.", '23-lifewave-site-funnels-list.png', [226, 200, 1188, 300]),
    ]),
    ('Payments and test purchases', [
        ('c10a', "Payments, then Products. About forty products are set up, with their payment links.", '24-payment-links.png', [309, 242, 1022, 160]),
        ('c10b', "Every offer gets a test purchase before launch, including the yearly community option and the retreat payment plans.", None, None,
         {'note': {'title': 'Every test purchase', 'items': ['Switch to test mode', 'Pay with a test card', 'Check the email and the access', 'Write down pass or fail']}}),
        ('c10c', "Nothing goes live until every test passes and the team signs off.", '09-products.jpg', None),
    ]),
    ("Settings, reporting and what's left", [
        ('c11a', "In Settings, the phone number and its address bundle are validated, and the mail domain and website domains are connected.", '03-phone-numbers.jpg', [140, 258, 870, 38]),
        ('c11b', "Reporting has the Appointment and Attribution reports. Check them weekly and send Brooke anything odd.", '25-reporting.png', [727, 42, 415, 28]),
        ('c11c', "What's left for Susan: the DKIM and DMARC records and the last redirects at her domain provider, the podcast, and the longevity offer.", None, None,
         {'note': {'title': "Still Susan's to do", 'items': ['DKIM and DMARC records', 'Last website redirects', 'The podcast', 'The longevity offer']}}),
        ('c11d', "Waiting on approval: the twenty nurture emails, the workflows, and publishing the quiz. Everything else is built and ready for review.", None, None,
         {'note': {'title': 'Needs approval', 'items': ['20 nurture emails (Brooke)', 'Workflows (Brooke)', 'Publish the quiz (Susan)']}}),
    ]),
]
OUTRO_LINE = "That's the account. Start with the dashboard tomorrow morning."
