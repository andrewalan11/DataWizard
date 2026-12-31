---
created: 2026-08-18
scope: seed
title: Chrome MCP and Web Tool Behaviors
type: guide
updated: 2026-12-27
---
# Chrome MCP and Web Tool Behaviors

> Guide for Claude instances driving external websites and web apps through the Chrome MCP (browser automation) and web-fetch tools. Covers interaction limits, per-platform gotchas (Google Docs, Apps Script), and read recipes for client-rendered pages.
>
> **Scope.** This guide is about driving *external* sites and web tools. For the File System Access API and the runtime behavior of single-file browser tools (local GUIs), see **Browser and File System Access Behaviors**. For sandbox build-toolchain behaviors (including HTML-to-PDF rendering), see **Cowork Build Environment**.
>
> Part of the **Platform and Environment Behaviors** guide cluster -- see `GUIDES.md`.

These gotchas are the most rot-prone kind of learning: they have no design-doc home, so they get rediscovered cold session after session. New Chrome MCP / web-tool behaviors go into the matching section file (embedded below) rather than being re-derived.

![[1.0 Chrome MCP Interaction Limits]]

![[2.0 Reading Client-Rendered Pages]]

![[3.0 Editing in Browser Code Editors (GitHub web editor, CodeMirror)]]

![[4.0 web_fetch Behaviors]]

![[5.0 WebSearch Behaviors]]

![[6.0 Scripted Downloads from the Shells (Container and Device)]]

![[7.0 Google Docs via Chrome]]

![[8.0 Google Apps Script via Chrome]]

![[9.0 Bridged Chrome Control (remote-devices proxy)]]

![[10.0 Claude-in-Chrome Extension from a Cowork Cloud Session]]

![[11.0 Operator Browser Split View (Brave)]]

![[12.0 Connectors and Web Tools]]

## See Also

- **Browser and File System Access Behaviors** -- local single-file browser tools, File System Access API
- **Cowork Build Environment** -- sandbox toolchain, network/fetch workarounds (GitHub REST, rate limits), HTML-to-PDF rendering
- **MCP Reliability and Write Verification** -- Obsidian MCP failure modes and write verification
