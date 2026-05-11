# Self-Hosted Alternatives Research Methodology

A systematic approach to finding, evaluating, and recommending self-hosted replacements for commercial SaaS products.

## Overview

When considering replacing a commercial service (Google Photos, Dropbox, Spotify, etc.) with a self-hosted alternative, the challenge isn't finding options — it's evaluating them against your specific infrastructure and requirements. This methodology provides a structured, repeatable process.

## Primary Source

**[awesome-selfhosted](https://github.com/awesome-selfhosted/awesome-selfhosted)** (290k+ stars) — the definitive curated list of self-hosted software. Every hunt starts here.

## Methodology

### Step 1: Identify the Category

What type of service are you replacing?
- Photo storage → Immich, Photoprism
- File sync → Nextcloud, Syncthing, Seafile
- Password management → Vaultwarden
- Media streaming → Jellyfin
- Note-taking → Outline, Trilium
- DNS/ad blocking → AdGuard Home, Pi-hole
- Analytics → Plausible, Matomo
- Email → Mailcow, Mailu
- And many more...

### Step 2: Scrape the List

Pull the relevant section from awesome-selfhosted's README:

```bash
# Find the section line numbers
curl -sL https://raw.githubusercontent.com/awesome-selfhosted/awesome-selfhosted/master/README.md \
  | grep -n '^### ' | grep -i 'photo\|media\|password\|sync\|backup'

# Then extract that section's content
curl -sL https://raw.githubusercontent.com/awesome-selfhosted/awesome-selfhosted/master/README.md \
  | sed -n '<start_line>,<end_line>p'
```

### Step 3: Evaluate on Multiple Axes

For each candidate, assess:

| Axis | What to check |
|------|---------------|
| **GitHub stars & activity** | 1k+ = active. 10k+ = established. 30k+ = category-defining. Check recent commit dates, not just stars. |
| **Docker support** | One-liner deploy matters. Check for `docker run` or `docker-compose.yml` in README. |
| **Mobile apps** | Essential for phone-ecosystem replacements (photos, passwords, notes). Native vs web wrapper? |
| **Resource footprint** | RAM, disk, DB dependency (Postgres vs SQLite vs none). Budget across the full stack. |
| **Backup strategy** | Does it store data in files or a DB you can snapshot? |
| **Project maturity** | 5+ years active = stable but boring. 2-3 years with meteoric growth = best-in-class but fast iteration. |
| **Dependencies** | What does it need? Dedicated DB? Redis? GPU for transcoding? |
| **Authentication** | Built-in auth? OIDC/LDAP? Can it integrate with an existing SSO? |

### Step 4: Cross-Reference Against Your Infrastructure

The best option depends on what you already run:

- **Running a NAS?** Can it deploy as a Docker container? Does your NAS support community app stores?
- **Already have a reverse proxy?** Validate integration (subpath vs subdomain, ports).
- **Already have a database server?** Can the candidate reuse existing Postgres/MariaDB, or is a new instance needed?
- **GPU available?** Media services (Jellyfin, Immich) benefit enormously from hardware transcoding.
- **Cache tier?** DB-heavy services should go on fast storage (NVMe) while bulk media goes on parity-protected storage.

### Step 5: Check Real-World Sentiment

- **Reddit r/selfhosted** — search for candid user experiences
- **GitHub Issues/Discussions** — check for unresolved pain points
- **Recent blog posts** — migration guides often reveal trade-offs the docs don't

### Step 6: Present as a Table

Structure recommendations as:

| Product | Replaces | Stars | Recommendation |
|---------|----------|-------|---------------|
| Vaultwarden | Bitwarden/1Password | ⭐ 40k+ | 🏆 Winner — drops in as Bitwarden-compatible server, ~10MB RAM |
| Immich | Google Photos | ⭐ 55k+ | 🏆 Winner — fastest-growing self-hosted project, excellent mobile apps |
| Jellyfin | Plex/Emby | ⭐ 37k+ | 🏆 Winner — 100% free, no paywalls, hardware transcoding |

### Step 7: Order by Value-to-Effort Ratio

When recommending multiple services, order them by how much value they deliver relative to setup complexity:

1. **AdGuard Home or Vaultwarden** — 5-minute install, immediate daily value
2. **Jellyfin** — single container, big quality-of-life improvement
3. **Immich** — needs Postgres + Redis, more setup but best-in-class result
4. **Nextcloud** — jack-of-all-trades but heavy (PHP, DB, Redis, config)

## Hard Categories

Some categories are harder than others:

| Category | Difficulty | Reason |
|----------|-----------|--------|
| **Password management** | Easy | Vaultwarden is a single binary, ~10MB, works immediately |
| **Media streaming** | Medium | Needs GPU passthrough for transcoding, client support varies |
| **Photo backup** | Medium | Needs mobile apps, ML features (face recognition) need GPU or CPU |
| **File sync** | Medium | Nextcloud is heavy; Syncthing is lighter but P2P-only |
| **Email** | Hard | Deliverability is the challenge, not the software. IP reputation, reverse DNS, spam filtering are significant operational burdens. Consider hybrid (self-host frontend + SMTP relay). |

## Related Resources

- [awesome-selfhosted](https://github.com/awesome-selfhosted/awesome-selfhosted) — the definitive list
- [r/selfhosted](https://reddit.com/r/selfhosted) — real user experiences
- [Docker Hub](https://hub.docker.com) — container availability
