# Command Floor 3D Rendering Decision

## Chosen Approach

Mission Control v1.9F uses dependency-free CSS 3D transforms for `CommandFloor3D`.

The scene is built with React, TypeScript, CSS variables, CSS transforms, simple geometric DOM objects, and existing live app data. It does not use image assets, generated images, imported 3D models, Three.js, WebGL, or external scene libraries.

## Why CSS 3D

- `package.json` did not include Three.js or React Three Fiber.
- Adding rendering dependencies would increase install/build risk during a final visual lock pass.
- The app already has a SAMS CSS design system and prototype floor that can be extended safely.
- The requirement allows CSS 3D transforms as a fallback approach.
- CSS 3D keeps fallback simple: Prototype, V2, and Classic Command Floors remain available.

## Dependencies Added

None.

## Performance Tradeoffs

CSS 3D is lighter than a WebGL scene and does not require a render loop. Animations are limited to small agent bob/pulse effects. There are no heavy particles, imported textures, network assets, or model loaders.

Tradeoff: CSS 3D is not physically accurate 3D. Depth, lighting, and shadows are simulated with transforms, gradients, borders, and box shadows.

## Fallback Behavior

The Command Floor toggle keeps:

- 3D Command Floor
- Prototype Command Floor
- Command Floor V2
- Classic Command Floor

If the 3D floor is visually unsuitable or a browser has issues with CSS transforms, the user can switch to Prototype or V2 without leaving the app.

## Live Data Mapping

`CommandFloor3D` maps existing frontend data into the scene:

- `AgentWorkspace.status` controls avatar state classes and animations.
- Agent names/divisions map into fixed station placements.
- Pending approval count drives Approval Gate labels and inspector metrics.
- Workflow runs drive active workflow counts and logs.
- Artifacts drive station artifact counts.
- Tool definitions drive Tool Vault readiness counts.
- OpenAI, Ollama, Gmail, database, cost, and source readiness data populate the inspector.
- Agent workspace events, tool executions, workflow runs, and approvals populate the bottom terminal.

If data is missing, the floor remains static and honest: agents show idle/unknown states rather than fake completed work.

## Future Option

If the CSS floor becomes too limiting, the next visual milestone can introduce Three.js or React Three Fiber after dependency and performance testing. That should remain isolated to the central scene and preserve the same fallback toggles.
