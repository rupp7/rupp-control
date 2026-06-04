# SAMS Visual QA Checklist

Use this checklist before shipping any Mission Control UI change.

## Page Shell

- Page uses SAMS tokens for background, panel, borders, text, and shadows.
- No dark dashboard panels appear unless the area is explicitly terminal/log/payload preview.
- There is one clear primary action area.
- No duplicate command bars or competing top controls.
- Main content fits a MacBook viewport reasonably.
- Side panels are fixed or scroll independently without breaking the page.

## Components

- Buttons use consistent SAMS sizing, border, radius, hover, and disabled states.
- Inputs use consistent light backgrounds, borders, and focus styling.
- Tabs use consistent active/inactive states.
- Status chips use consistent colors for success, warning, danger, info, fallback, and blocked.
- Cards use consistent border radius, background, and shadows.
- Terminal/log rows are compact, monospaced where useful, and visually distinct from normal panels.

## Data States

- Empty states are honest and do not imply fake completed work.
- Loading states do not collapse or shift the layout heavily.
- Error states show clear messages and recommended action when available.
- Placeholder/sample/demo records are labeled.
- Real data and placeholder/demo scaffolding are not visually conflated.

## Readability

- Text has readable contrast against the panel background.
- Labels are not tiny or clipped.
- Long values truncate gracefully.
- Tables/cards do not overflow horizontally.
- Important warnings and approvals are visible without searching.

## Safety

- Approval-required actions remain visibly gated.
- External-facing, paid, destructive, send, publish, trade, or delete actions are not visually presented as autonomous.
- Dangerous controls are visually distinct and require explicit confirmation when implemented.

## Command Floor

- Prototype Command Floor renders as the primary visual reference.
- CommandFloorV2 and Classic Command Floor remain available.
- The spatial canvas does not look like an empty grid.
- Station objects are visible and physical enough to read as desks/boards/vaults/gates.
- Agent avatars are visible as robot workers, not tiny dots.
- Right inspector, left explorer, and bottom terminal all feel integrated.
