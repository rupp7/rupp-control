# Command Floor V2

## Intent

Command Floor V2 is the default visual cockpit for Mission Control. It combines a clean IDE-style shell with a CSS-only spatial operations room so the user can see agents, workflows, approvals, tools, and system state without opening every panel.

The design target is a bright "Sims-like operations room inside an IDE":

- far-left icon rail
- file-tree explorer panel
- centered command/search bar
- central isometric room scene
- right system overview rail
- bottom terminal/event panel

No image generation, external image assets, WebGL, or heavy 3D engine is used.

## Layout Regions

- `cfv2-icon-rail`: vertical IDE navigation rail.
- `cfv2-explorer`: file-tree style Mission Control explorer.
- `cfv2-main`: top command bar and central room canvas.
- `cfv2-right-rail`: minimap, approvals, source readiness, and cost cards.
- `cfv2-bottom-panel`: IDE terminal with Terminal, Agent Comms, Event Log, Problems, and Approvals tabs.

## Agent And Station Mapping

Room stations are defined in `src/components/command-floor/CommandFloorV2.tsx` as percentage positions on the floor plane. Tune `x` and `y` values in the `stations` array to reposition objects.

Current station mapping:

- Alfonzo Command -> Alfonzo / Boss Agent
- Local Business Lab -> Florida or Local Business Scout
- Mail/Admin Desk -> Mail/Admin or Inbox agent
- E-Commerce Studio -> E-Commerce agent
- Tool Vault -> tool readiness summary
- Learning Core -> Memory/Learning agent
- Approval Gate -> Critic/Risk agent and approval queue
- System/Data Core -> SQLite/system status
- Builder/Code Bay -> QA/Test or Builder agent

If a matching workspace is missing, the avatar renders as muted/offline instead of faking activity.

## Data Feeds

Command Floor V2 uses existing app data already loaded by `App.tsx`:

- Alfonzo status
- agent workspaces
- agent workspace events
- agent artifacts
- workflow runs
- approval gates
- tool definitions and executions
- route decisions
- provider status
- source readiness
- cost summary
- database/backend status

The Agent Comms tab reuses `AgentCommunicationsCenter`, which derives messages from workspace events, artifacts, workflow runs, tool executions, and approvals. User messages to Alfonzo can route through the existing Command Center handler. Messages do not bypass approval gates or tool access.

## Styling Notes

V2 CSS is scoped under `.cfv2-*` in `src/styles/globals.css`.

Use these classes for visual tuning:

- `.cfv2-room-floor` for floor shape, grid, and perspective.
- `.cfv2-station` and station kind classes for objects.
- `.cfv2-floating-label` for glass station labels.
- `.cfv2-agent` and status classes for worker avatars.
- `.cfv2-bottom-panel` for terminal sizing.

Keep the palette light: off-white surfaces, soft gray borders, blue accent, and muted status colors.
