# Component libraries now ship interface sounds: treat them like motion, earned, quiet and off by default

> The open-source React library beUI shipped its v2 release this weekend with 48 interface sounds synthesised live in Web Audio, a sound prop on buttons, menus, selects and sliders that is off by default, and one provider for app-wide volume and mute. When a copy-paste library makes sound a one-line prop, coding agents will start adding it too. Sound can make a control feel physical, or it can clash with a screen reader and annoy everyone in an open office. What Material, Apple and WCAG already say, our rules for which events earn a sound, a checklist and a prompt for your agent.

Blog post: <https://ui.incidental.site/blog/interface-sounds-off-by-default/>

This weekend the open-source React library **beUI** published a release it calls beUI v2, and the most unusual line in its notes is about sound. The library now ships 48 interface sounds (tap, press, type, select, toggle, open, close, success, error, notify and more), each synthesised live with the Web Audio API from a short recipe: a click of filtered noise for the contact, a body tuned to a material, and a little room. There are no audio files to download. Buttons, menus, selects, sliders and the new micro-interactions take a `sound` prop that is off by default, and a single `SoundProvider` sets one volume and one mute switch for everything underneath it. Saurabh, who builds beUI, announced the release on X on 26 November with 16 sounds; the release notes list 48.

The same release makes the library “agent-ready”: every page has a Markdown version, an `llms.txt` grouped by category, MCP tools for docs and setup, and WebMCP tools in the browser. Put those two facts together and you get the reason this matters beyond one library. Components install with the shadcn CLI, agents read the docs, and the sound prop is one word away. If your agent is asked to make a checkout “feel more tactile”, it now has a ready-made way to do it.

## What beUI got right

The defaults in this release are worth copying even if you never install it, because they match what platform guidelines have said for years:

- **Off by default.** A component makes no sound until a developer opts in, so adding the library does not change how an existing app behaves.

- **Only in answer to the user.** The docs say a sound plays only in response to the user’s own input, never on its own. Browsers enforce part of this anyway: Chrome creates an `AudioContext` in the “suspended” state until the page receives a user gesture, and you have to call `resume()` after it.

- **Never the only signal.** Each sound is paired with the visible change it marks. That is the same rule as WCAG’s sensory characteristics criterion, which says instructions should not rely on sound alone, and the same advice Josh Comeau gave when he released his `use-sound` hook: the site must stay fully usable with sound off, because deaf users and anyone on a muted device will never hear it.

- **One mute, remembered.** A provider with `enabled` and `volume` gives the app one place to honour a user’s choice. Comeau adds the part people forget: put the mute control early in the tab order and make the setting stick, because sound effects can talk over a screen reader’s narration.

- **Synthesised, not sampled.** Generating sounds in code means nothing to download, slight random pitch so repeated taps do not sound stamped, and a volume that can be scaled per sound. The trade-off is design control: a recorded sample is easier for a sound designer to sign off than a recipe.

## Our take: sound needs a budget, like motion

We have argued for years that motion should be earned, short and switchable. Sound deserves stricter treatment, because it leaves the screen. Motion bothers the person looking at the device; a sound reaches the next desk, the person on a call and a screen reader user’s ears at the same moment their software is speaking. Material Design’s sound guidelines make the same point in their own words: silence works like negative space, decorative sound should be rare, and sound is usually wrong for interfaces that need discretion, for people who asked not to be interrupted and for actions people repeat often.

That last point is the one most demos get backwards. A sound on every keystroke or every tab switch is satisfying for the first minute and tiring by the hundredth. The events that earn a sound are the opposite: infrequent, meaningful and easy to miss on screen. A message arriving while the person looks elsewhere, a long upload finishing, a payment that failed. Apple’s guidelines add the platform expectation: on a device switched to silent, people expect non-essential sounds such as keyboard clicks and sound effects to stop, and the system volume always governs the final output. On the web you cannot read the silent switch, so your own mute control and a quiet default level have to do that job.

## Which events earn a sound

- **Yes, by default when sound is on:** completion of something the user waited for (upload, export, payment), an incoming message or alert when the tab may not be in view, and an error that blocks progress.

- **Maybe, behind the user’s own setting:** confirmations of deliberate actions such as send, save or delete, and celebratory “hero” moments that happen rarely, like finishing onboarding.

- **No:** hover, focus, scrolling, typing, tab and menu navigation, every toggle in a settings page, and anything that fires several times a second. Material’s rule of thumb is that frequent sounds must be simple and understated; ours is to leave them out unless the product is a game, a music tool or a learning app where sound is the point.

- **Never:** sound on page load, sound in place of a visible state, and anything longer than a moment. Audio that starts automatically and lasts more than three seconds needs a pause or volume control under WCAG 1.4.2; interface sounds should be far shorter than that.

## How to add sound without regretting it

Start with a sound map in the design system, not with components. List the five or six events above, give each one a single sound and a level, and make every sound in the set feel related: one material, one room, two or three pitches. Then wire it through one provider so the mute and volume really cover everything, including third-party components. Store the user’s choice, expose it in settings and next to the feature that uses sound most, and test with a screen reader running and with the device volume low.

## Checklist: interface sound

- Is sound off by default, with a clear, keyboard-reachable control to turn it on or off, and is the choice remembered?

- Does every sound follow a user action or an event the user asked to be told about, and never play on page load?

- Does each sounded event also have a visible change (state, text, icon), so the product works fully with sound off?

- Is the set limited to a few events that are infrequent and meaningful, with nothing on hover, focus, scroll or typing?

- Are all sounds short, at a quiet default volume, and consistent in material and pitch?

- Does one provider or setting control every sound, including those in third-party components?

- Is the `AudioContext` created or resumed only after a user gesture, with no console errors when audio is blocked?

- Did you test with a screen reader running, on a muted device and with reduced motion on, and does nothing break?

```
# Paste into a coding agent before it adds sounds to a UI
Add interface sound to this app only under these rules:
1. Off by default. Add one provider (enabled, volume 0–1) at the app root,
   a "Sounds" toggle in settings, and persist the choice in localStorage.
2. Allowed events only: [upload/export done, incoming message when tab is
   hidden, blocking error, payment result]. No sound on hover, focus,
   scroll, typing, navigation or page load.
3. Every sounded event must already have a visible state change. If it
   does not, add the visible change first and tell me.
4. Create or resume the AudioContext only after a user gesture; fail
   silently if audio is blocked.
5. Keep each sound under 300 ms at a default volume of 0.4, all from one
   family (same material, two or three pitches).
6. Report: a table of event → sound → component → how it is shown visually.
```

UI Hub related reading: 
motion that feels right
, 
press and pinch gestures with fallbacks
, 
accessibility in AI-generated UI
, and 
the best animated React component libraries
.

## References
- [What’s new in beUI (changelog, beUI v2)](https://beui.dev/changelog) — beUI
- [Sound Kit: useSound and SoundProvider](https://beui.dev/sounds/sound-kit) — beUI
- [beUI Sounds](https://beui.dev/sounds) — beUI
- [“beUI v2 is live”](https://x.com/saurra3h/status/2125966859715448889) — Saurabh (@saurra3h) · X
- [Applying sound to UI](https://m2.material.io/design/sound/applying-sound-to-ui.html) — Material Design (M2) · Google
- [About sound](https://m2.material.io/design/sound/about-sound.html) — Material Design (M2) · Google
- [Playing audio](https://developer.apple.com/design/human-interface-guidelines/playing-audio) — Apple Human Interface Guidelines
- [Understanding SC 1.4.2: Audio Control](https://www.w3.org/WAI/WCAG22/Understanding/audio-control.html) — W3C WAI
- [Understanding SC 1.3.3: Sensory Characteristics](https://www.w3.org/WAI/WCAG22/Understanding/sensory-characteristics.html) — W3C WAI
- [Autoplay policy in Chrome](https://developer.chrome.com/blog/autoplay) — Chrome for Developers
- [Web Audio API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Audio_API) — MDN Web Docs
- [Announcing “use-sound”, a React Hook for Sound Effects](https://www.joshwcomeau.com/react/announcing-use-sound-react-hook/) — Josh W. Comeau