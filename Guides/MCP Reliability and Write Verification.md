---
title: MCP Reliability and Write Verification
type: guide
scope: seed
created: '2026-05-03'
updated: 2026-12-27
---
# MCP Reliability and Write Verification

> Guide for Claude instances using the Obsidian MCP to write vault content. Covers known failure modes, verification protocol, and concurrency practices.
>
> **Which server this describes.** The failure modes below were observed with `@bitbonsai/mcpvault` as the Obsidian MCP server. They are not specific to the Local REST API built-in MCP, which behaves differently. If you run a different Obsidian MCP server, expect a different failure profile -- treat these gotchas as calibrated to mcpvault unless noted otherwise, and pin a known-good version (see Version Pinning and npx Caching below).
>
> Part of the **Platform and Environment Behaviors** guide cluster -- see `GUIDES.md`.

![[1.0 Known MCP Issues]]

![[2.0 Transport 502s - Verify Before Retry, Against a Must-Have-Changed Field]]

![[3.0 Bridge Drops and Hangs (Remote Transport)]]

![[4.0 Version Pinning and npx Caching]]

![[5.0 What Triggers These Issues]]

![[6.0 Read-Tool Overflow and Batch Ceilings]]

![[7.0 Verification Protocol]]

![[8.0 What to Verify After Writes]]

![[9.0 Bulk Frontmatter Backfills - Insert, Never Round-Trip]]

![[10.0 MCP Concurrency Practices]]

![[11.0 Pattern from the Wild - Drift Detection on Apply and Undo]]

![[12.0 Obsidian Behavioral Gotchas]]

![[13.0 MCP Incident Reference]]

