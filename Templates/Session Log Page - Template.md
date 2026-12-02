---
title: Session Log Page - Template
type: template
created: 2026-12-02
updated: 2026-12-02
log_view: folder
status: active
edit_log:
  - '2026-12-01 - created (static 0.2 Session Log page; Conventions Registry 40.0; DataWizard)'
  - 'DW-S564 2026-12-01 - review fixes'
  - '2026-12-02 - added to the Seed (Seed 1.16.0; DataWizard, 2026-12)'
---

*Template for a project's static 0.2 Session Log page. Copy it to `_Infrastructure - <Project>/0.2 Session Log - <Project>.md` (or the project root for a light project), replace every `<Project>`, and delete this italic paragraph. On the copy, set `title`, `type: project-doc`, `created`, `updated`, `operator`, `origin` and `edit_log` as for any new file (YAML Schema 1.0, Creation-Time Metadata Contract). Keep `log_view: folder`: the session-closer reads it and writes nothing to a page that carries it. Rule: Conventions Registry 40.0 (Own-file writes).*

# <Project> Session Log

**How to read this log.** The log is the folder `_Sections - <Project>/Session Log/`. Each file there is one session. To pick up work, list the folder and read the 2-3 newest entries (highest `section`; with two or more operators, your own last entry and the entries closed after it). Skip files named "in progress" (claim stubs) and `.bak` files (rollback copies).

**Do not add embeds here, and do not edit this page at close.** It is a static view. Nothing on it needs updating when a session closes.

Older embed list (projects that moved from a shell): [[<archived embed list>]]. Delete this line in a new project.

## Sessions, newest first

```base
filters:
  and:
    - 'file.folder.endsWith("_Sections - <Project>/Session Log")'
    - 'file.ext == "md"'
    - '!file.name.contains(".bak")'
    - '!file.name.contains("in progress")'
views:
  - type: table
    name: Newest first
    order:
      - file.name
      - section
      - operator
      - created
    sort:
      - property: section
        direction: DESC
```

*Two or more operators: replace the `sort` block with `closed`, then `created`, then `file.name`, each `direction: DESC`, and add `closed` to `order`. If some entries store `section` as quoted text, add `formulas: sec: 'number(section)'` and sort on `formula.sec` instead. No row limit: the list shows every entry.*
