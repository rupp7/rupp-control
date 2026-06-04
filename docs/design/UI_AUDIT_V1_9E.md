# UI Audit v1.9E: SAMS Design System

Mission Control has working product surfaces, but the visual language is split across older dark dashboard panels, Command Floor spatial views, and newer light SAMS prototype elements. The target is one bright spatial IDE / agent operating system.

## Global Findings

- Current visual issues: the app mixes dark cyber panels, light prototype panels, generic dashboard cards, and form-heavy admin sections.
- Theme mismatch: CommandFloorPrototype uses a light IDE/CAD direction, while many other sections still inherit dark shell cards and older neon borders.
- Layout problems: several pages stack large panels vertically instead of using IDE-like sections, queues, inspectors, and compact grids.
- Readability problems: some labels and badges are small, while form areas can become oversized relative to the data.
- Conversion target: normalize all major panels to SAMS tokens, compact typography, white/glass panels, consistent status chips, and terminal-only dark/log treatments.

## Command Floor Prototype

- Current visual issues: closest to target but still needs stronger station/object weight, larger spatial canvas, and clearer inspector hierarchy.
- Theme mismatch: should become the canonical visual reference for SAMS.
- Layout problems: version toggle sits outside the prototype shell and may overlap at narrower widths.
- Readability problems: floor callouts must stay short; terminal rows should remain compact.
- Convert to: IDE panel layout plus spatial canvas, inspector layout, and terminal/log layout.

## Command Floor V2

- Current visual issues: improved over Classic but still less CAD-like and less polished than Prototype.
- Theme mismatch: light but separate from Prototype styling.
- Layout problems: shares a different explorer/right-rail treatment than Prototype.
- Readability problems: station labels and agent details can feel dense.
- Convert to: secondary live floor using the same SAMS shell tokens, status chips, and terminal styles.

## Classic Command Floor

- Current visual issues: dark spatial dashboard language conflicts with SAMS.
- Theme mismatch: strongest mismatch; should remain available as legacy but visually softened.
- Layout problems: grid-card floor is less spatial and more dashboard-like.
- Readability problems: dark panels reduce consistency with the rest of the app.
- Convert to: legacy spatial map using SAMS panel colors where practical.

## Command Center

- Current visual issues: command panels can feel form-heavy and separated from the floor.
- Theme mismatch: older panel styling conflicts with the prototype shell.
- Layout problems: needs a compact command console with status/response/action cards.
- Readability problems: important execution and approval state should be chip-based and scan-friendly.
- Convert to: command/action layout with inspector cards and compact action rows.

## Operations

- Current visual issues: mission, run, and approval data are spread across stacked panels.
- Theme mismatch: legacy dark cards and workflow cards conflict with SAMS.
- Layout problems: should read like a workflow control board.
- Readability problems: status and approval states need consistent chips.
- Convert to: kanban/workflow layout plus terminal/log layout.

## Agent Hubs

- Current visual issues: cards are functional but not visually tied to the robot/agent floor language.
- Theme mismatch: agent hubs should share avatar/status styling with Command Floor agents.
- Layout problems: events/artifacts need compact grouped panels.
- Readability problems: XP/reliability/usefulness should be chips or metric rows.
- Convert to: inspector layout plus agent/artifact cards.

## Divisions

- Current visual issues: Florida, Mail/Admin, and E-Commerce surfaces feel like separate apps.
- Theme mismatch: panel tone and controls vary by division.
- Layout problems: division pages should use the same workspace module shell.
- Readability problems: large lists need compact table/card hybrids.
- Convert to: IDE panel layout with tabs, data table layout, and command/action layout.

## Tools & Access

- Current visual issues: tool data is dense but not consistently categorized visually.
- Theme mismatch: older runtime/tool panels use generic dashboard styling.
- Layout problems: should emphasize readiness matrix and permissions inspector.
- Readability problems: connected/blocked/draft-only states need unified chips.
- Convert to: inspector layout plus data table layout.

## Live Ops

- Current visual issues: live setup has many checklist/budget/provider controls competing for attention.
- Theme mismatch: should align with SAMS launch/readiness styling.
- Layout problems: needs checklist cards and budget/provider inspectors.
- Readability problems: warnings and blockers should be visual chips/cards.
- Convert to: command/action layout plus inspector layout.

## Learning

- Current visual issues: insights, feedback, scoring, and performance are visually mixed.
- Theme mismatch: older learning panels need light card treatment.
- Layout problems: should group insights by confidence/source quality.
- Readability problems: real/sample/placeholder confidence should be chip-based.
- Convert to: IDE panel layout plus data table/card layout.

## System

- Current visual issues: database, guardrails, integrations, and doctrine feel like admin panels.
- Theme mismatch: needs SAMS system-core styling.
- Layout problems: should use compact system cards and inspector rows.
- Readability problems: destructive/reset controls need clear but not dark styling.
- Convert to: inspector layout plus command/action layout.

## Approval Console

- Current visual issues: important, but approval cards should be more prominent and polished.
- Theme mismatch: risk visuals should use the same SAMS red/amber/green status system.
- Layout problems: should keep pending approvals central with history secondary.
- Readability problems: payload preview needs a compact terminal-like treatment.
- Convert to: command/action layout plus terminal/log payload layout.

## Mail/Admin

- Current visual issues: provider status, messages, drafts, and tasks can feel disconnected.
- Theme mismatch: should use the same division workspace shell.
- Layout problems: message summaries and drafts should be split into queue/detail panels.
- Readability problems: source type and approval state need clear chips.
- Convert to: IDE panel layout plus data table layout and approval cards.

## E-Commerce

- Current visual issues: many artifacts and actions create visual density.
- Theme mismatch: should feel like a product studio inside SAMS, not a separate dashboard.
- Layout problems: ideas, drafts, concepts, pricing, and IP risk need consistent card/table treatment.
- Readability problems: opportunity/risk/source should be chips.
- Convert to: workspace module layout plus data table/card layout.

## Florida Business

- Current visual issues: lead/audit/opportunity cards need better hierarchy.
- Theme mismatch: older business cards do not match the prototype.
- Layout problems: scan controls, lead cards, and outputs should align with division shell.
- Readability problems: source labels and approval states should be stronger.
- Convert to: workflow/data layout plus artifact cards.

## Execution Control

- Current visual issues: settings and benchmark controls are useful but admin-like.
- Theme mismatch: should match Model & Cost and Live Ops readiness panels.
- Layout problems: group mode, model, timeout, and benchmark controls into compact inspector cards.
- Readability problems: real/fallback/timeout states need standard chips.
- Convert to: inspector layout plus command/action layout.

## Model & Cost Control

- Current visual issues: dense provider, role, and budget data needs clearer grouping.
- Theme mismatch: should be a SAMS systems inspector.
- Layout problems: provider status, role mapping, and cost ledger should be separate compact panels.
- Readability problems: budget warnings should be chips/cards.
- Convert to: inspector layout plus data table layout.

## System Data

- Current visual issues: database status/export/backup/integrity has generic admin styling.
- Theme mismatch: should look like System/Data Core.
- Layout problems: record counts and migrations should be compact metric cards.
- Readability problems: reset warning must remain clear but use consistent danger styling.
- Convert to: inspector layout plus command/action layout.

## Target Layout Families

- IDE panel layout: default for page shells and grouped content.
- Inspector layout: system/provider/tool/status/config details.
- Kanban/workflow layout: missions, workflow runs, routines, approvals.
- Terminal/log layout: activity streams, payload previews, route/tool logs.
- Data table layout: records, tools, providers, feedback, artifacts.
- Command/action layout: Alfonzo input, live setup actions, backups, approvals.

## Implementation Strategy

1. Preserve all behavior and existing components.
2. Consolidate CSS tokens and shared SAMS primitives in `globals.css`.
3. Override legacy dark shells toward light SAMS panels outside terminal/log contexts.
4. Keep CommandFloorPrototype as the visual reference.
5. Use page-level component edits only where CSS alone cannot solve duplicate chrome or layout clarity.
