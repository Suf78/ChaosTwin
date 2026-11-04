# Test fixtures

Golden fixtures for the SAM line parser tests live here.

- `sam_basic.sse` — normal output: two classes, ascending frames
- `sam_skipped_frames.sse` — frame markers skip (e.g. 0, 5, 12)
- `sam_non_ascending.sse` — frame markers arrive out of order
- `sam_with_confidence.sse` — includes `c=` confidence field
- `sam_empty.sse` — empty stream (zero matches; not an error)
- `sam_saturated.sse` — exactly 16 objects in one frame
