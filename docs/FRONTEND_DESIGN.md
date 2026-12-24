# ChaosTwin: Frontend Design Document

Assumption: your message was cut off at "generate frontend design foc". I treated it as "frontend design doc". If you meant a "focus" or "flow" doc, sections 6 and 7 (screens and flows) cover that.

## 1. Design concept

**"Chaos to Order."** One visual story: reality is warm and noisy (amber), the digital twin is cool and precise (cyan). Every screen reinforces this split. The product feels like a calm control room that has just tamed a messy street.

Style keywords: dark first, instrument panel, data forward, quiet glass panels, sharp type, restrained motion, one big 3D moment.

Why this style: it differentiates from the generic purple gradient AI look, suits a data heavy product, and makes the Reality vs Twin idea understandable without reading.

## 2. Colour system

Dark theme is default. Light theme is supported. All values are tokens (CSS variables); components never use raw hex.

### 2.1 Dark tokens

| Token | Hex | Use |
|---|---|---|
| `bg0` | `#0A0D12` | Page background |
| `bg1` | `#10151D` | Sections, nav |
| `bg2` | `#171E29` | Panels, cards |
| `bg3` | `#1F2837` | Raised, hover, inputs |
| `line` | `#2A3446` | Decorative borders (not for text) |
| `text-hi` | `#EAF0F8` | Headings, key numbers |
| `text-mid` | `#A9B5C6` | Body |
| `text-lo` | `#7A889D` | Captions, non essential labels |
| `reality` | `#FFA73B` | Real video, observed data |
| `twin` | `#35D6E6` | Simulation, digital twin, focus ring, primary action |
| `alert` | `#FF6A3D` | Warnings, congestion, errors |
| `agent` | `#A99BFF` | AI generated content (Muse Spark) |
| `baseline` | `#8FA3BF` | "Before" or baseline series (7.6:1 on bg0) |
| `good` | `#4ADE80` | Improvement deltas (also show an arrow icon) |

### 2.2 Vehicle class colours (Okabe-Ito, colour blind safe)

| Class | Hex | Shape/icon cue |
|---|---|---|
| Car | `#56B4E9` | Rounded rectangle |
| Motorcycle | `#F0E442` | Small diamond |
| Auto rickshaw | `#CC79A7` | Triangle |
| Bus | `#009E73` | Long rectangle |
| Truck | `#E69F00` | Long rectangle with notch |

Always pair colour with the shape cue and a text label in legends.

### 2.3 Light theme tokens

| Token | Hex | Notes |
|---|---|---|
| `paper` | `#F6F4EE` | Background |
| `ink` | `#12161D` | Headings |
| `mid` | `#4A5568` | Body, 6.8:1 on paper |
| `baseline` | `#5B6B82` | 4.9:1 on paper |
| `twin` | `#007C8A` | 4.5:1 on paper, fine for text |
| `reality-ink` | `#9A5200` | Amber for text, 5.3:1 on paper |
| `reality` | `#B45F00` | Fills and large text only, 4.2:1 |
| `alert` | `#C2410C` | 4.7:1 on paper |

### 2.4 Verified contrast (WCAG, computed)

Dark: `text-hi`, `text-mid`, `reality`, `twin`, `baseline` (7.6:1) all pass AA on `bg0` to `bg2`. Known weak spot: `text-lo` on `bg3` is about 4.1:1, which is under 4.5, so use `text-lo` only on `bg0` to `bg2` and never for essential text. Truck steel `#B8C0CC` is 10.6:1 on `bg0`.

Light: `reality` as text fails (4.2:1). Use `reality-ink`.

### 2.5 Data colour scales

- Heatmaps (congestion over time): sequential cividis style ramp (colour blind safe). The darkest steps are low contrast on `bg0` (about 2.4:1 at the 25 percent step), so start the ramp lighter or give cells a 1 px `line` border.
- Before vs after: `baseline` for before, `twin` for after. Improvement deltas use `good` with an up or down arrow.
- Do not use red and green as the only difference anywhere.

## 3. Typography

| Role | Font | Weights | Notes |
|---|---|---|---|
| Display (hero, section titles) | Bricolage Grotesque | 600 to 800 | Variable font with optical size, weight, width axes. Slightly condensed at large sizes for a bold poster feel |
| UI and body | Geist | 400, 500, 600 | Clean, neutral, good small sizes |
| Numbers, timestamps, code | Geist Mono | 400, 500 | Use `tabular-nums` for all metrics |
| Kannada (optional, P2) | Noto Sans Kannada | 400, 600 | Not verified in this research. Test rendering before promising a Kannada toggle |

Load all through `next/font` (self hosted, no layout shift). Fallback stack: `system-ui, sans-serif`.

Type scale (desktop / mobile, rem): display 4.5 / 2.75, h1 3 / 2.1, h2 2 / 1.5, h3 1.375 / 1.2, body 1 / 1, small 0.875, micro 0.75 (minimum). Line height 1.1 for display, 1.5 for body. Max line length 68 characters.

## 4. Spacing, shape, depth

- 4 px base grid. Spacing scale: 4, 8, 12, 16, 24, 32, 48, 64, 96.
- Radius: 6 (inputs), 12 (panels), 20 (hero cards). Buttons 8.
- Panels: `bg2` with 1 px `line` border, no heavy shadows. Glass blur only on the floating nav and the hero overlay (one or two blurred layers maximum, for performance).
- Glow: the twin cyan gets a soft 24 px glow only on key focus elements (active tab, primary button, playhead).
- Layout: 12 column grid, max width 1280 px, 16 px mobile gutter. Desktop dashboard uses a left rail (clips) and a main canvas.

## 5. Components

- **Primary button:** `twin` fill, `bg0` text, 8 px radius, glow on hover. Secondary: `bg3` fill with `line` border.
- **Segmented control:** used for Reality / Twin / Split and Before / After.
- **Stat tile:** big mono number, small label, delta chip with arrow. Count up animation once on enter.
- **Class chip:** class colour dot plus shape glyph plus label; toggles overlay visibility.
- **Timeline scrubber:** shared across video, twin and charts; keyboard arrows step 1 s, shift plus arrow steps 10 s.
- **Plan card:** label, source badge (Baseline, Webster, AI in `agent` violet), metrics, "Apply to twin" button.
- **AI panel:** `agent` accent bar, short explanation, cautions list, "Numbers from SUMO, text from Muse Spark" footnote.
- **Under the hood drawer:** models used, frames billed, tokens, cost, quality stats (saturated frame percent).
- **States:** skeleton loaders, empty state with a sample clip button, error with retry.

## 6. Screens

1. **Landing:** sticky floating nav, 3D hero (section 8), three step explainer (Capture, Twin, Optimise), sample clip carousel, "Powered by Meta SAM 3.1 and Muse Spark" strip, footer with GitHub and docs.
2. **Demo workspace** (`/demo/[clip]`):
   - Left rail: clip list and class toggles.
   - Center: view switch (Reality, Twin, Split). Reality shows video with overlay; Twin shows 2D top view replay; Split shows both synced with a draggable divider.
   - Right rail: live stats (counts per class, flow, queue) following the playhead.
   - Bottom: shared timeline and a small flow chart.
3. **Optimise** (`/demo/[clip]/plans`): plan cards, Before vs After comparison (side by side twins plus a metrics table), AI explanation panel.
4. **Calibration report:** table of observed vs simulated per approach with error percent, and a short honest limits list.
5. **Upload (P1):** drag and drop, progress stepper (Ingest, Detect, Analyse, Simulate, Plan), cost estimate before running, retry on failure.
6. **About and limits:** how it works, known limitations, privacy.

## 7. Key flows

- **Judge flow (30 seconds):** land, watch hero, click "Try a sample", see Split view, press "Optimise", see the delay drop.
- **Engineer flow:** upload, review detections, click-fix a missed vehicle, run, compare plans, export report.
- Every flow has a visible "skip to result" so a judge is never blocked by a long step.

## 8. 3D hero spec

### 8.1 Concept
Top-down, slightly tilted (about 55 degrees) view of a four way junction at dusk. Instanced low poly vehicles move chaotically in amber. A cyan scan line sweeps across the junction; vehicles it passes turn into thin cyan wireframe twins, snap to lanes and begin flowing in order. Signal heads cycle. A small counter shows "Average delay" dropping. Headline sits left, scene fills the right on desktop and the background on mobile.

### 8.2 Scroll timeline (single `progress` 0 to 1, pinned for about 300 vh)

| Progress | Phase | Visual | Copy |
|---|---|---|---|
| 0.00 to 0.30 | Chaos | Dense amber vehicles, wrong lanes, jittery steering, horn pulse rings on near misses, camera slow orbit | "This is a real junction." |
| 0.30 to 0.55 | Scan | Cyan scan plane sweeps left to right; vehicles behind it become wireframe twins, bounding boxes flash with class glyphs, counters tick up | "ChaosTwin sees every vehicle." |
| 0.55 to 0.80 | Twin | All cyan, grid appears, lanes drawn, flows become orderly platoons, signal heads show phases | "Then it builds a living twin." |
| 0.80 to 1.00 | Order | Camera eases to a high angle, queue lengths shrink, delay counter drops, plan chip appears in `agent` violet | "And finds a better signal plan." then CTA button |

Unscrolled idle (before the user scrolls): the chaos loop plays gently with a slow camera drift so the page feels alive.

### 8.3 Scene construction
- Ground: dark plane `bg0` with painted road in `bg2`, faint lane markings in `line`, crosswalk stripes. Subtle fog from `bg0` to hide edges.
- Vehicles: 5 `InstancedMesh` (one per class), simple boxes with small variations (bus long, motorcycle thin, auto three-wheel proxy as a box with a small cab). About 120 instances per class on desktop (600 total), about 40 on mobile.
- Motion: each instance follows a path with a per-instance noise offset. Chaos phase adds lateral jitter and random lane drift; order phase lerps lateral offset to lane centres and speed to platoon speed. Positions computed in `useFrame` into a reused matrix, with `needsUpdate` on the instance matrix.
- Material swap: two materials per class (solid amber tinted, cyan wireframe or fresnel edge); blend through a uniform driven by the scan plane position so the change follows the sweep exactly.
- Lighting: one low intensity ambient, one directional rim light in `twin` colour, streetlight point lights faked with emissive sprites (no real shadows).
- Post: subtle bloom on cyan only, desktop only. Optional vignette.
- Signal heads: four small emissive boxes cycling red, amber and green on a fixed schedule matching the AI plan.

### 8.4 Implementation notes
- `@react-three/fiber` v9 `Canvas` with `frameloop="demand"`; call `invalidate()` in the scroll handler and a lightweight 30 fps timer while idle animation plays.
- GSAP ScrollTrigger pins the section and writes `progress` into a mutable ref; Lenis smooths scrolling. No React state updates per frame.
- Load the canvas client only (`dynamic` with `ssr: false`) and lazy load after the hero text paints.
- Reuse geometries and materials; dispose on unmount; cap `dpr` at 1.75.
- Fallback tiers: (1) full scene, (2) mobile reduced instances without bloom, (3) poster image plus CSS animation when WebGL is unavailable, battery saver, or `prefers-reduced-motion`.
- Pause rendering when the canvas is off screen (IntersectionObserver) and when the tab is hidden.

### 8.5 Performance budget
60 fps on a mid laptop, 30 fps on a mid phone, under 150 draw calls, under 200 KB of 3D specific JS beyond libraries, hero poster under 120 KB (WebP). Check with `r3f-perf` in development.

## 9. Motion principles

- Purposeful: motion explains a state change (scan equals detection, colour shift equals reality to twin).
- Durations: micro 120 to 180 ms, panels 240 to 320 ms, hero scroll tied to scroll.
- Easing: ease out for entrances, ease in out for camera moves.
- Reduced motion: replace sweeps with cross fades, stop the orbit, keep counters static.
- Number changes use count up once, never loops.

## 10. UX principles

- Show the answer first: the delay drop is visible within one screen of the workspace.
- Honesty by design: calibration error, saturated frame percent and limits are visible, not hidden.
- Never block the demo: precomputed clips always work offline from live APIs.
- Plain language labels ("Average wait per vehicle", not "mean delay") with technical term in a tooltip.

## 11. Accessibility

- AA contrast for text; focus ring 2 px `twin` with 2 px offset.
- Colour is never the only signal (shape glyphs, labels, arrows).
- Full keyboard use; scrubber with arrow keys; skip link to main content.
- Charts offer a "View as table" toggle.
- `prefers-reduced-motion` and `prefers-color-scheme` honoured; manual theme toggle persists in `localStorage` wrapped in try/catch.
- Alt text for poster and meaningful labels for canvas (`role="img"` with a text description).

## 12. Responsive behaviour

- Mobile (under 768 px): single column, hero scene as background, workspace becomes tabs (Video, Twin, Stats, Plans), bottom sheet for details.
- Tablet: two columns, right rail collapses to a drawer.
- Desktop: full three column workspace.

## 13. Assets and content

- Icons: Lucide, plus custom vehicle glyphs (5 simple SVG shapes matching 2.2).
- Hero poster: render one frame of the scene in the order phase, export WebP.
- Copy tone: simple, plain, confident. No hype words.
- Logo: wordmark "ChaosTwin" in Bricolage Grotesque with the "Twin" in `twin` cyan and a small split dot (amber left, cyan right).

## 14. Build order for the frontend (2 day plan)

1. Tokens, fonts, layout shell, nav (1 h).
2. Workspace with video, overlay, class toggles, stat tiles, timeline (3 h).
3. Twin replay 2D canvas and Split view (2 h).
4. Plan comparison and AI panel (2 h).
5. 3D hero with fallback tiers (3 h).
6. Polish, accessibility pass, Lighthouse, deploy (2 h).

If time is short, ship tiers 1 to 4 plus the poster fallback hero, then upgrade the hero.
