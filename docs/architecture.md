# From a meter-scale city to a browser

The central constraint is scale. An aerial view needs thousands of roofs, while a camera on the steps needs a convincing stair edge. The film and viewer share the same city, with different renderers for each job.

```mermaid
flowchart LR
  A[Python layout] --> B[Blender scene and detailing]
  B --> C[Cycles color and depth]
  C --> D[Depth grade and stereo edit]
  D --> E[Film]
  B --> F[Atlas media pack]
  F --> G[Streamed WebGL 2 city]
  F --> H[Stills and 360° tour]
  G --> I[GitHub Pages]
  H --> I
  E --> I
```

## Building blocks

| Source | Responsibility |
| --- | --- |
| `craft/main.py` | Generate the base city. Additional scene work is in the released Blender project. |
| `film/` | Camera paths, animation, render setup, color processing, edit and quality control. |
| `tour/build.py`, `tour/stream.py` | Package the verified media as one offline file or independently cached resources. |
| `tour/streaming.js` | Show the overview where WebGPU is available while full geometry loads. |
| `tour/visibility.js`, `tour/renderer.js` | Choose visible groups, draw depth and color, cache shadows and resolve reflections. |
| `tour/edition.js`, `tour/studio.js` | Compute time and weather, render mesh studies, animate selected groups and control flight. |
| `portfolio/` | Assemble the public site, local fonts, opt-in sound, comparison tool and film player. |

## Why the city can rest

Only a request for 3D loads the mesh. The renderer groups distant detail and uses the camera frustum and depth tests to avoid submitting hidden work. During a pan it schedules a quick draw. Once input stops, it refines the frame in stages and can yield between GPU passes. A new pose cancels stale work. See [measurements and reproduction](performance.md).

In the animated harbor, a cached color and depth target keeps static buildings out of the recurring draw list. Moving objects are drawn against that depth. Waves and rain use a screen-space pass. The loop has a 25 fps ceiling and checks a GPU fence before submitting another frame. Full shadows and reflections do not follow each small cloth or wing movement. Rain, the day cycle and flight also request frames. Hide the tab to suspend playback.

## Interpreting the layers

The portfolio comparison uses four renders exported from the same WebGL camera. Wireframe reads triangle indices from visible groups. Clay isolates surface orientation. Materials shows a simplified palette and grain study. Final light is the full real-time pass. The film uses the higher-detail Blender scene. Its pixels differ from the browser by design.

## Scope and privacy

The atlas represents one imagined point in the city's history. Streets behind the visible landmarks are inferred. Flight allows nonphysical movement. The clock interpolates art-directed rigs and does not predict astronomical positions. The USD export contains a camera only. Links encode a view and lighting settings in a query string, so share them as public URLs.

The optional performance readout samples frame submissions in memory. No tracking IDs, analytics service, local storage or cookies are added by this project. The hosting provider handles normal HTTP requests. The application does not send performance measurements.
