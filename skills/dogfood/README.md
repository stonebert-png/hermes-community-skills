# Dogfood: Systematic Web Application QA

A structured 5-phase approach to testing web applications using an LLM-powered agent with browser capabilities. Produces evidence-backed bug reports with categorized findings.

## Overview

This workflow guides you through systematic exploratory QA testing of web applications — navigate, interact, collect evidence, and produce structured bug reports. It works with any agent system that has browser automation tools (click, type, scroll, screenshot, console inspection).

## Workflow

### Phase 1: Plan

1. Create an output directory: `dogfood-output/screenshots/` and `dogfood-output/report.md`
2. Identify the testing scope — pages, features, flows to cover
3. Build a rough sitemap: landing page, navigation, key user flows, forms, edge cases (empty states, 404s, error pages)

### Phase 2: Explore

For each page or feature:

1. **Navigate** to the target URL
2. **Snapshot** the DOM to understand the page structure
3. **Check the console** for JavaScript errors — do this after every navigation and after every significant interaction
4. **Take a screenshot** with element annotation to visually assess layout and identify interactive targets
5. **Test interactions** systematically:
   - Click buttons and links
   - Fill forms with valid and invalid inputs
   - Submit empty forms
   - Test keyboard navigation (Tab, Enter)
   - Scroll through content
   - Test multi-step flows end-to-end
6. **After each interaction**, check for: console errors, visual changes, expected vs actual behavior

### Phase 3: Collect Evidence

For every issue found:

- Take a screenshot showing the issue
- Record: URL, steps to reproduce, expected behavior, actual behavior, console errors
- Classify by severity and category (see taxonomy below)

### Phase 4: Categorize

- De-duplicate — merge same-bug-different-location findings
- Assign final severity and category
- Sort by severity (Critical first)
- Count by severity and category for the summary

### Phase 5: Report

Generate a structured report containing:
1. **Executive summary** — total issues, severity breakdown, testing scope
2. **Per-issue sections** — issue number, severity, category, URL, description, reproduction steps, expected vs actual, screenshot references
3. **Summary table** of all issues
4. **Testing notes** — what was covered, what wasn't, blockers

## Issue Taxonomy

### By Severity
| Level | Meaning |
|-------|---------|
| **Critical** | Blocks core functionality, data loss, security vulnerability |
| **High** | Major feature broken, significant UX degradation |
| **Medium** | Non-critical feature broken, noticeable visual defect |
| **Low** | Cosmetic issue, content typo, minor inconvenience |

### By Category
| Category | Examples |
|----------|----------|
| **Functional** | Buttons don't work, forms don't submit, broken links |
| **Visual** | Layout broken, overlapping elements, wrong colors |
| **Console** | JavaScript errors, uncaught exceptions, failed network requests |
| **Accessibility** | Missing labels, low contrast, keyboard navigation broken |
| **UX** | Confusing flow, unclear messaging, unexpected behavior |
| **Content** | Typos, wrong copy, missing information |

## Tips

- **Always check the console** after navigating and after interactions — silent JS errors are high-value findings
- **Test both valid and invalid inputs** — form validation bugs are common
- **Scroll long pages** — content below the fold may have rendering issues
- **Test navigation flows end-to-end** — don't just test isolated pages
- **Check edge cases**: empty states, very long text, special characters, rapid clicking

## Tools Required

Your agent needs:
- Browser navigation (go to URL)
- DOM/accessibility snapshot
- Click, type, keyboard press
- Scroll
- Screenshot with visual analysis
- Console log inspection
