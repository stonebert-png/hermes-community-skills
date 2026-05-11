# Issue Taxonomy

## Severity Levels

| Level | Definition | Examples |
|-------|-----------|----------|
| **Critical** | Blocks core functionality, causes data loss, or is a security vulnerability | Login broken, payment fails, XSS, data exposed |
| **High** | Major feature is broken or significant UX degradation | Search returns no results, navigation broken, form can't be submitted |
| **Medium** | Non-critical feature broken or noticeable visual defect | Filter doesn't work, button misaligned on mobile, animation glitch |
| **Low** | Cosmetic issue, content typo, minor inconvenience | Spelling error on non-critical page, slight color mismatch, |

## Category Descriptions

| Category | What it covers |
|----------|---------------|
| **Functional** | Something doesn't work — buttons, links, forms, API calls, navigation. The app doesn't do what it's supposed to do. |
| **Visual** | Layout issues — broken CSS, overlapping elements, wrong colors/fonts, responsive breakpoint failures, missing images |
| **Console** | JavaScript errors, uncaught exceptions, failed network requests, CSP violations. Often invisible to the user but indicates deeper issues. |
| **Accessibility** | WCAG failures — missing ARIA labels, poor color contrast, keyboard navigation broken, missing alt text, focus traps |
| **UX** | The app works but is confusing, unclear, or frustrating — poor information architecture, unexpected behavior, missing feedback, unclear error messages |
| **Content** | Writing issues — typos, grammatically incorrect copy, placeholder text in production, misleading labels, stale documentation |
