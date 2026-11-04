---
name: ui-tokens-and-components
description: Use when building any UI component with the design tokens from FRONTEND_DESIGN.md, including charts, accessibility features, and the demo workspace.
---

# UI Tokens and Components

## Token rule
All colours, fonts, and spacing come from CSS variables defined in `globals.css`.
Never hardcode hex values in component files.

## Key tokens (dark theme)
- `--color-reality: #FFA73B` - real video data
- `--color-twin: #35D6E6` - simulation / primary action
- `--color-agent: #A99BFF` - AI-generated content
- `--color-good: #4ADE80` - improvement deltas
- `--color-alert: #FF6A3D` - errors / congestion

## Accessibility checklist
- AA contrast for all text (use `text-hi`, `text-mid` on `bg0`-`bg2`).
- Never use `text-lo` on `bg3`.
- Colour + shape + label - never colour alone.
- Focus ring: 2px `twin` with 2px offset.
- Charts have "View as table" toggle.
- Skip-to-content link in root layout.
- `prefers-reduced-motion`: replace sweeps with crossfades, stop orbit.

## Component checklist per new component
- Loading skeleton, empty state, error + retry.
- Named export, TypeScript strict, no `any`.
- File under 250 lines.
