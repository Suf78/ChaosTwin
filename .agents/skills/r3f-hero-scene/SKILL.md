---
name: r3f-hero-scene
description: Use when building the 3D hero scene with React Three Fiber, implementing the scroll-driven chaos-to-order animation, and setting up fallback tiers.
---

# R3F Hero Scene

## Goal
A performant, scroll-driven 3D junction hero with 3 fallback tiers.

## Key constraints
- `frameloop="demand"` on the Canvas. Call `invalidate()` from the scroll handler.
- Never call `setState` inside `useFrame`. Write to mutable refs.
- Dispose geometries, materials and textures on unmount.
- Cap `dpr` at 1.75.
- Load canvas client-only: `dynamic(..., { ssr: false })`.
- 5 x InstancedMesh (one per vehicle class). ~120 desktop, ~40 mobile.
- GSAP ScrollTrigger drives a single `progress` ref (0-1); Lenis smooths scrolling.
- IntersectionObserver pauses rendering off-screen.

## Scroll phases
| Progress | Phase | Key visual |
|---|---|---|
| 0.00-0.30 | Chaos | Amber jitter, slow orbit |
| 0.30-0.55 | Scan | Cyan scan plane, wireframe blend |
| 0.55-0.80 | Twin | Grid, orderly flows, signal heads |
| 0.80-1.00 | Order | High camera, delay counter drops, CTA |

## Fallback tiers
1. Full scene (desktop).
2. Reduced instances, no bloom (mobile).
3. Poster image + CSS animation (`prefers-reduced-motion`, no WebGL).
