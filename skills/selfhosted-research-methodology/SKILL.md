---
name: selfhosted-research-methodology
description: "Systematic approach to finding, evaluating, and recommending self-hosted alternatives to commercial SaaS products."
version: 1.0.0
author: stonebert-png
license: MIT
metadata:
  hermes:
    tags: [research, selfhosted, infrastructure, recommendations]
---

# Self-Hosted Alternatives Research

## Overview

Systematic approach to finding, evaluating, and recommending self-hosted replacements for commercial products. Uses awesome-selfhosted scraping + infrastructure-aware evaluation.

## Primary Source

**[awesome-selfhosted](https://github.com/awesome-selfhosted/awesome-selfhosted)** — the definitive curated list.

## Methodology

### 1. Identify the Category

Pinpoint what service category the user wants to replace (photo, file sync, password manager, media, etc.).

### 2. Scrape the Relevant Section

```bash
# Find section line numbers
curl -sL https://raw.githubusercontent.com/awesome-selfhosted/awesome-selfhosted/master/README.md \
  | grep -n '^### ' | grep -i 'photo\|media\|password\|sync\|backup'

# Extract that section
curl -sL https://raw.githubusercontent.com/awesome-selfhosted/awesome-selfhosted/master/README.md \
  | sed -n '<start_line>,<end_line>p'
```

### 3. Cross-Reference

Check GitHub stars, recent commits, and Reddit (r/selfhosted) for real-world sentiment.

### 4. Evaluate on These Axes

| Criterion | What matters |
|-----------|-------------|
| **Stars & activity** | 1k+ = active. 10k+ = established. 30k+ = category-defining. |
| **Docker support** | One-liner deploy availability |
| **Mobile apps** | Native or web-wrapper for phone-ecosystem replacements |
| **Resource footprint** | RAM, disk, DB dependency. Budget across the full stack. |
| **Backup ease** | Files vs database — can you snapshot it? |
| **Project maturity** | 5+ years active = stable. 2-3 years = fast iteration. |
| **Hardware requirements** | GPU needed? Dedicated DB? CPU features for transcoding? |

### 5. Infrastructure-Aware Evaluation

Cross-reference against the user's actual stack:
- What server hardware? CPU for transcoding, RAM for container density
- What's already running? Avoid duplicate categories
- Storage tiers: DB services on fast storage, bulk media on parity-protected

### 6. Present as Table

| Product | Replaces | Stars | Recommendation |
|---------|----------|-------|---------------|
| Vaultwarden | Bitwarden | ⭐ 40k+ | 🏆 Winner — ~10MB, Bitwarden-compatible |
| Immich | Google Photos | ⭐ 55k+ | 🏆 Winner — fastest-growing, excellent mobile apps |
| Jellyfin | Plex | ⭐ 37k+ | 🏆 Winner — 100% free, HW transcoding |

### 7. Order by Value-to-Effort Ratio

Simple services first (AdGuard, Vaultwarden — 5-min install), then larger ones (Immich — needs Postgres+Redis).

## Key Considerations

- **Immich** is the most active self-hosted project in 2025 — default pick for photos
- **Vaultwarden** runs in ~10MB — the go-to password manager
- **Jellyfin** is the de-facto Plex alternative — no paywalls
- **Syncthing** is P2P-only (no server needed) — excellent for folder sync
- **Nextcloud** is the jack-of-all-trades but can be heavy
- **Email self-hosting is the hardest category** — deliverability (IP reputation, reverse DNS) is the real challenge

## Related

- awesome-selfhosted — the definitive list
- r/selfhosted — real user experiences
- Docker Hub / community app stores — for quick install options

## Pitfalls

- **Don't over-recommend** — the user may be better off on a hosted plan for categories where self-hosting is hard (email, monitoring)
- **Check duplicate categories** — don't recommend a note-taking app if the user already runs a Nextcloud with Notes
- **Resource budget matters** — 32GB RAM can run ~10 services comfortably. Know the user's ceiling
- **GPU is a multiplier** — media services without HW transcoding use significantly more CPU and struggle with multiple streams
