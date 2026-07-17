# Design Spec: Include UA LabSign in Hostinger VPS Deployment Guide

## 1. Overview
The goal is to update the Hostinger VPS KVM 8 multi-app deployment guide (`hostinger_vps_deployment_guide.md`) to include a 7th application: **UA LabSign**.

## 2. UA LabSign Tech Stack & Requirements
* **Frontend**: Next.js
* **Backend**: Next.js (Unified fullstack app run via PM2)
* **Database**: Postgres on Neon
* **Third Party Services**:
  * Upstash Redis (Rate limiting / Caching)
  * Google Auth (Authentication OAuth 2.0)
  * Geofence (Location validation)
  * Pusher (Real-time updates)

## 3. Network & Infrastructure Configuration
* **Subdomain**: `labsign.ua-cit.com`
* **Port**: `8007`
* **Local DB Setup**: None (using remote Neon Postgres database)
* **Process Management**: PM2 cluster mode (running fullstack Next.js client/server)
* **Reverse Proxy**: Nginx block listening on port 80/443 redirecting to `127.0.0.1:8007`

## 4. Required Modifications to Guide
1. **Section 1 (Inventory)**: Add Row #7 to the table.
2. **Section 2 (DNS)**: Add the `labsign` DNS A record.
3. **Section 5 (Web Directory)**: Add directory creation command `/var/www/labsign/app`.
4. **Section 6 (App Guides)**: Add APP 7 Next.js detailed deployment steps, `.env` structure (with Neon Postgres, Upstash, Google, Pusher, and Geofence keys), and PM2 configuration.
5. **Section 8 (Nginx)**: Add `sites-available/labsign` config and symlink creation instructions.
6. **Section 9 (SSL)**: Add `-d labsign.ua-cit.com` to the Let's Encrypt Certbot command.
7. **Section 10 (Google OAuth)**: Add callback URL `https://labsign.ua-cit.com/api/auth/google/callback/`.
8. **Section 11 (Scripts)**: Add deployment shell script `deploy.sh`.
9. **Section 12 (Diagram)**: Add row for `labsign.ua-cit.com` (Port 8007) in Nginx routing graph.
