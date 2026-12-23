# One-shot prompt: public "MCP" page for the Your Content System website

Paste everything below the line into the website builder (not into the app). Facts come from the live server code
(content-hq `docs/mcp.md`, `_shared/mcp_tools.ts`, `_shared/accountpure.ts`) as of Dec 23, 2026: 257 tools in 14 groups,
41 resources + 8 templates, 8 prompts. If the tool count changes, update the number in the prompt.

---

Build one public marketing + documentation page at `/mcp` for **Your Content System**, a content platform for creators and agencies
(ideas, scripts, editing, thumbnails, approvals, a smart content calendar, posting, Instagram trial reels, YouTube uploads, analytics).
The page explains our **MCP server**: it lets Claude, ChatGPT, Cursor or any AI agent run a person's whole Your Content System account,
within their plan, with the same permissions they have in the app. Audience: creators, agency owners and their developers. Plain,
confident language, no hype, no em dashes, short sentences. Every line should read like a person wrote it.

**Design.** Match the site's existing look (use its colours, fonts, header and footer). Calm and premium: lots of white space,
rounded cards, one accent colour, frosted-glass cards are welcome. Fully responsive (looks right at 375 px wide, no sideways
scroll), keyboard accessible, visible focus rings, WCAG AA contrast, light and dark mode. Sticky table of contents on desktop
(left side), collapsible on phones. Every code block has a Copy button that shows "Copied" for 2 seconds. Smooth-scroll anchors.
No stock photos; use simple drawn diagrams (inline SVG) where noted. Page title: "Your Content System MCP: run your content
from any AI agent". Meta description: "Connect Claude, ChatGPT, Cursor or any AI agent to Your Content System. 257 tools, sign in
with OAuth, nothing posts without your approval."

**Sections, in this order:**

1. **Hero.** Headline: "Run your content from any AI agent." Sub: "Connect Claude, ChatGPT, Cursor or your own agent to Your Content
   System. It can plan, write, edit, make thumbnails, fill your calendar and report what's working, as you, inside your plan. Nothing
   posts until you approve it." Primary button "Connect in 2 minutes" (anchors to #connect). Secondary button "Read the docs"
   (anchors to #tools). Below it, a copyable server URL pill: `https://auth.yourcontentsystem.com/functions/v1/mcp`. Three small
   stats: "257 tools", "Sign in with OAuth", "Works on every plan".

2. **What your agent can do** (cards, 2 x 3 grid, an icon each):
   - Ideas and scripts: suggest ideas from your brand and competitors, write hooks and scripts, plan long-form videos with titles
     and thumbnails before you film.
   - Editing: drop a raw video in Google Drive and get an edited short-form set plus Instagram trial reel versions; long-form intros,
     montage openings and clips.
   - Thumbnails: research what wins on your topic, plan three concepts from your references, build and self-check them.
   - Approvals and calendar: see what's waiting, request changes, move or cancel slots, suggested posting times.
   - YouTube: send finished videos (private, public at the suggested time), change titles, descriptions, thumbnails, launch kits.
   - Results: analytics for 7 and 30 days, top and bottom posts, trial reel winners, what works for your account.

3. **How it works** (#how). A simple inline SVG diagram: "Your AI app" → "MCP server (sign in once)" → "Your Content System
   (your workspace, your brand, your role)" → "Google Drive, YouTube, Instagram, HighLevel, vidIQ, your editing agent". Under it,
   three short points: it acts as you, with your role (viewer, editor, admin, owner); it only sees the workspace and brand you
   pick when you sign in; every action goes through the same checks as the app.

4. **Connect** (#connect). Tabs, one per app, each with numbered steps and a copyable command or URL:
   - **Claude (web and desktop):** Settings → Connectors → Add custom connector → name it "Your Content System" → paste the
     server URL → Add → Connect → sign in → pick your workspace and brand → Allow.
   - **Claude Code:** `claude mcp add --transport http ycs https://auth.yourcontentsystem.com/functions/v1/mcp`, then run `claude`,
     type `/mcp`, choose `ycs` and Authenticate.
   - **ChatGPT:** where your plan offers custom connectors: Settings → Connectors (or Apps) → add a custom connector → paste the
     server URL → sign in → Allow.
   - **Cursor:** Settings → MCP → Add new server, or in `.cursor/mcp.json`:
     `{"mcpServers":{"ycs":{"url":"https://auth.yourcontentsystem.com/functions/v1/mcp"}}}` → Needs login → sign in.
   - **VS Code and other MCP apps:** add an HTTP MCP server with the URL; any client that supports MCP authorization signs in the
     same way.
   - **Scripts and apps that can't sign in (personal token):** in the app open Settings → Agent & MCP → Personal token → Make token
     (shown once). Send it as `Authorization: Bearer ycs_…`, or add `?key=ycs_…` to the URL for clients that only take a URL.
     `claude mcp add --transport http ycs https://auth.yourcontentsystem.com/functions/v1/mcp --header "Authorization: Bearer ycs_…"`
   A callout under the tabs: "Your agent can't approve or post unless you allow it. When you connect, 'Allow approving posts' is off
   by default. Turn it on for that connection on the Agent & MCP page if you want your agent to approve for you."

5. **First things to ask your agent** (#start). Five example prompts in copyable chips: "Who am I connected as, and what's set up?",
   "What's waiting for my approval?", "Write 10 hooks for my next video about [topic].", "Make trial reel versions of my latest Drive
   video.", "Which of my posts did best in the last 30 days, and why?". Then a short "How a good agent starts" list: whoami →
   setup_status (and connect_guide for anything missing) → account_plan → read the brand (pulse, second brain, hooks, what works,
   references, styles) → read the rules for the job, or use a ready-made prompt.

6. **Connect your accounts through your agent** (#connections). Explain that the agent knows every service you can connect, whether
   it's connected, and the exact page and steps: ask "what do I still need to connect?" and it answers with links to your own app.
   A table: Service · What it's for · Can your agent do it? Rows:
   Google Drive (your files; also uploads to YouTube) · Your agent sends you the setup page; Google needs you in the browser once.
   YouTube channel · Uploads through the Drive script; stats sign-in through your agent's link.
   Instagram · Post reels, images and stories; read insights · Yes: your agent gives you a sign-in link.
   Facebook Page · Post videos and photos · Yes: sign-in link, then pick the Page in the app.
   LinkedIn, Pinterest and 500+ other apps · Read and draft · Yes: sign-in link.
   vidIQ · Trial reels, Instagram and TikTok insights, YouTube research · You finish a short sign-in in the browser.
   GoHighLevel · Posting to TikTok, LinkedIn, Threads, Google Business; texts; comment-keyword DMs · You paste a key in the app.
   Editing agent (Claude Code, Your Software Agent, your own) · Who edits your videos · Connect once in the app; your MCP agent can also take jobs itself.
   Voice (ElevenLabs), your own AI key, image AI · Optional · Keys are typed into the app, never into chat.
   Footnote: "Keys and passwords are never asked for in chat."

7. **Plans** (#plans). Three plan cards (Starter, Pro, Max) with what each includes; MCP is included on every plan, and your agent can
   do whatever your plan includes:
   - Starter: YouTube Studio (long-form edits, titles, one-click send to YouTube); thumbnail studio and engine; drop a video in Drive →
     edited short-form set; image tools (carousels, podcast clips, audiograms); approvals, smart calendar and posting; Agent & MCP.
   - Pro: everything in Starter, plus explainer videos, Supercomputers (faster, bigger renders), the 1 → 20 multiplier, the video
     editor and the motion library.
   - Max: everything in Pro, plus agency tools (sub accounts, white label, your own domain and login screens), community templates,
     brand playbook, collections, style lab and vidIQ tools.
   Under the cards: "Ask your agent 'what's my plan and usage?' (account_plan). It shows your plan, this month's use (agent jobs and
   minutes, posts, YouTube uploads) and the limits. If you ask for something above your plan, it tells you which plan includes it and
   links to your plan page." CTA button "See pricing" (link to the site's pricing page).

8. **Built-in limits and safety** (#safety). Short list with icons: Nothing posts without a person's approval. Sign in with OAuth 2.1
   and PKCE; access tokens last an hour and refresh for 30 days; disconnect any app any time on the Agent & MCP page. Tokens are
   stored hashed, never in plain text. Your agent only sees the workspace and brand you picked and acts with your role. Instagram
   allows 20 trial reels per account per day. Paid render jobs show their price and wait for your OK. No texts between 9 pm and 8 am.
   Agencies decide what their clients' agents may do.

9. **Tools reference** (#tools). Intro: "257 tools in 14 groups. Read-only tools are marked 'read'; tools that change something are
   marked 'changes'; tools that approve or publish need approving turned on." Then an accordion per group with the count and a
   one-line summary (do not list every tool name; give 4 to 6 examples in `code` style per group):
   Workspace (5): whoami, setup_status, list_connections, switch_brand. · Account (7): account_plan, connect_guide, app_links, team,
   invite_teammate. · Approvals (50): list_approvals, request_changes, approve_post, reel_version_sets, trial_reels, suggest_times. ·
   Calendar and posting (45): get_calendar, move_slot, produce_for_youtube, send_long_video_to_youtube, launch_kits. · Library (27):
   search_library, analytics_overview, what_works, youtube_channel_videos. · Create (27): content_ideas, add_idea, make_script,
   competitors. · Brand (22): brand_pulse, second_brain, writing_style, write_caption, comment_keywords. · Thumbnails (18):
   thumbnail_kit, thumbnail_build_prompts, thumbnail_self_check, rate_thumbnail. · Engine (16): start_agent_job, get_brief, toolkits,
   edit_plan. · Chat (13): chat_send, chat_thread, decide_job, next_job. · Styles (12): list_style_gallery, our_styles, reel_references.
   · Other apps (7): composio_connect, composio_check, composio_execute. · Skills (4): list_skills, add_skill. · Uploads (4):
   drive_upload_start, drive_upload_chunk, watch_drop_folder.
   A button: "See every tool with examples" linking to `https://app.yourcontentsystem.com/mcp-docs` (opens the full, always-current list).

10. **Resources and prompts** (#resources). Two columns. Resources (read-only context): `ycs://skills/mcp-guide` (read this first),
    `ycs://account/plan`, `ycs://account/connections`, `ycs://account/links`, `ycs://brand/pulse`, `ycs://brand/second-brain`,
    `ycs://brand/hooks`, `ycs://brand/what-works`, `ycs://references/{kind}`, `ycs://rules/{id}` (the exact rules our own agents follow:
    thumbnails, titles, short form, long form, hook-retain-reward, scripts…), `ycs://trial-sets/{id}`, `ycs://jobs/{id}`.
    Prompts (ready-made briefs filled with your brand's real data): make_short_form_edit, make_trial_reel_versions,
    make_youtube_thumbnails, write_hooks, write_script, plan_long_form_video, copy_a_style, make_carousel.

11. **The skill** (#skill). "Give your agent our skill. It teaches any agent how to use Your Content System well: where to start, which
    tools fit each job, the approval rule and the writing rules." Button "Download SKILL.md" linking to
    `https://app.yourcontentsystem.com/mcp-docs` (the download is there). Mention it's also served by the server as
    `ycs://skills/mcp-guide`.

12. **For developers** (#developers). Collapsible technical details: transport Streamable HTTP with JSON responses, protocol
    2025-06-18 (also 2025-03-26 and 2024-11-05); OAuth discovery at
    `https://auth.yourcontentsystem.com/functions/v1/mcp/.well-known/oauth-protected-resource` and
    `…/.well-known/oauth-authorization-server`; dynamic client registration (RFC 7591), PKCE S256 only, resource indicators (RFC 8707),
    token revocation (RFC 7009); scopes `mcp` and `approve`; list methods page with cursors; answers over 200 KB are cut. A copyable
    curl that shows the 401 + WWW-Authenticate challenge:
    `curl -i -X POST https://auth.yourcontentsystem.com/functions/v1/mcp -H 'content-type: application/json' -d '{}'`.

13. **FAQ** (#faq), accordion: Do I need an account? (Yes. Sign up, or ask your agency for an invite; your agent can invite teammates
    for you once you're in.) · Will my agent post without me? (No. Approving is off unless you turn it on for that connection.) ·
    Which AI apps work? (Any app that supports MCP: Claude, Claude Code, ChatGPT where custom connectors are available, Cursor, VS Code
    and more.) · Does it cost extra? (MCP is included on every plan; it can do what your plan includes.) · Can my agency's clients use
    it? (Yes, within what the agency allows.) · How do I disconnect? (Settings → Agent & MCP → Connected apps → Disconnect.) · Is my
    data safe? (Tokens are hashed, every call runs as you with your role, and your files stay in your own Google Drive.)

14. **Closing CTA.** "Connect your agent" button (#connect) and "Start your account" button (the site's sign-up page).

Do not invent features, numbers or customer quotes beyond what's written here. Keep the copy short; if a section runs long, cut words,
not facts.
