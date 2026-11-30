# Design changes now preview inside the chat: insist on real code, undoable steps and a draft you publish

> On 30 November two very different products shipped the same idea. The Slint AI Plugin opens a live, interactive preview of a real Slint UI inside ChatGPT, Claude and GitHub Copilot, reuses your components and ends in a pull request. GoodBarber’s MCP v2 lets Claude or ChatGPT change an app’s colours, fonts, layouts and menu, shows the real app in a panel next to the chat, records every change as a step you can undo and keeps design changes in draft until you press Publish. What a preview in the chat changes about design review, the four properties to insist on, two techniques worth stealing (ask for a tuning control, ask to see the PR), a checklist and a prompt.

Blog post: <https://ui.incidental.site/blog/chat-previews-real-code-undo-publish/>

Two launches on 30 November came from opposite ends of the market and landed on the same idea. **Slint**, the Rust-based toolkit for native and embedded user interfaces, released the first version of its **Slint AI Plugin** for ChatGPT, Claude and GitHub Copilot. In supported chats, a prompt opens a live, interactive preview of a real Slint UI, where you can try the controls, switch between light and dark themes and pin feedback to the part you want changed. The plugin reads your whole project, reuses your components instead of inventing new ones, edits the existing files and can open a pull request when you are done. On the same day **GoodBarber**, a no-code app builder, opened version 2 of its MCP server: Claude or ChatGPT can now change an app’s colours, fonts, page layouts, logo, icons, texts and menu, and show the result in a panel next to the conversation.

One is a developer toolkit that ends in a pull request; the other is a back office for people who never see code. Both decided that a design change asked for in words should be 
seen and handled
 in the same place it was asked for, not described back in a paragraph. That is a small product decision with a large effect on how design gets reviewed, and it is worth getting the details right before every tool you use starts doing it.

## What both releases get right

Read the two announcements side by side and the same four properties keep showing up. They are the ones we would insist on from any tool that edits a design from a chat.

- **It is the real thing, not a mockup.** GoodBarber says it plainly: the preview is your app with the change applied, browsable at phone or tablet size. Slint’s preview is real Slint code rendered from your project, with your components. A preview that is only a lookalike invites approval of something that will not ship.

- **Every change is a step you can take back.** GoodBarber records each change the assistant makes as a step that can be undone and redone, so “actually, put it back the way it was” costs one sentence. This is Nielsen’s third usability heuristic, user control and freedom, applied to the agent itself: people change their minds, and an easy way out is what makes them willing to explore.

- **Nothing goes live until a person publishes.** GoodBarber’s design changes stay in draft until you press Publish in the back office, and the rare change that cannot be undone waits for an explicit confirmation. Slint’s equivalent is the pull request: the preview is where you look, the PR is where it becomes real.

- **The assistant asks before it guesses.** GoodBarber’s example has the assistant ask which page was meant, and whether a change applies to one page or all of them, before touching anything. Scope is the question that turns a small fix into a site-wide regression.

Both also show restraint in what they expose. GoodBarber cut its server from 166 tools to 34, and an assistant now loads at most 25 that fit the app; on the company’s own test set of 268 requests, assistants succeeded as often with the short list as with the long one. Slint’s skill tells the assistant to take screenshots and check the rendering before calling the work done, and lets it inspect the running UI through its accessibility tree.

## Our take: the preview is the review

For a year, “design by prompt” has meant typing a change, waiting, then opening a browser tab to find out what the agent actually did. The gap between the request and the evidence is where bad changes slip through: nobody re-checks the dark theme, the tablet width or the third page that shares the same header. Moving the preview into the chat closes that gap, but only if the preview is honest. A preview in a chat is still a small sandboxed window. It is not your users’ devices, it may not show every state, and the chat scroll-back is not a version history. So treat the in-chat preview as the first review, not the last one, and make the tool prove the four properties above every time.

The deeper shift is who can review. When the change renders next to the request, a product manager, a marketer or a client can judge it without setting up a dev environment. That is good news for design quality only if “looks right in the panel” is followed by the same checks you would run on any change: states, sizes, themes, contrast, and the pages you did not look at.

## Two techniques worth stealing

**Ask for a knob instead of guessing a number.** The most useful line in Slint’s post is a story about their own upcoming visual editor. The team felt an element tree had too much padding and too few rows on screen. Instead of trading values back and forth between designer and developer, they used the plugin to add a temporary slider so the designer could dial in the spacing that felt right; Slint says this took under ten minutes instead of what could have been an hour. Subjective values such as spacing, radius, blur and the speed of a transition are exactly where prompt ping-pong wastes the most time. Ask the agent to build a throwaway control bound to the token, set the value by eye, then have the agent write the chosen value into your tokens and remove the control.

**Ask to see the pull request, not read it.** Slint suggests giving the plugin a link to a pull request that changes the UI and asking it to show what the PR does, and asking for several ideas rendered next to each other. Both work anywhere you have a live preview: a diff of styles is hard to judge, while the before and after on screen is not.

## How to set this up in your own workflow

You do not need either product to work this way. The MCP Apps extension to the Model Context Protocol standardises the plumbing: a tool declares an interactive HTML view, and hosts such as Claude, Claude Desktop, VS Code GitHub Copilot, Microsoft 365 Copilot and Goose render it in a sandboxed iframe inside the conversation, with the view able to call tools back. If your agent cannot render in the chat, a preview URL per change works too; GoodBarber falls back to a link in clients without a display, such as Claude Code. What matters is the contract, not the panel: real components, one step per change, a draft that only a person publishes, and questions about scope before edits.

## Checklist: design changes from a chat

- Is the preview rendered from your real code or app, with your components and real content, not a lookalike?

- Can you switch the preview between light and dark themes and between phone, tablet and desktop widths?

- Is every change recorded as a named step that can be undone and redone, separately from the chat scroll-back?

- Do design changes stay in a draft or a pull request until a person publishes or merges them?

- Does anything irreversible (deleting a page, renaming a route, sending to users) wait for an explicit confirmation?

- Does the agent ask whether a change applies to one page, one component or the whole system before it edits?

- For subjective values, did you set them with a temporary control and then commit them as tokens, with the control removed?

- Before publishing, did someone check the states, pages and sizes the preview did not show?

```
# Paste into your coding agent before design changes by chat
For every visual change I ask for in this chat:
1. Ask first if the scope is unclear: this component, this page, or
   every page that uses it?
2. Edit our existing components and tokens; do not create new ones
   unless I agree.
3. Show the result rendered from the real app (preview panel or URL),
   in light and dark, at 390px and 1280px.
4. Record each change as one small commit or step with a one-line
   description, so I can say "undo the last one".
5. Never publish, deploy or merge. Leave changes in a draft or PR.
   Ask before anything that cannot be undone.
6. If I am unsure about a value (spacing, radius, duration), add a
   temporary slider bound to that token, let me set it, then write
   the value into the tokens and remove the slider.
```

UI Hub related reading: 
annotate, don’t describe
, 
designing on running code
, 
parallel design directions
, and 
a theme contract for agents that restyle apps
.

## References
- [Slint’s New AI Plugin](https://slint.dev/blog/slint-ai-plugin) — Slint Developers · Slint Blog
- [AI Coding Assistants](https://docs.slint.dev/latest/docs/slint/guide/tooling/ai-coding-assistants/) — Slint Docs
- [slint-ui/ai-plugins](https://github.com/slint-ui/ai-plugins) — Slint · GitHub
- [GoodBarber MCP v2: change your app’s design by conversation](https://www.goodbarber.com/blog/goodbarber-mcp-v2-change-your-app-s-design-by-conversation-a1688/) — Dumè Siacci · GoodBarber Blog
- [MCP Apps](https://modelcontextprotocol.io/extensions/apps/overview) — Model Context Protocol
- [Build an MCP App](https://modelcontextprotocol.io/extensions/apps/build) — Model Context Protocol
- [User Control and Freedom (Usability Heuristic #3)](https://www.nngroup.com/articles/user-control-and-freedom/) — Maria Rosala · Nielsen Norman Group
- [10 Usability Heuristics for User Interface Design](https://www.nngroup.com/articles/ten-usability-heuristics/) — Jakob Nielsen · Nielsen Norman Group