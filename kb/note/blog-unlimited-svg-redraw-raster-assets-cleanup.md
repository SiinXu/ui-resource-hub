# Baidu’s Unlimited SVG redraws images as layered SVG: the cleanup pass before it ships in your UI

> On 1 December Baidu’s ERNIE team open-sourced Unlimited SVG under the MIT licence: a small model (about 0.5B active parameters) that redraws a screenshot, diagram or illustration as SVG code with named layers, and within a day there were local launchers and Apple Silicon ports. We compared what a classic tracer and a redraw actually return, then wrote the cleanup pass an AI-redrawn SVG needs before it belongs in an interface: background, viewBox, colour tokens, ids, text and accessibility. Our take, a checklist and a prompt.

Blog post: <https://ui.incidental.site/blog/unlimited-svg-redraw-raster-assets-cleanup/>

On 1 December the ERNIE multimodal team at Baidu open-sourced **Unlimited SVG** under the MIT licence. You give it a picture, such as a screenshot, a chart, a floor plan, an illustration or a photo, and it writes SVG code that redraws it. The model is built on DeepSeek-OCR. Its encoder squeezes a 2048 × 2048 image into 1,024 vision tokens, and a mixture-of-experts decoder activates only about 0.5B parameters per token, so it can keep writing past 10,000 tokens of SVG at interactive speed. Weights are on Hugging Face and GitHub (about 1,800 stars by 2 December), with a demo Space. Within a day the community had shipped a one-click local launcher that its author says needs around 8 GB of VRAM on NVIDIA cards, and quantised MLX ports for Apple Silicon.

We covered prompt-to-SVG generators in October. This release matters for a different job: 
turning raster assets you already have into vectors you can actually design with.
 The interesting word in Baidu’s pitch is not “vector” but “redraw”.

## Trace versus redraw: what actually comes back

Classic tracers such as VTracer or Potrace group pixels by colour and fit curves around each group. To see what that means for UI assets, we ran VTracer 1.0 with default settings on a 1024 × 768 interface card we drew ourselves: a title, a line chart and two buttons. The result was **98 anonymous paths in 80 different fill colours**, because every anti-aliased edge became a colour of its own. The file was 35 KB with no `viewBox`, and the button labels came back as shapes. It looks right, but there is nothing to style, theme or animate.

Unlimited SVG writes the file a person would write. The example result that ships with Baidu’s demo Space is **1.4 KB**: a `viewBox`, a clip path for the round frame, and nine groups named `background`, `sky`, `sun`, `mountains`, `snowcap`, `foreground-ridge` and so on. The input is a different and simpler image, so this is not a benchmark. The point is the 
shape
 of the file. Named groups are things you can select with CSS, recolour with a token or animate on their own.

The details still matter:

- **Input.** Every image is padded onto a grey 2048 × 2048 canvas, and transparent pixels are flattened onto white first.

- **Temperature.** The README suggests 0–0.3 for diagrams, charts and anything with exact geometry, and 0.5–0.8 for photos.

- **Coordinates.** Both the bundled sample and an independent test by i10X came back in a 1024-unit space, half the input canvas.

- **Text.** In that test, floor-plan labels came back as real, editable `<text>`, but a badge wordmark came back as outlines with a wrong accessible label.

- **Names.** The model names its own layers, and not always sensibly: one group in the test was called “diagonal-countermeasure”.

We tried to run our own card through the public demo Space on 2 December, but it refused anonymous runs because the requested GPU time was above the free ZeroGPU limit. Plan on running it locally if you depend on it.

## Our take

**The best use in interface work is migrating legacy assets.** Every product has PNG diagrams in old docs, illustrations whose source files are gone and icons exported years ago at one size. A redraw with named layers turns those into assets that follow your theme. That is a real gain, and a small local model makes it cheap enough to run on a whole folder.

**Do not use it where a vector already exists, or where a system governs the drawing.** If you have the official logo SVG, use it, because a redraw is an approximation of brand geometry. Icons in a set share a grid, stroke width and corner radius. A model redrawing one PNG will not hold those rules, so pick a matching icon from your set instead. Photos become heavy files that look like posterised paintings.

**“Editable” is not “ready for your system”.** The sample shows the pattern. Colours are hard-coded hex, a white background shape sits under everything, the width and height are fixed, and an id like `round-scene` will collide when the same SVG is inlined twice on one page. None of this is a bug. It is the gap between a faithful picture and a component, and closing it is a design-system task.

**Local is good for client work, with two caveats.** Assets never leave your machine, which matters for unreleased products. But the official path loads the model with `trust_remote_code`, which runs the vendor’s code, so use a container or a sandboxed machine. The MIT licence also covers the model, not your input. Redrawing someone else’s illustration does not make it yours.

## How to run the cleanup pass

- **Prepare the input.** Crop tightly to the asset and keep it close to square so less of the canvas is grey padding. Put it on a flat background, and remember that transparency turns white.

- **Pick the temperature.** Use 0 for icons, diagrams, charts and UI. Raise it only for photos, and run the same file twice to see how stable the result is.

- **Delete what is not the asset.** Remove the background shape and any bands from the padding. Check the edges at high zoom for leftover slivers.

- **Fix the frame.** Keep the `viewBox` and drop the fixed `width` and `height` so CSS sizes the graphic. If coordinates must match the original, scale them back from the 1024-unit space. If you run SVGO, do not enable `removeViewBox`.

- **Map colours to tokens.** Merge near-duplicate colours, then replace hex values with `currentColor` or CSS variables such as `var(--accent)`. Check the result in light and dark themes.

- **Rename and prefix ids.** Give groups names that describe what they are. Use SVGO’s `prefixIds` or a build step so two copies on one page never share a clip path or gradient id.

- **Move words out of the drawing.** Interface text belongs in HTML, where it can be translated, read and resized. Delete outlined labels and set them as real text. If `<text>` came back, check the wording and font.

- **Set accessibility yourself.** Mark decorative graphics `aria-hidden="true"`. Give meaningful ones `role="img"` and a `<title>` that you write, not the label the model guessed.

- **Compare visually.** Put the cleaned SVG next to the original at 1× and 2×, at 390px and 1280px, in both themes. Commit the source PNG next to the SVG so the next redraw starts from the same input.

## Checklist: an AI-redrawn SVG ready for an interface

- Is this a legacy asset with no vector source, rather than a logo or an icon from a set?

- Was the input cropped, near square and on a flat background, at temperature 0 for UI work?

- Are the background shape and padding bands gone?

- Does the file keep its `viewBox`, with no fixed width or height?

- Are colours merged and mapped to tokens or `currentColor`, and checked in both themes?

- Are group names meaningful and ids prefixed, so nothing collides when inlined?

- Is interface text real HTML text rather than outlines?

- Is it either `aria-hidden` or labelled with a `<title>` you wrote?

- Was the model run in a sandbox, and do you have the rights to the input image?

```
# Paste into your coding agent with an AI-redrawn SVG
Clean this SVG so it can ship in our UI. Do not change the drawing.
1. Remove any full-canvas background shape and padding bands.
2. Keep the viewBox; remove fixed width and height.
3. Merge colours that differ by less than 3% and map each one to
   an existing token (var(--…)) or currentColor. List any colour
   that has no token instead of inventing one.
4. Rename groups to describe what they draw, and prefix every id
   with "{asset-name}-" so inlined copies cannot collide.
5. Delete text that was drawn as outlines; tell me the words so
   I can set them in HTML.
6. Add aria-hidden="true" unless I say the graphic carries meaning.
When you finish: show the before and after at 1x and 2x in light
and dark, and report the file size before and after.
```

Related on UI Hub: 
AI vectors for UI and the checks before an SVG ships
, 
agent-drawn vectors with real strokes
, 
design tokens for agents
 and 
dark mode done right
.

## References
- [Unlimited SVG Works: Trace On (project page)](https://unlimited-svg.github.io/) — Baidu ERNIE Multimodal Team
- [baidu/Unlimited-SVG](https://github.com/baidu/Unlimited-SVG) — Baidu · GitHub
- [baidu/Unlimited-SVG model card](https://huggingface.co/baidu/Unlimited-SVG) — Baidu · Hugging Face
- [Unlimited SVG Studio (demo Space)](https://huggingface.co/spaces/baidu/Unlimited-SVG) — Baidu · Hugging Face Spaces
- [Introducing Unlimited SVG (1 Dec 2026)](https://x.com/BaiduResearch/status/2127642642498666781) — Baidu Research · X
- [Baidu opens image-to-vector model built on DeepSeek-OCR](https://technode.com/2026/12/02/baidu-opens-image-to-vector-model-built-on-deepseek-ocr/) — TechNode
- [Baidu Unlimited SVG tested: image to SVG](https://i10x.ai/news/baidu-ernie-unlimited-svg-open-source-image-to-svg-model-tested) — i10X News
- [Unlimited SVG local 1-click launcher](https://x.com/cocktailpeanut/status/2127900287406837788) — cocktail peanut · X
- [mlx-unlimited-svg](https://github.com/vanch007/mlx-unlimited-svg) — vanch007 · GitHub
- [VTracer](https://github.com/visioncortex/vtracer) — visioncortex · GitHub
- [removeViewBox](https://svgo.dev/docs/plugins/removeViewBox/) — SVGO docs
- [prefixIds](https://svgo.dev/docs/plugins/prefixIds/) — SVGO docs
- [<title> (SVG element)](https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Element/title) — MDN Web Docs