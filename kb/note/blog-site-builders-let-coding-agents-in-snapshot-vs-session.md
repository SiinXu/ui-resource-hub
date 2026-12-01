# Site builders now let your coding agent in: snapshot round-trip or live session

> On 30 November Wix published its guide to exporting a Wix Studio Two site as a standard React project, editing it with Claude, Codex, Cursor or any IDE and importing it back; the Japanese launch followed on 1 December. The same day Studio.Drop, from the Tokyo company behind Studio.Design, left beta with roles that limit what each member and their AI can touch, shared rules, reusable skills and an MCP connection for your own AI tools. Two ways to let an outside agent edit a visually built site, what each one replaces or locks, our take, a checklist and a prompt.

Blog post: <https://ui.incidental.site/blog/site-builders-let-coding-agents-in-snapshot-vs-session/>

For years the deal with visual site builders was simple: you designed on their canvas, and code stayed on their side of the wall. Two releases in the last day show that wall coming down in two quite different ways. On 30 November Wix published a step-by-step guide to **exporting a Wix Studio Two site as a standard React project**, editing it in Claude, Codex, Cursor or any IDE, previewing it locally and importing it back into the visual editor (Studio Two itself was announced on 2 November and is rolling out to Wix Partners first; the Japanese launch went out on 1 December). On 1 December **Studio.Drop**, a site platform from Studio Inc., the Tokyo company behind Studio.Design, left its closed beta, which it says had more than 2,200 users. The release adds per-member roles, shared rules, reusable skills and an MCP connection, so Claude Code, Cursor or another MCP client can edit a site under your account.

Both answer the same question: 
how does an agent you already use get to edit a site that people also design by hand?
 They answer it differently, and the difference decides what you can lose.

## Two models for letting an agent in

**Snapshot round-trip (Wix Studio Two).** You take a copy out, change it elsewhere and bring it back. The export is a workspace with a site package (pages, shared sections such as header and footer, menus and the theme) and, if the site has one, a code package exported as a standard Wix CLI app for custom React components and data sources. Two details matter for design quality. The workspace ships **instruction files for AI coding agents** and a **component catalog** that lists every component the site can use, and the site package only lets you change components, their props and the CSS properties each component allows, plus colours, fonts and text styles. A local lint applies the import’s rules before you import. The catch is how changes merge back: **they don’t**. The export is a one-time snapshot, and the import replaces pages, shared sections, menus and theme with the exported version. Pages missing from the export are deleted, and editor changes made after the export are gone. Wix softens this by saving a site revision before and after each import, and the import never publishes.

**Live session (Studio.Drop).** The agent works on the hosted site itself, inside a session. You register an endpoint, approve the connection in the browser, and the agent then acts with 
your
 member permissions on every project you can reach. When it starts editing, the project locks: other members, the built-in AI and publishing all wait. When it finishes, the work is stored as one save in the history, which you can roll back. The chat records the work with an “MCP” badge and the icon of the member who approved it. Around that session sit three controls:

- **Roles**: what a member can touch, item by item. That covers editing (nothing, some directories or the whole site), adding or deleting images, restoring history, editing from local AI tools, and publishing. The AI follows the same role, so a blog-only role means a blog-only agent. A directory-limited role cannot change styles or scripts at all.

- **Rules**: shared standing instructions, read in full before every request. Examples: tone, spelling, “buttons use the main colour only, add no new colours”, “never change the company page”. The editor can draft them from the current site’s palette, typefaces and tone, and connected MCP clients are told to read them before they edit. An explicit request in the chat still overrides a rule.

- **Skills**: task procedures, such as writing an announcement or a pre-publish check. They are read only when a request matches their “when to use” description, or when called by name. Calling a skill never widens a member’s permissions.

## Our take

**Neither model merges. That is honest, and it puts the work on you.** Git-style merging of visual edits and code edits is hard, and both products avoid it. Wix lets one copy win; Studio.Drop lets only one editor work at a time. Both are safer than a half-working merge. But they move the coordination problem to the team: someone has to decide 
who edits where, and when
. Wix says it plainly: agree on where edits happen in each phase, and write down which parts of a client site live in code and which in the editor.

**The component catalog is a design-system contract, and the best part of the Wix release.** The usual failure of a coding agent on a styled site is invention: a new button, a one-off colour, a spacing value nobody chose. A catalog of allowed components, a fixed set of editable props and a lint that runs before import narrow that down to choices the system already supports. If you run your own stack, copy the pattern: give the agent a list of components it may use and a check that fails the build when it reaches past them.

**Scope beats instructions.** Studio.Drop’s rules are useful, but a rule is a request the model can misread or a chat message can override. A role cannot be overridden that way. If an agent should only touch `/blog/` and never publish, give the account it acts through a role that says so. Remember too that one MCP connection reaches every project that member can access, now and later. An agency owner who connects their own account hands the agent every client site.

**Visual review still comes last.** Both releases stop short of publishing on purpose. Wix asks you to review the imported site in the editor before publishing; Studio.Drop puts its preview between every save and the live site. That pause is the whole point. Use it to check states, breakpoints (a Wix import cannot add or change breakpoints), both themes and pages the agent did not mean to touch.

## How to set it up

- **Pick the model per job.** Use the snapshot round-trip for a bounded code task, such as a custom component, a data source or an agency pipeline, run in one go while nobody edits in the editor. Use a live session for small, frequent content and layout edits where locking and per-save history fit better.

- **Write the ownership note first.** One short file in the project lists which pages, sections and components belong to code and which to the canvas, plus who holds the export at the moment.

- **Snapshot: export fresh, export to a new folder.** Export again before every round of code changes. Re-exporting into the same folder wipes your local edits, so use a new folder or commit first.

- **Snapshot: point the agent at the catalog and the lint.** Tell it to use only components from the catalog and only allowed props, put behaviour in the code package, and keep running the lint until it passes.

- **Snapshot: freeze the editor until import.** Any canvas edit made after export will be overwritten. Announce the freeze, then import, then compare the before and after revisions in Site History.

- **Session: give the agent a narrow role.** Connect through a member whose role covers only the directories it needs, with no publish and no image deletion. Keep owner accounts unconnected.

- **Session: put taste in rules and procedures in skills.** Tokens and “never” items go in rules (one accent, no new colours, no changes to legal pages). Repeatable jobs go in skills (new post, pre-publish check of links and alt text).

- **Both: review in the visual editor, then publish by hand.** Check light and dark, 390px and 1280px, keyboard focus and the pages the change could reach. Keep the revision ID so you can roll back.

## Checklist: letting a coding agent edit a visually built site

- Is it clear whether this job is a snapshot round-trip or a live session, and why?

- Does a written note say which parts live in code and which in the editor?

- Is the export fresh, and was it written to a new folder or committed first?

- Did the agent stay inside the component catalog and allowed props, and does the lint pass?

- Was nobody editing in the visual editor between export and import?

- Does the agent act through the narrowest role that works, with no publish right?

- Are tokens and no-go areas written as rules, and repeatable jobs as skills?

- Is there a revision or save to roll back to, and do you know which one?

- Did a person check states, breakpoints and both themes before publishing?

```
# Paste into your coding agent before it edits a site built in a visual editor
Before you change anything:
1. Read the instruction files and component catalog in this workspace
   (or the project's rules and skills if you are connected over MCP).
2. Use only components from the catalog and only their allowed props.
   Do not add colours, fonts or spacing values that are not tokens.
3. Tell me which pages, sections and components you will touch,
   and confirm nobody else is editing them right now.
While you work:
4. Put behaviour in the code package; keep page files declarative.
5. Run the project's lint and fix every error before you say "done".
When you finish:
6. Do not publish. List every changed page, the revision or save to roll
   back to, and screenshots at 390px and 1280px in light and dark.
```

Related on UI Hub: 
keep your design work portable
, 
design tools that take orders from agents
, 
lint agents onto your design system
 and 
insist on real code, undoable steps and a draft you publish
.

## References
- [How to export a Wix Studio Two site to React and import it back](https://www.wix.com/studio/blog/wix-studio-two-export-import-react) — Deborah Dagan Boucai · Wix Studio Blog
- [Wix Introduces Studio Two, a Truly Open, AI-Native Visual Editor for Professional Web Creation](https://www.wix.com/press-room/home/post/wix-introduces-studio-two-a-truly-open-ai-native-visual-editor-for-professional-web-creation) — Wix Press Room
- [Meet Wix Studio Two: The Open, AI-Native Editor](https://www.wix.com/blog/meet-wix-studio-two) — Gali Erez · Wix Blog
- [Wix Studio Two Japanese launch announcement (1 Dec 2026)](https://prtimes.jp/main/html/rd/p/000000079.000025208.html) — Wix.com Ltd. · PR TIMES
- [Studio.Drop official release (1 Dec 2026, Japanese)](https://drop.studio.design/ja/whats-new/261201-official-release) — Studio Inc. · Studio.Drop
- [Permissions (Japanese)](https://drop.studio.design/ja/product/permissions/) — Studio.Drop
- [Rules (Japanese)](https://drop.studio.design/ja/product/rules/) — Studio.Drop
- [Skills (Japanese)](https://drop.studio.design/ja/product/skill/) — Studio.Drop
- [Editing with your own AI over MCP (Japanese)](https://drop.studio.design/help/mcp) — Studio.Drop Help