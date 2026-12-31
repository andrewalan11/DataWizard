---
created: 2026-08-18
scope: seed
title: Cowork Build Environment
type: guide
updated: 2026-12-27
---
# Cowork Build Environment

> Guide for Claude instances building real codebases from inside Cowork -- a mounted folder plus a Linux sandbox. Covers the git-on-mount build workflow, language toolchains, shell and file-tool quirks, network workarounds, rendering, the device bridge, third-party code scanning and Claude Code cloud sessions.
>
> **Scope.** Obsidian MCP failure modes, FUSE-mount write/delete restrictions, and the general write-verification protocol live in **MCP Reliability and Write Verification** -- this guide cross-references rather than restates them. Chrome MCP and web-page reading recipes live in **Chrome MCP and Web Tool Behaviors**.
>
> Part of the **Platform and Environment Behaviors** guide cluster -- see `GUIDES.md`.

Field provenance: the core cluster was re-learned session after session across a real Electron-app build (the git-on-mount lock failure alone recurred six times before becoming routine). This guide is the standing home so the next build session finds these without re-deriving them.

![[1.0 Git on a Cowork-Mounted Folder]]

![[2.0 Node - npm - Electron]]

![[3.0 Python and Packages]]

![[4.0 Shell and File-Tool Quirks]]

![[5.0 Network and GitHub Data]]

![[6.0 SQLite on the Vault Mount]]

![[7.0 Rendering (HTML to PDF)]]

![[8.0 Device Bridge]]

![[8.1 Device Bridge - Staging, Commits and Transport]]

![[8.2 Device Bridge - Sub-agents and Orchestration]]

![[8.3 Device Bridge - Outages and Recovery]]

![[9.0 Verification Discipline for Builds]]

![[10.0 Scanning Third-Party Code]]

![[11.0 Claude Code Cloud Sessions]]

## See Also

- **MCP Reliability and Write Verification** -- FUSE-mount restrictions, Obsidian MCP failure modes, write verification
- **Chrome MCP and Web Tool Behaviors** -- driving external sites, client-rendered page reading
- **Git Hook and CI Behaviors** -- where guard/automation scripts run across a repo's environments
- **Cowork Scheduled Tasks** -- unattended-run requirements
