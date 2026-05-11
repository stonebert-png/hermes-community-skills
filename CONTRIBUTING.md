# Contributing

## Adding a Skill

1. Create a new directory under `skills/` with a descriptive short name (kebab-case).
2. Include at minimum:
   - `README.md` — standalone documentation of the workflow
   - `SKILL.md` — Hermes-native version with valid YAML frontmatter
3. Add supporting files as needed:
   - `references/` for taxonomies, examples, deep dives
   - `scripts/` for any helper scripts
   - `templates/` for reusable output formats

## SKILL.md Requirements

Every `SKILL.md` must have valid YAML frontmatter:

```yaml
---
name: your-skill-name
description: "Short description of what this skill does"
version: 1.0.0
author: Your Name
license: MIT
metadata:
  hermes:
    tags: [relevant, tags]
---
```

## Quality Standards

- Skills should be **infrastructure-agnostic**. Reference Bert-specific hosts, paths, or setup only in optional reference files.
- Include a **"When to Use"** section explaining the trigger conditions.
- Include a **"Pitfalls"** section documenting known edge cases or failure modes.
- Include **verification steps** so users can confirm the skill worked.

## Submitting

Open a pull request. I'll review for structure, clarity, and reusability. Keep it focused — one skill per PR.
