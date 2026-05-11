# QA Report Template

```markdown
# QA Test Report: {Application Name}

**Date:** {date}
**Tester:** {agent/tool}
**Scope:** {what was tested}
**Browser/Environment:** {browser, device, viewport}

---

## Executive Summary

- **Total issues found:** {count}
- **Critical:** {count}
- **High:** {count}
- **Medium:** {count}
- **Low:** {count}

### Breakdown by Category

| Category | Count |
|----------|-------|
| Functional | {n} |
| Visual | {n} |
| Console | {n} |
| Accessibility | {n} |
| UX | {n} |
| Content | {n} |

---

## Issues

### Issue #{n}: {Title}

- **Severity:** [Critical/High/Medium/Low]
- **Category:** [Functional/Visual/Console/Accessibility/UX/Content]
- **URL:** {url}
- **Browser:** {browser / device}

**Description:**
{Clear description of what's wrong}

**Steps to Reproduce:**
1. {step one}
2. {step two}
3. {step three}

**Expected Behavior:**
{What should happen}

**Actual Behavior:**
{What actually happens}

**Screenshot:**
{!MEDIA:path/to/screenshot.png or ![Screenshot](path)}

**Console Errors:**
```
{error messages, if any}
```

---

## Summary Table

| # | Title | Severity | Category | URL |
|---|-------|----------|----------|-----|
| 1 | ... | Critical | Functional | /login |
| 2 | ... | Medium | Visual | /dashboard |
| ... | ... | ... | ... | ... |

---

## Testing Notes

**Tested:**
- {list of areas/flows covered}

**Not Tested:**
- {list of areas intentionally skipped}

**Blockers:**
- {any issues that prevented testing certain areas}
```
