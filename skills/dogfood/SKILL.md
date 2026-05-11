---
name: dogfood
description: "Exploratory QA of web apps: find bugs, evidence, reports."
version: 1.0.0
author: stonebert-png
license: MIT
metadata:
  hermes:
    tags: [qa, testing, browser, web, dogfood]
---

# Dogfood: Systematic Web Application QA Testing

## Overview

Systematic exploratory QA testing of web applications using the browser toolset. Navigate, interact with elements, capture evidence of issues, and produce structured bug reports.

## Prerequisites

Browser toolset must be available: `browser_navigate`, `browser_snapshot`, `browser_click`, `browser_type`, `browser_vision`, `browser_console`, `browser_scroll`, `browser_back`, `browser_press`.

## Workflow

### Phase 1: Plan

1. Create output directory: `{output_dir}/screenshots/` and `{output_dir}/report.md`
2. Identify testing scope based on user input
3. Build a rough sitemap: home page, navigation, key flows, forms, edge cases

### Phase 2: Explore

For each page or feature:

1. **Navigate**: `browser_navigate(url="...")`
2. **Snapshot**: `browser_snapshot()` — understand DOM structure
3. **Check console**: `browser_console(clear=true)` — do this after every navigation and significant interaction
4. **Visual assessment**: `browser_vision(question="Describe the page layout, identify any visual issues, broken elements, or accessibility concerns", annotate=true)`
5. **Test interactions** systematically — click buttons, fill forms, test keyboard nav, scroll, form validation
6. **After each interaction**: check console, take visual assessment

### Phase 3: Collect Evidence

For each issue:
1. Screenshot: `browser_vision(question="Capture and describe the issue")`
2. Record: URL, steps to reproduce, expected vs actual, console errors, screenshot path
3. Classify: severity (Critical/High/Medium/Low) and category (Functional/Visual/Console/Accessibility/UX/Content)

### Phase 4: Categorize

- De-duplicate, assign final severity, sort by severity, count by category

### Phase 5: Report

Generate structured report with executive summary, per-issue details, summary table, testing notes. Include `MEDIA:<screenshot_path>` for inline evidence images.

## Tools Reference

| Tool | Purpose |
|------|---------|
| `browser_navigate` | Go to a URL |
| `browser_snapshot` | Get DOM text snapshot |
| `browser_click` | Click an element by ref |
| `browser_type` | Type into an input field |
| `browser_scroll` | Scroll up/down |
| `browser_back` | Go back |
| `browser_press` | Keyboard key press |
| `browser_vision` | Screenshot + AI analysis |
| `browser_console` | JS console output |

## Tips

- Always check `browser_console()` after navigating and after significant interactions
- Test with both valid and invalid inputs
- Scroll through long pages — content below the fold may have rendering issues
- Test navigation flows end-to-end
- Don't forget edge cases: empty states, very long text, special characters
- Include `MEDIA:<screenshot_path>` for inline evidence images

## Pitfalls

- **Snapshot truncation**: Very long pages may truncate the snapshot — scroll down and take another snapshot to see hidden content
- **Console persistence**: Console errors accumulate across navigations — use `clear=true` between checks to track new errors per interaction
- **Dynamic content**: SPAs may need explicit waits or scroll triggers before all elements render in the snapshot
