# UA LabSign Integration in Hostinger VPS Deployment Guide Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create an updated Hostinger VPS Deployment Guide in the current conversation's brain directory, integrating UA LabSign configuration details across all sections.

**Architecture:** Read the existing guide from the old brain directory, construct the updated markdown content incorporating UA LabSign (including tables, ports, environment variables, Nginx, PM2, and Let's Encrypt), and save it as an artifact in the current brain directory.

**Tech Stack:** Markdown, Git

## Global Constraints
* Absolute file paths must be used.
* The guide must include exact configuration blocks for UA LabSign.

---

### Task 1: Generate Updated Hostinger VPS Deployment Guide

**Files:**
- Create: `C:\Users\AJ\.gemini\antigravity-cli\brain\1b7c74e6-d2e6-4979-8bac-d05e1115a9c8\hostinger_vps_deployment_guide.md`
- Source: `C:\Users\AJ\.gemini\antigravity-cli\brain\02ea9853-f1f7-4c55-a6b7-29b3b76d52ed\hostinger_vps_deployment_guide.md`

**Interfaces:**
- Consumes: Existing guide file and the UA LabSign specifications.
- Produces: The final complete `hostinger_vps_deployment_guide.md` artifact.

- [ ] **Step 1: Read the source guide file**
  Verify we have access and can read the entire source file.
  
- [ ] **Step 2: Prepare the updated Markdown content**
  Merge the details of UA LabSign into all relevant sections:
  1. Section 1 (Inventory table): Add Row #7 with Subdomain `labsign.ua-cit.com`, Port `8007`, Backend `Next.js (fullstack)`, Frontend `Next.js (SSR)`, DB `Postgres (Neon)`.
  2. Section 2 (DNS table): Add subdomain `labsign` with VPS IP A-record.
  3. Section 5 (Web Directory): Add `sudo mkdir -p /var/www/labsign/app`.
  4. Section 6 (App Guides): Add APP 7: UA LabSign (Port 8007) Next.js setup with standard deployment instructions, complete `.env` block containing:
     - `DATABASE_URL` (Postgres on Neon)
     - `UPSTASH_REDIS_REST_URL`
     - `UPSTASH_REDIS_REST_TOKEN`
     - `GOOGLE_CLIENT_ID`
     - `GOOGLE_CLIENT_SECRET`
     - `PUSHER_APP_ID`
     - `PUSHER_KEY`
     - `PUSHER_SECRET`
     - `NEXT_PUBLIC_PUSHER_CLUSTER`
     - `GEOFENCE` placeholders
     And complete `ecosystem.config.js` block with PM2 settings.
  5. Section 8 (Nginx configs): Add Nginx server block for `labsign.ua-cit.com` proxying to `127.0.0.1:8007`. Add symlink commands.
  6. Section 9 (SSL): Add `-d labsign.ua-cit.com` to the certbot command.
  7. Section 10 (Google OAuth): Add origins and authorized redirect URLs.
  8. Section 11 (Deploy Scripts): Add `/var/www/labsign/deploy.sh` script block.
  9. Section 12 (Routing Graph): Update ASCII Nginx routing graph.

- [ ] **Step 3: Write the updated guide file**
  Save the file to `C:\Users\AJ\.gemini\antigravity-cli\brain\1b7c74e6-d2e6-4979-8bac-d05e1115a9c8\hostinger_vps_deployment_guide.md`.

- [ ] **Step 4: Verify the artifact exists and is formatted correctly**
  Verify the file content is complete, clear, and doesn't contain placeholders.
