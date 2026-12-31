---
title: Obsidian Bases Reference
type: project-doc
created: '2026-05-28'
updated: 2026-12-27
---

# Obsidian Bases Reference

Quick reference for Bases behaviors discovered during DW dashboard builds.

## Column Control

The `order` array in a Bases view controls both **which columns appear** AND their **left-to-right sequence**. Properties not listed in `order` don't appear as columns at all. The `properties` section with `displayName` has **no effect on column headers** -- headers always show the raw frontmatter field name. The only way to get short column headers is to use short field names.

**columnSize caution:** Column widths set by Obsidian (via manual column drag in the UI) are stored in YAML and work correctly. However, instance-written `columnSize` values can cause rendering issues including blocked scrolling. Let the user set column widths manually.

## Row Height

**Use the built-in setting, not CSS.** Right-click the view name (e.g. "Drafts") in the Bases toolbar and select Row Height (short/medium/tall/extra tall). This is stored in the view YAML as `rowHeight: medium` and is portable -- team members opening the same file get the same row height.

Medium works well for two-line titles. Text wrapping happens automatically at medium height and above.

**Do not override row height via CSS.** Bases uses absolute positioning with virtual scrolling. CSS overrides to `--bases-table-row-height` or row positioning break the scroll engine, causing jitter and inability to scroll. This was extensively tested in two earlier sessions -- every CSS approach either failed to change row heights or broke scrolling.

## Reliable Date Column

`file.mtime` works as a Bases column and always has a value, making it a reliable fallback when `updated` frontmatter is missing. Displays with full timestamp (date + time).

## Filtering Heterogeneous Collections

For collections with inconsistent `type` values (e.g., one project's transcripts with 3+ type values plus files with no frontmatter), **folder-based filtering is more reliable than type-based filtering**. Use `from` with folder path rather than `where type = X`.

## Sort Directive

The sort directive works and is stored in view YAML. Use uppercase `DESC` or `ASC`:

```yaml
sort:
  - property: updated
    direction: DESC
```

Setting this via the UI (click Sort in the toolbar) writes it into the YAML, making it portable. Earlier testing was inconclusive, but later testing confirmed it works -- the dashboard renders with correct default sort order.

## Multi-View UX

Bases views with multiple tabs (e.g., Active/Open/All) appear as a **dropdown menu** when clicking the view name, not as inline tabs. Users may not discover additional views without guidance -- include a usage note in dashboard files that mentions clicking the view name to switch.
