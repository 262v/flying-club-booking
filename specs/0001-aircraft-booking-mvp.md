# Flying Club Booking — Requirements and Design Spec

| | |
|---|---|
| **Status** | Draft v0.3, ready for engineering review |
| **Date** | 2026-11-21 |
| **Product owner** | Bob McCarter (has all decision rights; see `intent/0001-aircraft-booking-mvp.md`) |
| **Inputs** | `intent/0001-aircraft-booking-mvp.md`, `docs/design.md`, `docs/proposed-stack.md` |
| **Audience** | The engineer(s) building the site; Bob, as the person who approves it |

**Changes in v0.2 (2026-11-21):**
- The admin role is now a separate flag from the officer role (D-7).
- Bob's decision on cloud order is recorded: deploy to AWS first, then
  rewrite the provider-specific parts for Google Cloud later (D-13).

**Changes in v0.3 (2026-11-21):**
- Authentication uses **Amazon Cognito**, with email codes and "Sign in with
  Google" (D-2). Bob accepts this AWS-specific dependency.
- C-6 (third-party brand icons) is removed, along with the "no third-party
  brand icons" rule in this spec.
- C-8: the club is a legal non-profit, so FullCalendar Premium is an option.
- The frontend is **Vite + React + TypeScript**, with TanStack Router and
  TanStack Query (§9.5).

**How to read this spec.** The requirements use MUST, SHOULD and MAY in their
usual RFC 2119 sense. IDs work like this:

- `FR-` functional requirement
- `NFR-` non-functional requirement
- `SEC-` security requirement
- `UX-` user experience and design requirement
- `C-` area of concern or policy conflict (§20)
- `D-` decision that Bob still has to confirm (§5)

Where this spec decides something the intent left open, the text says so and
links to a `D-` item. Engineering can start on those defaults now. Bob can
reverse any of them.

---

## Contents

1. [Summary](#1-summary)
2. [Standards applied and their sources](#2-standards-applied-and-their-sources)
3. [Scope and phasing](#3-scope-and-phasing)
4. [Users, roles and permissions](#4-users-roles-and-permissions)
5. [Decisions on the intent's open questions](#5-decisions-on-the-intents-open-questions)
6. [Functional requirements](#6-functional-requirements)
7. [Non-functional requirements](#7-non-functional-requirements)
8. [UX and visual design](#8-ux-and-visual-design)
9. [Architecture](#9-architecture)
10. [Data model](#10-data-model)
11. [API](#11-api)
12. [Background jobs](#12-background-jobs)
13. [Email and calendar integration](#13-email-and-calendar-integration)
14. [Security design](#14-security-design)
15. [Privacy and data handling](#15-privacy-and-data-handling)
16. [Observability, backups and operations](#16-observability-backups-and-operations)
17. [Infrastructure, environments and CI/CD](#17-infrastructure-environments-and-cicd)
18. [Testing strategy](#18-testing-strategy)
19. [Cost estimate](#19-cost-estimate)
20. [Areas of concern and policy conflicts](#20-areas-of-concern-and-policy-conflicts)
21. [Accepted changes to docs/design.md](#21-accepted-changes-to-docsdesignmd)
22. [Acceptance criteria by phase](#22-acceptance-criteria-by-phase)
23. [Appendix A: contrast measurements](#appendix-a-contrast-measurements)
24. [Appendix B: external facts checked](#appendix-b-external-facts-checked)

---

## 1. Summary

The club has about 40 members, up to about 50, and two airplanes. It books
them on bookourplane.com, a free third-party site that has a single outside
maintainer. This project replaces that site with one Bob controls. The new
site is a mobile-first web app built from these parts:
- a Python (FastAPI) API in a container on AWS Lambda
- PostgreSQL
- Amazon Cognito for sign-in
- a static Vite + React frontend It must cost no more than $5 a
month and must be able to move to Google Cloud later.

The first trial version (Phase 0) is deliberately small: members log in, see
both airplanes' schedules, book an open slot, and cancel their own booking.
The database itself guarantees that an airplane can't be double-booked.
Confirmation emails, reminders, instructors, the directory, documents and
full administration follow one feature at a time (§3).

The spec is designed to meet every constraint in the intent. Where
constraints, policies or goals pull against each other, §20 lists the area
and how this spec handles it. There are nine such areas. The most important
are:

- **C-1, portability:** the stack uses AWS-only services, including Cognito,
  which Bob has accepted. They work against the requirement that the site can
  move providers.
- **C-2, dependencies:** "free hosting" creates new third-party dependencies
  of the same kind the project is trying to escape.
- **C-3, trial:** running two booking systems side by side during the trial
  creates a risk of double-booking between them.
- **C-4, directory:** a member directory with no opt-out conflicts with a
  privacy-by-default baseline.

---

## 2. Standards applied and their sources

You asked for the spec to follow the club's brand guidelines, security
policies and UX standards, using the skills available. **No skill or
installed plugin covering brand guidelines, security policy or UX standards
is available in this environment.** I checked the installed skills, the
synced skill manifest and the enabled plugins. The available skills cover
document formats, artifacts, data visualisation and code review. None of
them holds club or organisational policy. So this spec uses the following
sources, and it does not invent policy text:

| Area | Source used | Notes |
|---|---|---|
| Brand and visual language | `docs/design.md` (in the repo) | This is the authoritative brand and design source for this project. No corporate brand is applied: this is a club project, and `design.md` forbids imitating another company's branding. |
| UX standards | `docs/design.md`, plus **WCAG 2.2 Level AA** | `design.md` says "WCAG AA" without a version. This spec pins it to 2.2, the current version. |
| Security | **OWASP ASVS 5.0, Level 1 baseline.** Level 2 controls apply to authentication, session management, access control and personal data. OWASP Top 10 is used as a threat checklist. Security constraints from the intent also apply: login only, secrets out of the repo, Bob owns the accounts. | Level 2 controls are applied where the site holds personal data (the directory). |
| Privacy | Data-minimisation and least-privilege principles; the intent's explicit directory rule | No regulation is named in the intent. See C-4. |

**Action for Bob:** if the club or an employer has written brand, security or
UX policies that should govern this project, add them to the repo, or install
them as skills, and ask for this spec to be checked against them. Until then,
§20 judges conflicts only against the sources above.

---

## 3. Scope and phasing

The intent says to start with a basic site and then add features one at a
time in an order Bob chooses. The phases below are an order of **dependency**,
not a schedule. Phases 2 to 6 can be done in any order after Phase 1, except
where a phase lists a dependency.

| Phase | Name | Contents | Depends on |
|---|---|---|---|
| **0** | Trial (minimum usable site) | Login. Both aircraft's schedules. Book and cancel your own booking. Database-enforced no-overlap rule. Admins can invite and remove members (basic). Seed script for trial accounts. **Email sending: SES identity, DKIM/SPF/DMARC, SMTP sender and outbox.** Sign-in and invitations depend on these. Infrastructure, CI/CD, backups, observability. | none |
| 1 | Booking confirmation email | Confirmation, cancellation and change emails with a `.ics` file and "Add to Google Calendar" and "Add to Outlook" links | 0 |
| 2 | Reminders | Email reminder 24 hours before each booking (scheduled job) | 1 |
| 3 | Instructors | Choose an instructor when booking. Instructor availability. Instructor notification email. | 0 (emails need 1) |
| 4 | Member directory | Search and view name, email and phone | 0 |
| 5 | Club documents | Officers upload minutes and the charter; members read them | 0 |
| 6 | Full administration | Manage aircraft and roles, cancel any booking, audit log view, aircraft unavailability blocks, bulk invite | 0 |

**Why Phase 0 includes email sending.** Cognito sends every sign-in code by
email (D-2), through the club's own SES setup. So the email path (§13) must work for the trial,
even though *booking* emails arrive in Phase 1. SES sandbox mode is
acceptable for the trial if each of the 5–10 trial members' addresses is
verified in SES. Production access is required before cutover.

**Why Phase 0 includes cancel and basic member admin.** The intent's trial list
is "log in, see the two airplanes' calendars, and book without
double-booking". A trial where members can't cancel a mistaken booking can't
be used. Login can't work without a way to create accounts. Both are the
smallest additions that make the trial work (D-1, D-6).

### 3.1 Out of scope

These are out of scope as the intent lists them. Engineering MUST NOT build
them, and the design MUST NOT make them impossible later.

- Billing, payments and dues
- Currency, medical and checkout gating
- Accounting
- Hobbs logging, maintenance-due tracking and weather
- Multi-club support

The weather and Hobbs features in `docs/design.md` and
`docs/proposed-stack.md` are handled in C-5 and §21.

---

## 4. Users, roles and permissions

### 4.1 Role model

Roles are **three independent attributes on a member**, not separate account
types:

- `is_instructor`: members can choose this person when booking. They get
  nothing else.
- `is_officer`: the person holds a club office. On the site, that means they
  can **upload and manage club documents**.
- `is_admin`: the person does **day-to-day site administration**. That covers
  members, roles, aircraft, unavailability blocks, cancelling any booking,
  settings and the audit log.

The flags are **fully independent** (D-7, Bob's decision). Being an officer
doesn't make someone an admin, and an admin doesn't have to be an officer.
The site MUST NOT link the two flags in any way: no database constraint, no
default, and no UI rule that sets or clears one when the other changes.

`status` is one of `invited`, `active` or `removed`. `invited` and `active`
members can sign in, and an invited member becomes active on first sign-in
(FR-A-6). `removed` members can't sign in.

### 4.2 Permissions matrix

The server MUST enforce every cell in this table (SEC-AC-1). Hiding something
in the UI is not access control.

| Capability | Member | Instructor | Officer | Admin |
|---|:-:|:-:|:-:|:-:|
| View both aircraft's schedules, including who booked | ✓ | ✓ | ✓ | ✓ |
| Create a booking for yourself | ✓ | ✓ | ✓ | ✓ |
| Edit or cancel **your own** future booking | ✓ | ✓ | ✓ | ✓ |
| Edit or cancel **anyone's** booking (reason required, audited, owner notified) | | | | ✓ |
| Be selected as the instructor on a booking | | ✓ | | |
| View the member directory | ✓ | ✓ | ✓ | ✓ |
| Edit your own name and phone number | ✓ | ✓ | ✓ | ✓ |
| Read club documents | ✓ | ✓ | ✓ | ✓ |
| Upload, rename or delete club documents | | | ✓ | |
| Invite (one at a time or in bulk), deactivate or reactivate members; edit any member's details | | | | ✓ |
| Set or clear `is_instructor`, `is_officer` and `is_admin` | | | | ✓ |
| Add, edit or retire aircraft | | | | ✓ |
| Block an aircraft as unavailable (maintenance) | | | | ✓ |
| Edit club settings | | | | ✓ |
| View the audit log and members flagged "email undeliverable" | | | | ✓ |

The columns add up: a member with several flags gets every capability those
flags grant. For example, an officer who is also an admin can do everything
in both columns.

**Lock-out protection:** the system MUST refuse any action that would leave
zero active **admins**. Bob can always restore an admin with the maintainer
command `python -m app.cli grant-admin <email>`, run against the database.
No such web endpoint exists.

**Members see who booked.** All members can see the booker's name on the
schedule. This matches how the club works today, and the directory is open to
members anyway.

---

## 5. Decisions on the intent's open questions

Each item below is a **default that engineering can build now**. Bob has
decision rights and should confirm or change each one. The table lists them
in the order they block work.

| ID | Question (from the intent) | Recommended default | Why |
|---|---|---|---|
| **D-1** | Who adds and removes members? | **Admins invite members by email**, and invited members activate on their first login. There is no self-signup. For the trial, Bob runs a seed script to invite volunteers. | Only members can get in. Self-signup with approval adds a queue for admins to work through, and the club has about 50 people. |
| **D-2** | How do members log in? | **Amazon Cognito** (Essentials plan) with two sign-in methods: a **one-time code by email** (passwordless) and **"Sign in with Google"**. Passwords are not enabled. Sessions last 30 days and renew while in use. **Decided by Bob on 2026-11-21**, accepting that Cognito is AWS-specific (C-1). | A managed identity service means the club isn't running its own sign-in security code. Members who use Google sign in with one tap. Others get a code by email. Cognito's free tier covers 10,000 monthly active users with no end date (Appendix B). Leaving passwords off keeps the lock-in small: Cognito can't export password hashes, but with no passwords there are none to lose, so a later move needs no password resets (C-1). Passkeys MAY be added later; Cognito Essentials supports them. |
| **D-3** | Who marks someone as an instructor, officer or admin? | Any admin, through the admin screens. Every change is written to the audit log. | The intent says admins handle day-to-day administration. |
| **D-4a** | Is the instructor emailed when someone books with them? | **Yes.** They get the same confirmation, change and cancellation emails as the booker. | Without notice, the instructor may not know about the flight. |
| **D-4b** | Can an instructor be booked on both airplanes at the same time? | **No.** The database enforces this the same way it stops an airplane being double-booked. | Otherwise one person could be booked into two cockpits at once. Strictly this is a second booking rule. The intent states a single rule but lists instructor overlap as an open question, so this needs Bob's confirmation. |
| **D-4c** | Can members see whether an instructor is free? | **Yes.** The instructor picker shows each instructor's conflicts for the chosen time, inline. | Follows `design.md`: "Conflicts are shown inline before submission." |
| **D-5** | Cancellation and change emails, and calendar updates? | **Yes, send both.** Emails include an updated `.ics` file (same UID, higher SEQUENCE, `METHOD:CANCEL` for cancellations). | Calendars that imported the `.ics` file update themselves. Entries added through the Google or Outlook link can't be updated remotely, and the email tells the member this (C-7). |
| **D-6** | Can an airplane be marked unavailable for maintenance? | **Yes, in Phase 6, by any admin.** If the head of maintenance should do this, an admin grants them the admin flag. A block is stored as a booking with `kind = 'maintenance'`, so the same no-overlap constraint applies. If the block overlaps existing bookings, the admin sees them listed and must cancel them, with members notified, before the block saves. | Keeps the role model simple. One constraint covers both cases. Nothing gets silently overwritten. |
| **D-7** | Is every officer an admin? | **No. These are two independent flags** (`is_officer`, `is_admin`). Officers manage documents. Admins administer the site. A person can hold either flag, both, or neither. Admins **don't have to be officers**, and officers aren't automatically admins. | **Decided by Bob on 2026-11-21:** split the flags and treat them as separate. This replaces the intent's line "any officer can be an admin". |
| **D-8** | Trial size and how members are chosen | Bob picks 5 to 10 volunteers. Choose a mix of phone-only users, instructors, at least one officer and at least one admin. | Covers every role and the mobile-first use case. |
| **D-9** | Do the old and new sites run side by side? | **Yes, but bookourplane.com stays the official schedule** until cutover. The trial site shows a permanent banner saying so. Trial users book on bookourplane.com too, or use the trial with test bookings only. | Two live schedules for the same airplanes can double-book each other (C-3). |
| **D-10** | Does switching the whole club need a vote? | This is outside the spec's authority. It is for the officers and the club's charter. The spec only provides a **cutover checklist** (§16.5). | Bob has decision rights over the project, not over club governance. |
| **D-11** | What happens to removed members' data? | Deactivate immediately: revoke all sessions and remove them from the directory. Their future bookings are cancelled and they are notified. After **90 days**, clear their phone number and replace their email with a unique placeholder (`removed+<member-uuid>@invalid`, which satisfies the `UNIQUE` constraint). Their name stays on past bookings for the club's records. | Limits how long personal data is kept (§15). |
| **D-12** | Booking time steps | The UI offers **15-minute steps**. The API accepts any whole minute. Bookings can't **end** in the past. | Not a booking rule, just a sensible input default and data validation. Flagged so Bob can confirm it doesn't count as a "limit". |
| **D-13** | Which cloud first? *(Bob's decision, 2026-11-21)* | **Deploy to AWS first.** Later, Bob will rewrite the provider-specific parts to run on Google Cloud. | **Decided by Bob on 2026-11-21.** A Google Cloud-first design was evaluated the same day and set aside. This matches the intent ("AWS first… may move to Google Cloud later"), so `intent/0001-aircraft-booking-mvp.md` needs no change. Because a rewrite is planned, the portability seams in §7.3 are firm requirements, not just good practice. C-1 lists the prep work and what the Google Cloud rewrite will involve. |

---

## 6. Functional requirements

Each requirement is tagged with the phase that introduces it.

### 6.1 Authentication and accounts

- **FR-A-1 (P0):** The sign-in screen offers two ways in: **"Continue with
  Google"**, and an email field that sends a one-time code. Both go through
  Amazon Cognito (D-2).
- **FR-A-2 (P0):** Email code. A visitor enters an email address. If it
  belongs to an `invited` or `active` member, Cognito emails a one-time code.
  The response is identical whether or not the email belongs to a member.
  Cognito's "prevent user existence errors" setting is on, and the site's
  own response is always 202. Cognito sets the code's length, expiry and
  wrong-attempt limit (Appendix B).
- **FR-A-3 (P0):** Google. Pressing "Continue with Google" goes through
  Cognito to Google and back. Sign-in succeeds only if all of these hold:
  - Google reports the email address as verified.
  - The address matches an `invited` or `active` member.
  - The member has no other Google account already linked.

  On first use, the Google identity is linked to that member (§10). Anyone
  else is refused with "This Google account isn't a club member. Ask an
  admin to invite you."
- **FR-A-4 (P0):** There is no self-signup. Only admins create accounts
  (FR-ADM-1). That holds for Google too: an unknown Google account never
  creates a user.
- **FR-A-5 (P0):** Sessions last 30 days and renew while in use, with an
  absolute maximum of 90 days. A member can sign out of this device or of all
  devices.
- **FR-A-6 (P0):** Invited members become `active` the first time they sign
  in, by either method. The invitation email (FR-ADM-1) links to the sign-in
  page with the email address filled in, and explains both options.
- **FR-A-7 (P0):** A member can edit their own display name and phone number.
  Changing an email address is an admin action (D-1). It updates the member
  row and the Cognito user together.

### 6.2 Schedule and booking

- **FR-B-1 (P0):** A signed-in member sees a **day view** with one horizontal
  timeline strip per active aircraft (`design.md`, "Aircraft availability").
  The strip shows booked blocks with the booker's name, the instructor if
  there is one, and maintenance blocks. Members can move to the previous or
  next day and jump to a date.
- **FR-B-2 (P0):** Members also get a **list view**: upcoming bookings for a
  chosen aircraft or for all aircraft. This is the accessible alternative to
  the timeline (UX-A-5) and also suits small screens.
- **FR-B-3 (P0):** A **"My bookings"** view lists the member's own upcoming
  bookings. On Home, the next one is shown as the dominant card.
- **FR-B-4 (P0):** Tapping an open slot, or choosing "Book", opens the booking
  sheet. It has these fields:
  - aircraft
  - date
  - start time
  - end time
  - optional instructor (P3)
  - optional notes, up to 500 characters, with a label saying that all
    members can see them

  A booking can cover several days. There is no maximum length.
- **FR-B-5 (P0):** As the member edits the times, the sheet shows any
  conflicts **before** they submit. The server is still the final authority:
  if two members submit overlapping bookings at the same moment, exactly one
  succeeds. The other sees a clear message with the conflicting booking, and
  their entries stay in the form.
- **FR-B-6 (P0):** Booking rules are exactly these:
  - An aircraft can't have overlapping confirmed bookings or maintenance
    blocks.
  - With D-4b, an instructor can't be on two overlapping bookings.
  - `end > start`.
  - `end > now`.

  Intervals are half-open: a booking ending at 10:00 doesn't conflict with
  one starting at 10:00. There are **no** limits on length, advance booking
  or weekends.
- **FR-B-7 (P0):** A member can cancel their own booking any time before it
  ends. A cancelled booking disappears from the schedule but is kept in the
  database with `status = 'cancelled'`.
- **FR-B-8 (P1):** A member can change the times, aircraft or instructor of
  their own future booking. The same conflict rules apply. The booking keeps
  its ID, so calendar updates keep working. Changing the start time resets
  `reminder_state` to `pending` and sets `times_set_at = now()`, so the
  reminder rule in FR-N-3 applies again to the new time.
- **FR-B-9 (P6):** An admin can cancel or edit any booking. They must give a
  reason, and the action is recorded in the audit log and emailed to the
  booker and the instructor.
- **FR-B-10 (P0):** All times are shown in the **club's local time zone**, in
  24-hour format with tabular numerals (`design.md`). The time zone is a club
  setting, not the browser's zone, so a member travelling elsewhere still
  sees field-local times. When the browser's zone differs, the UI shows the
  zone abbreviation.

### 6.3 Instructors (P3)

- **FR-I-1:** The booking sheet offers an optional instructor picker that
  lists active members with `is_instructor = true`.
- **FR-I-2:** For the chosen time, the picker marks instructors who already
  have a booking as unavailable. It uses a text label, not color alone. A
  member can't select an unavailable instructor.
- **FR-I-3:** Instructors appear on the booking in the timeline and in emails.
- **FR-I-4:** Instructors can't book themselves as their own instructor.

### 6.4 Notifications (P1, P2)

- **FR-N-1 (P1):** Email is sent to the booker and the instructor when a
  booking is created, changed or cancelled. That includes cancellations by
  admins and cancellations caused by removing a member (§13).
- **FR-N-2 (P1):** Creation and change emails include an `.ics` attachment and
  links titled "Add to Google Calendar" and "Add to Outlook".
- **FR-N-3 (P2):** A reminder email goes out about 24 hours before each
  confirmed booking's start. If the booking was made less than 24 hours
  before the start, no reminder is sent, because the confirmation covers it.
  "Made" here means when the current times were set, so a rescheduled
  booking is judged by its latest change (FR-B-8). The exact timing window
  is in §12.
- **FR-N-4 (P1):** A failed send MUST NOT fail the booking. The system retries
  failed emails (§12) and shows Bob failures that stay stuck (§16).
- **FR-N-5 (P1):** Members can't turn off booking emails. These are
  transactional emails. Bob may add a preference later.

### 6.5 Member directory (P4)

- **FR-D-1:** A signed-in member can search by name and see each active
  member's name, email, phone and roles (instructor, officer or admin).
  Email and phone appear as `mailto:` and `tel:` links.
- **FR-D-2:** Members can't hide their entry. The intent says "being listed is
  part of membership". The privacy controls in §15 apply.
- **FR-D-3:** There is no bulk export, CSV download or "copy all emails" for
  members. Search returns at most 50 results per request.
- **FR-D-4:** Removed members disappear from the directory immediately.

### 6.6 Club documents (P5)

- **FR-DOC-1:** An **officer** can upload a document with a title and a category:
  Minutes, Charter or Other. A meeting date is optional and applies to
  minutes.
- **FR-DOC-2:** Allowed file types are **PDF only** at first, up to 25 MB.
  More types can be added in a later phase (see SEC-F-1).
- **FR-DOC-3:** Any signed-in member can list documents and download them.
  Lists are newest first and can be filtered by category.
- **FR-DOC-4:** An officer can rename or delete a document. A deleted document
  is hidden, then purged from storage after 30 days.

### 6.7 Administration (admins; P0 basic, P6 full)

Every task in this section MUST be possible through the site with no
technical skills (NFR-OPS-1). Every capability in this section needs
`is_admin`.

- **FR-ADM-1 (P0):** An admin can invite a member by entering their name,
  email and optional phone. The member receives an invitation email.
- **FR-ADM-1b (P6, needed before cutover):** **Bulk invite.** An admin pastes a list
  with one line per member (`Name, email, phone`) or uploads a CSV. Before
  sending, the site shows a preview with each line validated: duplicates,
  bad emails, and existing members are flagged. The intent's cutover has
  about 50 members creating accounts at once, and entering them one at a
  time isn't acceptable for non-technical admins.
- **FR-ADM-2 (P0):** An admin can deactivate a member. The effects are:
  - all of the member's sessions are revoked;
  - their future bookings are cancelled and the affected people are emailed;
  - they are removed from the directory.

  An admin can also reactivate a member.
- **FR-ADM-3 (P6):** An admin can set or clear the instructor, officer and
  admin flags. The lock-out rule in §4.2 applies.
- **FR-ADM-4 (P6):** An admin can add an aircraft or edit it (tail number,
  type, display name). An aircraft with bookings can only be retired, not
  deleted. Retired aircraft are hidden from booking.
- **FR-ADM-5 (P6):** An admin can create an unavailability block (D-6).
- **FR-ADM-6 (P6):** An admin can edit club settings: club name, time zone,
  home airport identifier, and the email sender display name.
- **FR-ADM-7 (P6):** An admin can view the audit log, filtered by date and by
  actor. An admin can also see members whose email bounced.
- **FR-ADM-8 (P0):** Every admin action, every officer document action, and
  every booking create, change or cancel writes an audit event (§10).

---

## 7. Non-functional requirements

### 7.1 Reliability and performance

| ID | Requirement |
|---|---|
| NFR-R-1 | **Availability target: 99.5% a month** for the booking flow, measured by an external check. That is about 3.6 hours of downtime a month. A higher target isn't believable with one volunteer maintainer and free-tier services. |
| NFR-R-2 | **The site runs unattended.** Nothing routine needs Bob, including certificate renewal, log rotation, session cleanup and backups. |
| NFR-R-3 | Warm requests respond in under 500 ms at p95. After idle, the first request MAY take up to about 5 s because of Lambda and Neon cold starts (C-2). The UI MUST show a loading state within 100 ms so that a cold start looks like a wait, not a failure. |
| NFR-R-4 | The double-booking guarantee holds when many requests run at once. It is enforced by a database constraint, not by application code (§10.2). |
| NFR-R-5 | Recovery objectives: **RPO 24 hours** (nightly logical backup to storage the club owns, plus Neon's own restore window) and **RTO 4 hours**, assuming Bob is available (§16.3). |
| NFR-R-6 | When the email provider is down, booking still works and the emails go out later. |

### 7.2 Cost

| ID | Requirement |
|---|---|
| NFR-C-1 | Total monthly cost is **≤ $5**, including the domain and DNS. Free is preferred (§19). |
| NFR-C-2 | An AWS Budgets alert emails Bob at $3 (warning) and $5 (limit). |
| NFR-C-3 | No always-on compute: no RDS, NAT gateway, ALB or provisioned concurrency. |

### 7.3 Portability (AWS first, may move to GCP)

| ID | Requirement |
|---|---|
| NFR-P-1 | The application is **one container image** that serves HTTP. The same image runs background jobs by using a different command (§9.3). It runs unchanged on Lambda, Cloud Run, or `docker run`. |
| NFR-P-2 | All provider-specific code sits behind small interfaces inside the app: `EmailSender` (SMTP), `BlobStore` (S3 API), `Scheduler` (external trigger only) and `Config` (environment variables). See C-1. |
| NFR-P-3 | **Identity is Amazon Cognito**, an AWS-specific service Bob has accepted (D-2). The app talks to it only through an `IdentityProvider` interface, which covers: create, disable, update and sign out a user; start and verify an email code; build the federated sign-in URL; and exchange the callback code. Roles and member data stay in Postgres, not in Cognito, so Cognito holds only identities and a later move swaps one class (C-1). Passwords stay disabled, so no password hashes are trapped in Cognito. |
| NFR-P-4 | Configuration comes only from environment variables. On AWS, the deployment fills them from SSM Parameter Store. The app MUST NOT call SSM directly. |
| NFR-P-5 | Infrastructure as code (Terraform) keeps provider modules separate, so a `gcp/` module could replace `aws/` without touching the app. |
| NFR-P-6 | **Groundwork for the Google Cloud rewrite (D-13).** These are built into the AWS version now so the rewrite stays small: (a) the session cookie name is configurable, `__Host-session` on AWS (C-1); (b) jobs are plain commands, `python -m app.jobs <name>`, already in §9.3; (c) the `BlobStore` interface carries no S3-specific types, such as presigned-POST fields, outside the S3 implementation; (d) the app must also run on plain uvicorn on `$PORT`, without the Lambda Web Adapter, and CI checks this with `docker run`; (e) logs are JSON on stdout with a `severity` field, which both CloudWatch and Cloud Logging parse. |

### 7.4 Maintainability and openness

| ID | Requirement |
|---|---|
| NFR-M-1 | The repository contains no club data, member data, secrets, real email addresses or real tail numbers. Seed and test data are fictional. Secret scanning runs in CI (SEC-S-4). |
| NFR-M-2 | Club-specific values live in the database (`club_settings`) or in deployment configuration, never in code. |
| NFR-M-3 | **Multi-club readiness:** no `club_id` columns now. All club-specific data sits behind `club_settings` and a few well-named tables, so adding tenancy later is one migration. That migration would add `club_id`, backfill it, and add it to the constraints. Do not build multi-club features now. |
| NFR-M-4 | Python 3.13 for the backend, with type hints and `ruff` and `mypy` clean. TypeScript strict mode for the frontend. |

### 7.5 Operations

| ID | Requirement |
|---|---|
| NFR-OPS-1 | Every routine admin task is done through the site: members, roles, aircraft, documents, unavailability and settings. |
| NFR-OPS-2 | The runbook (`docs/runbook.md`) covers deploy, rollback, restore from backup, rotating secrets, and a "Bob is unavailable" page for officers and admins (§16.4). |

---

## 8. UX and visual design

This section applies `docs/design.md` (the brand and UX source, §2) together
with WCAG 2.2 AA. Where `design.md` is silent, this section either follows
its rule to "favor clarity and restraint" or uses an addition accepted into
`design.md` on 2026-11-21 (§21). It
does not invent one-off styles.

### 8.1 Global rules (from design.md)

- **UX-G-1:** Dark mode first. Elevation comes from surface shades in the
  order `bg`, then `surface`, then `surface-raised`. Cards have no borders and
  no shadows.
- **UX-G-2:** One accent color (`accent` #3B9EFF), used only for:
  - the primary action
  - the active state
  - links
  - the key number on a screen

  **There is one primary button per screen.**
- **UX-G-3:** One dominant element per screen. Each screen below names its
  focal point.
- **UX-G-4:** Inter with a system sans-serif fallback. Inter is
  **self-hosted**, with no runtime call to Google Fonts, for privacy and
  reliability. Use the type scale exactly as `design.md` gives it. Display
  (40/600) is for the single dominant number or headline.
- **UX-G-5:** All times, dates and durations use `tabular-nums`, 24-hour
  format and the club's local time zone. Use one date format everywhere, for
  example `Sat 22 Nov` and `09:00–11:30`.
- **UX-G-6:** Spacing follows the 4 px grid. Radii are 12 px for cards, 20 px
  for the top corners of sheets, and pill-shaped for chips and primary
  buttons.
- **UX-G-7:** Transitions take 150–200 ms with ease-out and no bounce. When the
  user sets `prefers-reduced-motion: reduce`, transitions are instant.
- **UX-G-8:** Design for the phone first. Base layout is 360 px wide, with
  breakpoints at 768 px and 1200 px. On mobile, actions open in bottom
  sheets. On desktop they open in centered dialogs.
- **UX-G-9:** Icons are Lucide, 20 px, in stroke style. The exceptions are
  provider marks that a provider's own guidelines require, such as Google's
  "G" on the sign-in button (C-9, §21 item 10).
- **UX-G-10:** The interface MUST NOT copy or imitate any other product's look,
  including bookourplane.com and calendar products. The frontend uses
  shadcn/ui components, which MUST be fully re-themed with the `design.md`
  tokens. Shipping the library's default look is not allowed.

### 8.2 Screens

The site has bottom tab navigation on mobile and a left rail on desktop. Tabs
are added as their phases ship: **Home · Schedule · Directory · Documents**,
plus **Admin** for admins only.

| Screen | Focal point | Contents | Phase |
|---|---|---|---|
| **Sign in** | Email field and the "Email me a code" primary button | The club name as text, with no logo until the club supplies one. **"Continue with Google"** button, built to Google's sign-in branding guidelines. Then a "Check your email" step with a code entry (`inputmode="numeric"`, `autocomplete="one-time-code"`). After 60 seconds it adds the hint "Check your spam folder". A short note says which email address the invite went to. | P0 |
| **Home** | **"Next flight" card**: aircraft tail number, date, start–end time, and instructor if there is one. Start time uses the Display size. | Below the card: today's aircraft list with status chips (Available, Booked now). A secondary "Book" action. Empty state: "No upcoming flights" with the primary "Book an aircraft" button. **Flight category is not shown until weather is in scope** (C-5). | P0 |
| **Schedule (day)** | The timeline strips, one per aircraft | Date stepper; strip with an hour axis; booked blocks in `surface-raised` with booker initials and name; your own bookings use an accent outline; tapping an open area opens the booking sheet with that time prefilled; a list-view toggle. | P0 |
| **Schedule (list)** | The list of upcoming bookings | Grouped by day, filtered by aircraft. This is the accessible alternative to the timeline. | P0 |
| **Booking sheet** | The "Book" primary button, pinned to the bottom | Aircraft, date, start, end, instructor (P3), notes. Shows conflicts inline, live (warning chip and text). Shows the booking length. Shows submit errors inline without clearing the form. | P0 |
| **Booking detail** | The booking times | Who booked, the instructor, notes. A destructive "Cancel booking" action with confirmation. "Edit" (P1). | P0 |
| **My bookings** | The next booking | Upcoming and past (last 90 days) | P0 |
| **Directory** | Search field | Results show name, roles as chips, and tappable email and phone. Uses a card list on mobile, not a dense table (`design.md`). | P4 |
| **Documents** | The most recent minutes | Category filter and list. Officers also see an "Upload" primary button. | P5 |
| **Admin** | Changes by section | Members (invite, bulk invite, deactivate, roles), Aircraft, Unavailability, Settings, Audit log. Uses plain-language labels and confirmation dialogs for destructive actions. | P0/P6 |
| **Profile** | Name and phone form | Sign out, and sign out of all devices | P0 |

### 8.3 Components

These follow `design.md`, including the additions accepted on 2026-11-21
(§21).

- **Primary button:** `accent` background, dark (`bg`) text, pill shape.
  Contrast is 6.88:1, which passes.
- **Secondary button:** `surface-raised` background, `text` color.
- **Destructive button:** `danger` background with **`bg` (dark) text**,
  never white. White text on `danger` measures 2.79:1 and fails AA (Appendix
  A). It is always used inside a confirmation step.
- **Status chip:** a colored dot plus a text label. Labels in use:
  - Available (`success`)
  - Booked (`warning`)
  - Unavailable (`danger`)

  `design.md` keeps "Grounded" for when maintenance status is in scope
  (C-5).
- **Bottom sheet:** `surface-raised`, with a drag handle and the primary
  action pinned. Dragging is optional: it also has a visible close button,
  Esc closes it, and it traps focus and returns focus when closed (UX-A-4).
- **Form inputs:** a `bg` fill with a `text-muted` 1 px border (5.26–6.47:1),
  and a 2 px `accent` border plus focus ring on focus. The input boundary
  MUST have at least 3:1 contrast against its background (WCAG 1.4.11).
  `border-subtle` (#243041) measures only 1.17–1.44:1, so `design.md` now
  marks it as decorative only.
- **Timeline block:** `surface-raised` fill. Your own booking gets an `accent`
  2 px outline. A maintenance block gets a `danger` diagonal-hatch pattern
  plus the label "Unavailable". Text inside a block is `text` or
  `text-muted`.

### 8.4 Accessibility (WCAG 2.2 AA)

- **UX-A-1:** All text meets 4.5:1 contrast (3:1 for text ≥ 18.66 px bold or
  ≥ 24 px). Every core token passes as text on `bg`, `surface` and
  `surface-raised` (Appendix A). The weather tokens don't all pass. That
  doesn't matter until weather is in scope, but see C-5.
- **UX-A-2:** Status is never shown by color alone. Chips always carry a
  label, and timeline blocks carry text or a pattern.
- **UX-A-3:** Every interactive element can be reached by keyboard and shows a
  visible `accent` focus ring at least 2 px wide. The ring measures 5.59:1 on
  `surface-raised`.
- **UX-A-4:** Sheets and dialogs use correct dialog semantics: `role="dialog"`,
  `aria-modal`, a labelled title, a focus trap, Esc to close, and focus
  returned when closed.
- **UX-A-5:** The timeline strip is a visual convenience. Everything it shows
  is also available in the list view and through the booking form's
  date/time inputs. Tapping or dragging on the strip is never the only way
  to book (WCAG 2.5.7, dragging movements). The strip exposes blocks as a
  labelled list to assistive technology.
- **UX-A-6:** Tap targets are at least 44×44 px (`design.md`; stricter than
  WCAG 2.2's 24 px minimum).
- **UX-A-7:** Errors are announced through `aria-live`, connected to their
  field with `aria-describedby`, and written in plain language. For
  example: "N123AB is already booked 09:00–11:00 by Sam Lee."
- **UX-A-8:** Layouts work at 200% zoom and 320 px width with no horizontal
  scrolling.
- **UX-A-9:** Automated axe checks run on every screen in CI (§18). A manual
  screen-reader pass with VoiceOver on iOS is required before each phase
  goes to trial users.

### 8.5 UX concerns that aren't conflicts

- **Sunlight legibility.** `design.md` is dark-mode only. Members on a ramp in
  bright sun may find dark interfaces harder to read. Collect feedback on
  this specifically during the trial. `design.md` now has a Themes section
  that says the same: propose light-theme tokens there first. Don't invent
  one.
- **Cold-start waits** (NFR-R-3). The first tap after idle may take several
  seconds. Skeleton states must make it clear that the site is working.

---

## 9. Architecture

### 9.1 Overview

```
 Member's browser (phone / desktop)
        │  HTTPS, one origin: https://<club-domain>
        ▼
 ┌────────────────────────── CloudFront ───────────────────────────┐
 │  /*        → S3 bucket (static frontend, private, OAC)          │
 │  /api/*    → Lambda Function URL (API container)                │
 │  Security headers policy (CSP, HSTS, etc.)                      │
 └─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
                 ┌──────────────────────────────┐
                 │ Lambda: api (container image)│  FastAPI + Lambda Web Adapter
                 └──────────────┬───────────────┘
        ┌───────────────────────┼─────────────────────────┐
        ▼                       ▼                         ▼
  Neon PostgreSQL         S3: documents bucket      SES (via SMTP)
  (TLS, pooled endpoint)  (private, presigned URLs)  email out
        ▲
        │
 ┌──────┴────────────────────────┐   EventBridge Scheduler
 │ Lambda: jobs (same image,     │◄── hourly: reminders + outbox retry; daily: cleanup
 │ CMD = python -m app.jobs ...) │◄── daily: backup → S3 backups bucket
 └───────────────────────────────┘
```

### 9.2 Components and choices

This keeps `docs/proposed-stack.md` except for the changes marked **Δ**.

| Layer | Choice | Notes |
|---|---|---|
| Frontend | **Δ Vite + React + TypeScript** single-page app, with **TanStack Router** and **TanStack Query**, Tailwind and shadcn/ui (re-themed) | Replaces Next.js (§9.5). The timeline is **FullCalendar Premium's resource timeline**, under its non-profit license, or a custom strip (C-8). Use `date-fns-tz` or Temporal for time zones. TypeScript in the frontend is consistent with the intent: "Python preferred" applies to the backend. |
| Hosting (static) | S3 + CloudFront, with a CloudFront Function that rewrites app routes to `/index.html` | It's only static files, so it's easy to move. A custom error response isn't used for SPA routing, because it would also rewrite the API's own 403 and 404 responses (§9.5). |
| API | FastAPI on Python 3.13, SQLAlchemy 2.x, Alembic, Pydantic v2 | OpenAPI is generated and published in CI. |
| Runtime | Lambda container image + AWS Lambda Web Adapter | The same image runs under `docker run` or Cloud Run. |
| API ingress | **Δ** CloudFront `/api/*` → Lambda Function URL. The Function URL is protected by a secret origin header that the app checks. | Keeps everything on one origin: no CORS, and first-party cookies. Alternative: Function URL with IAM auth plus CloudFront OAC. But OAC requires the *browser* to send a SHA-256 hash of every POST/PUT body, which adds client complexity. API Gateway HTTP API is also acceptable, at under $0.05 a month. |
| Database | PostgreSQL 17 on Neon Free, using the pooled connection string and SQLAlchemy `NullPool` | `btree_gist` extension for the exclusion constraints. See C-2 for limits and the plan if we outgrow it. |
| Auth | **Amazon Cognito** user pool (Essentials plan): email one-time code and Google federation; self-signup off; no passwords (D-2). The API completes sign-in on the server and then issues its own session cookie (§14). | AWS-specific, accepted by Bob (C-1). The API uses a confidential app client with a secret. Tokens never reach the browser. |
| Email | **Δ** Amazon SES through its **SMTP interface** | SMTP means we can switch providers by changing configuration only. |
| Blob storage | S3 (documents, backups) through the S3 API | GCS has an S3-compatible XML API, and MinIO works for local development. |
| Scheduler | EventBridge Scheduler → jobs Lambda | The trigger is the only AWS-specific part. On GCP it becomes Cloud Scheduler → Cloud Run Job. |
| Secrets and config | SSM Parameter Store (SecureString) → Lambda environment at deploy time | The app reads only environment variables (NFR-P-4). |
| Observability | Structured JSON logs → CloudWatch (14-day retention); Sentry free plan (PII scrubbed); external uptime check | §16 |
| IaC | Terraform, with state in S3 using native lockfile locking | §17 |
| CI/CD | GitHub Actions with OIDC to AWS, so there are no stored keys | §17 |

### 9.3 Process model

- **`api`**: FastAPI app serving `/api/v1/*`, `/api/healthz` and `/api/readyz`.
- **`cognito-presignup`**: a small Lambda for the Cognito pre sign-up
  trigger (SEC-AU-3), built from the same image with its own handler.
- **`jobs`**: `python -m app.jobs <name>`, where `<name>` is `hourly`
  (reminders then outbox), `reminders`, `outbox`, `cleanup` or `backup`. It runs as a **separate Lambda function**
  built from the same image with a different command. It has **no HTTP
  endpoint**, so nobody can trigger a job from the internet. On Lambda, a
  small handler maps the scheduler event's `{"job": "<name>"}` to the same
  entry point.
- **Local development**: `docker compose up` starts the API, Postgres 17,
  MinIO, Mailpit (to catch email) and the Vite dev server. The dev server
  proxies `/api` to the API. Locally the API uses a fake `IdentityProvider`
  that emails codes to Mailpit, so no Cognito user pool is needed. `make job
  name=reminders` runs a job.

### 9.4 Request flow: create a booking

1. The browser POSTs to `/api/v1/bookings` with its session cookie and CSRF
   header.
2. The API authenticates the session, authorizes the member, validates the
   input, and inserts the booking and an `email_outbox` row in one
   transaction.
3. If Postgres raises `exclusion_violation` (SQLSTATE `23P01`), the API rolls
   back, looks up the conflicting booking, and returns **409** with its
   details.
4. If the commit succeeds, the API tries to send the outbox emails straight
   away, with a 3-second timeout per message. Any send that fails stays
   queued for the hourly job's outbox step.
5. The API returns **201** with the booking.

### 9.5 Frontend architecture

- **Build.** Vite with React and TypeScript in strict mode. The build is a
  static single-page app: hashed JS and CSS assets plus one `index.html`.
- **Routing: TanStack Router** with file-based routes:
  - `/sign-in`
  - `/` (Home)
  - `/schedule`
  - `/bookings/$id`
  - `/my-bookings`
  - `/directory`
  - `/documents`
  - `/admin/*`
  - `/profile`

  Search params are typed and validated, for example
  `/schedule?date=2026-11-22&view=day&aircraft=…`, so a schedule view can be
  shared and bookmarked. Routes are lazy-loaded so each phase's screens are
  their own chunk.
- **Auth guard.** A root `beforeLoad` reads the `me` query. With no session,
  it redirects to `/sign-in?redirect=…`. `/admin/*` also requires `is_admin`
  and redirects otherwise. This guard is for UX only; the server enforces
  every permission (SEC-AC-1).
- **Server state: TanStack Query.**
  - Route loaders call `queryClient.ensureQueryData`, so data starts loading
    as the route resolves. Components read it with `useSuspenseQuery`.
  - Query keys follow the API: `['me']`, `['aircraft']`,
    `['bookings', {from, to, aircraftId}]`, `['bookings', 'mine']`,
    `['members', q]`, `['documents', category]`.
  - The schedule refetches when the window regains focus, and every 60 s
    while visible, so members see other people's new bookings without
    reloading.
  - Mutations invalidate the affected keys. Creating a booking is **not
    optimistic**, because the server may answer 409. On 409 the sheet stays
    open, shows the conflicting booking from the problem response, and
    refetches the schedule.
  - On a 401 from any query or mutation, the app clears the query cache and
    goes to `/sign-in`.
- **API client.** Generated from the committed OpenAPI spec with
  `openapi-typescript` and called with `openapi-fetch`. CI fails if the
  generated types are out of date (§17.3). Every state-changing request
  sends the `X-CSRF: 1` header (SEC-W-3).
- **Sign-in flows (D-2).**
  - Email code: `POST /api/v1/auth/sign-in`, then `POST /api/v1/auth/verify`.
  - Google: a full-page navigation to `/api/v1/auth/google`. The API
    redirects to Cognito and Google, and comes back to
    `/api/v1/auth/callback`, which sets the session and redirects into the
    app.
- **UI.** Tailwind and shadcn/ui, re-themed with the `design.md` tokens
  (UX-G-10), with Lucide icons. Bottom sheets and dialogs use Radix
  primitives, which give focus trapping and Esc to close (UX-A-4).
- **Timeline.** FullCalendar Premium `resourceTimeline` view, re-themed with
  CSS variables to the `design.md` tokens, or the custom strip (C-8). Either
  way the list view is the accessible alternative (UX-A-5).
- **Static hosting details.**
  - `index.html` is served with `Cache-Control: no-cache`. Hashed assets get
    `max-age=31536000, immutable`.
  - A CloudFront Function rewrites any path that isn't under `/api/` and has
    no file extension to `/index.html`.

---

## 10. Data model

### 10.1 Tables

All timestamps are `timestamptz`, stored in UTC. IDs are UUIDv7. Email
addresses use the `citext` type.

```sql
CREATE EXTENSION IF NOT EXISTS btree_gist;
CREATE EXTENSION IF NOT EXISTS citext;

-- Single row. Club-specific values live here, not in code (NFR-M-2, NFR-M-3).
CREATE TABLE club_settings (
  id              smallint PRIMARY KEY DEFAULT 1 CHECK (id = 1),
  club_name       text NOT NULL,
  time_zone       text NOT NULL,          -- IANA, e.g. 'America/Chicago'
  home_airport    text,                   -- ICAO/FAA identifier
  email_from_name text NOT NULL,
  updated_at      timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE member (
  id            uuid PRIMARY KEY,
  email         citext NOT NULL UNIQUE,
  full_name     text NOT NULL CHECK (length(full_name) BETWEEN 1 AND 100),
  phone_e164    text CHECK (phone_e164 ~ '^\+[1-9][0-9]{6,14}$'),
  is_instructor boolean NOT NULL DEFAULT false,
  is_officer    boolean NOT NULL DEFAULT false,   -- documents (D-7)
  is_admin      boolean NOT NULL DEFAULT false,   -- site administration (D-7)
  status        text NOT NULL CHECK (status IN ('invited','active','removed')),
  cognito_username text UNIQUE,                    -- the native Cognito user created at invite
  created_at    timestamptz NOT NULL DEFAULT now(),
  activated_at  timestamptz,
  removed_at    timestamptz,
  anonymized_at timestamptz
);

-- Every Cognito identity that may sign in as a member: the native (email-code)
-- user and, once linked, a Google identity. Keyed by the token's `sub`.
CREATE TABLE member_identity (
  cognito_sub  text PRIMARY KEY,
  member_id    uuid NOT NULL REFERENCES member(id),
  provider     text NOT NULL CHECK (provider IN ('cognito','google')),
  linked_at    timestamptz NOT NULL DEFAULT now(),
  last_used_at timestamptz
);
CREATE UNIQUE INDEX member_identity_one_google
  ON member_identity (member_id) WHERE provider = 'google';  -- one Google account per member

-- Short-lived state between the steps of a sign-in. Holds Cognito's opaque
-- challenge session (email code) or the OAuth state, PKCE verifier and nonce (Google).
CREATE TABLE auth_flow (
  id            uuid PRIMARY KEY,           -- referenced by a short-lived HttpOnly cookie
  kind          text NOT NULL CHECK (kind IN ('email_otp','google')),
  email_hash    bytea,                      -- SHA-256 of normalised email (email_otp only)
  cognito_session text,                     -- Cognito challenge session (email_otp)
  oauth_state   text,                       -- (google)
  pkce_verifier text,                       -- (google)
  nonce         text,                       -- (google)
  redirect_to   text,                       -- in-app path only, validated
  expires_at    timestamptz NOT NULL,       -- 5 minutes
  created_at    timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE session (
  id_hash      bytea PRIMARY KEY,          -- SHA-256 of cookie value; raw value never stored
  member_id    uuid NOT NULL REFERENCES member(id),
  created_at   timestamptz NOT NULL DEFAULT now(),
  last_seen_at timestamptz NOT NULL DEFAULT now(),
  expires_at   timestamptz NOT NULL,       -- sliding 30 d, capped at created_at + 90 d
  revoked_at   timestamptz,
  user_agent   text                        -- truncated, for "your devices" list
);

CREATE TABLE aircraft (
  id           uuid PRIMARY KEY,
  tail_number  text NOT NULL UNIQUE,
  type         text NOT NULL,              -- e.g. 'C172S'
  display_name text,
  active       boolean NOT NULL DEFAULT true,
  sort_order   smallint NOT NULL DEFAULT 0
);

CREATE TABLE booking (
  id               uuid PRIMARY KEY,
  kind             text NOT NULL DEFAULT 'flight' CHECK (kind IN ('flight','maintenance')),
  aircraft_id      uuid NOT NULL REFERENCES aircraft(id),
  member_id        uuid NOT NULL REFERENCES member(id),   -- booker, or admin who created a block
  instructor_id    uuid REFERENCES member(id),
  period           tstzrange NOT NULL,
  notes            text CHECK (length(notes) <= 500),
  status           text NOT NULL DEFAULT 'confirmed' CHECK (status IN ('confirmed','cancelled')),
  ics_sequence     integer NOT NULL DEFAULT 0,
  reminder_state   text NOT NULL DEFAULT 'pending'
                   CHECK (reminder_state IN ('pending','sent','not_needed','failed')),
  times_set_at     timestamptz NOT NULL DEFAULT now(),  -- when the current period was set (create or reschedule)
  created_at       timestamptz NOT NULL DEFAULT now(),
  updated_at       timestamptz NOT NULL DEFAULT now(),
  cancelled_at     timestamptz,
  cancelled_by     uuid REFERENCES member(id),
  cancel_reason    text,

  CONSTRAINT period_valid CHECK (lower(period) < upper(period)
                                 AND lower_inc(period) AND NOT upper_inc(period)),
  CONSTRAINT instructor_not_self CHECK (instructor_id IS NULL OR instructor_id <> member_id),
  CONSTRAINT maintenance_has_no_instructor CHECK (kind = 'flight' OR instructor_id IS NULL),

  -- THE core rule: no overlapping confirmed bookings/blocks per aircraft (FR-B-6, NFR-R-4)
  CONSTRAINT no_aircraft_overlap EXCLUDE USING gist
    (aircraft_id WITH =, period WITH &&) WHERE (status = 'confirmed'),

  -- D-4b (pending Bob's confirmation): an instructor can't be in two places at once
  CONSTRAINT no_instructor_overlap EXCLUDE USING gist
    (instructor_id WITH =, period WITH &&) WHERE (status = 'confirmed' AND instructor_id IS NOT NULL)
);
CREATE INDEX booking_period_idx ON booking USING gist (period) WHERE status = 'confirmed';
CREATE INDEX booking_member_idx ON booking (member_id, lower(period));

CREATE TABLE document (
  id            uuid PRIMARY KEY,
  title         text NOT NULL CHECK (length(title) BETWEEN 1 AND 200),
  category      text NOT NULL CHECK (category IN ('minutes','charter','other')),
  meeting_date  date,
  object_key    text NOT NULL UNIQUE,      -- random key; never derived from filename
  content_type  text NOT NULL,
  size_bytes    bigint NOT NULL,
  sha256        bytea,
  state         text NOT NULL CHECK (state IN ('pending_upload','available','deleted')),
  uploaded_by   uuid NOT NULL REFERENCES member(id),
  uploaded_at   timestamptz NOT NULL DEFAULT now(),
  deleted_at    timestamptz
);

CREATE TABLE email_outbox (
  id            uuid PRIMARY KEY,
  kind          text NOT NULL,             -- invite, login, booking_created, booking_changed,
                                           -- booking_cancelled, reminder
  to_member_id  uuid NOT NULL REFERENCES member(id),
  booking_id    uuid REFERENCES booking(id),
  payload       jsonb NOT NULL,            -- template variables only
  status        text NOT NULL CHECK (status IN ('queued','sent','failed','dead')),
  attempts      smallint NOT NULL DEFAULT 0,
  last_error    text,
  created_at    timestamptz NOT NULL DEFAULT now(),
  sent_at       timestamptz
);
CREATE INDEX email_outbox_pending_idx ON email_outbox (status, created_at)
  WHERE status IN ('queued','failed');

CREATE TABLE audit_event (
  id          uuid PRIMARY KEY,
  at          timestamptz NOT NULL DEFAULT now(),
  actor_id    uuid REFERENCES member(id),  -- null for system jobs
  action      text NOT NULL,               -- e.g. booking.cancel, member.set_admin, document.upload
  target_type text NOT NULL,
  target_id   uuid,
  details     jsonb NOT NULL DEFAULT '{}'  -- before/after of changed fields; no tokens or codes
);
-- The app DB role has INSERT and SELECT on audit_event, no UPDATE or DELETE.
```

### 10.2 Notes for implementers

- **The constraint is the source of truth for double-booking.** The
  pre-submit conflict check (FR-B-5) is only for UX. Map SQLSTATE `23P01` to
  HTTP 409. Use the constraint name to tell which rule fired: aircraft or
  instructor.
- **Half-open ranges `[start, end)`** mean back-to-back bookings are allowed.
  Build ranges with `tstzrange(start, end, '[)')`.
- **Time zones.** The client sends times as ISO-8601 with an offset. The
  server stores UTC. Rendering and the reminder logic use
  `club_settings.time_zone`. Local times that don't exist or are ambiguous
  at a DST change are rejected or resolved explicitly (422 with an
  explanation). The UI MUST make any booking that crosses a DST change look
  correct.
- **Database roles.** `app_migrator` (DDL, used only by CI migrations) and
  `app_runtime` (DML only, no DDL, no UPDATE or DELETE on `audit_event`).
- **Migrations** use Alembic and run as a CI step before the new code is
  deployed. Changes MUST be backward-compatible (expand, then contract),
  because the old Lambda version may still be serving traffic while the
  migration runs.

---

## 11. API

REST over JSON, under `/api/v1`. FastAPI generates the OpenAPI 3.1 spec, which
is committed to the repo, and CI checks that it hasn't drifted. All endpoints
need an authenticated session except the `auth/*` endpoints and the health
checks.

**Conventions:**

- Errors use RFC 9457 `application/problem+json`, with a `code` field such
  as `booking_conflict` or `instructor_unavailable`.
- Every response carries an `X-Request-ID` header.
- Times are ISO-8601 with an offset.
- Lists are paginated with `limit` (maximum 100; 50 for the directory) and a
  cursor.

| Method & path | Who | Purpose | Phase |
|---|---|---|---|
| `POST /auth/sign-in` `{email}` | public | Starts an email-code sign-in with Cognito (`USER_AUTH`, `EMAIL_OTP`). Stores the challenge in `auth_flow`. **Always returns 202.** Rate-limited. | P0 |
| `POST /auth/verify` `{code}` | public (needs `auth_flow` cookie) | Answers Cognito's challenge, maps the user to a member, sets the session cookie, returns `/me` | P0 |
| `GET /auth/google?redirect=` | public | **302** to Cognito's `/oauth2/authorize` with `identity_provider=Google`, state, PKCE and nonce | P0 |
| `GET /auth/callback?code=&state=` | public (needs `auth_flow` cookie) | Exchanges the code at Cognito's token endpoint, validates the ID token, links or looks up the member, sets the session cookie, **302** into the app | P0 |
| `POST /auth/sign-out` `{all_devices?}` | member | Revokes this session or all sessions | P0 |
| `GET /me` · `PATCH /me` `{full_name, phone}` | member | Profile | P0 |
| `GET /club` | member | Club name, time zone, home airport | P0 |
| `GET /aircraft` | member | Active aircraft | P0 |
| `GET /bookings?from=&to=&aircraft_id=` | member | Schedule window (maximum 62 days) | P0 |
| `GET /bookings/mine?scope=upcoming\|past` | member | My bookings | P0 |
| `GET /bookings/conflicts?aircraft_id=&start=&end=&instructor_id=&exclude_id=` | member | Pre-submit conflict check (UX only) | P0 |
| `POST /bookings` `{aircraft_id, start, end, instructor_id?, notes?}` | member | Create. Returns **201**, **409** `booking_conflict`/`instructor_unavailable` with the conflicting booking, or **422**. | P0 |
| `GET /bookings/{id}` | member | Detail | P0 |
| `PATCH /bookings/{id}` | owner, or admin with a `reason` | Change times, aircraft or instructor. Same 409 behavior. | P1 |
| `DELETE /bookings/{id}` `{reason?}` | owner, or admin with a `reason` | Cancel. This is a soft cancel. | P0 |
| `GET /instructors?start=&end=` | member | Instructors, with availability for that window | P3 |
| `GET /members?q=` | member | Directory search | P4 |
| `GET /documents?category=` | member | List | P5 |
| `GET /documents/{id}/download` | member | **302** to a presigned S3 GET, valid for 5 minutes, with `Content-Disposition: attachment` | P5 |
| `POST /documents` `{title, category, meeting_date?, size_bytes}` | officer | Returns a presigned **POST** with `content-length-range` and `Content-Type: application/pdf` conditions | P5 |
| `POST /documents/{id}/complete` | officer | Server checks the object (size, `%PDF-` magic bytes, SHA-256), then marks it `available` | P5 |
| `PATCH /documents/{id}` · `DELETE /documents/{id}` | officer | Rename or soft-delete | P5 |
| `POST /admin/members` · `PATCH /admin/members/{id}` | admin | Invite; edit details, flags or status (lock-out rule applies) | P0/P6 |
| `POST /admin/members/bulk-invite` `{lines \| csv, dry_run}` | admin | Validate and preview (`dry_run=true`), then queue invitations | P6 |
| `POST /admin/members/{id}/deactivate` · `/reactivate` | admin | FR-ADM-2 | P0 |
| `POST /admin/aircraft` · `PATCH /admin/aircraft/{id}` | admin | Manage aircraft | P6 |
| `POST /admin/unavailability` `{aircraft_id, start, end, reason, cancel_booking_ids[]}` | admin | Maintenance block (D-6). Returns 409 listing the conflicts if `cancel_booking_ids` doesn't cover all of them. | P6 |
| `GET /admin/settings` · `PATCH /admin/settings` | admin | Club settings | P6 |
| `GET /admin/audit?from=&to=&actor_id=` | admin | Audit log | P6 |
| `GET /healthz` | public | Liveness. **Doesn't touch the DB**, so it doesn't wake Neon (C-2). | P0 |
| `GET /readyz` | origin-verified only | Deep check (DB and SMTP reachable). Run daily and after deploys. | P0 |

**Why documents upload directly to S3.** A Lambda Function URL rejects
request bodies over 6 MB, which is below the 25 MB document limit. So uploads
go straight to S3 with a presigned POST. The API never receives the file.

---

## 12. Background jobs

All jobs are **idempotent** and safe to run twice. Each one logs a single
summary line with counts and sends an error to Sentry if it fails.

| Job | Schedule (EventBridge Scheduler, UTC) | What it does |
|---|---|---|
| `hourly` = `reminders` then `outbox` | **Hourly**, at minute 5. One invocation, so Neon wakes once. | **Reminders:** selects confirmed `flight` bookings where `reminder_state = 'pending'` and `lower(period) - interval '24 hours' <= now()` and `lower(period) > now()`. If `times_set_at > lower(period) - 24h`, meaning the current times were set less than 24 hours before the start, it marks the booking `not_needed`. Otherwise, **in one transaction**, it claims the booking with `UPDATE … SET reminder_state='sent' WHERE id=… AND reminder_state='pending' RETURNING` and inserts the reminder row into `email_outbox`. It then tries to send. Reminders arrive **23 to 24 hours** before the start. **Outbox:** retries `queued` and `failed` emails with backoff. Allows 6 attempts in total. After that the email is marked `dead`, and an error goes to Sentry, which emails Bob. |
| `cleanup` | Daily, 09:00 UTC | Deletes expired `auth_flow` rows and sessions. Purges documents that have been soft-deleted for more than 30 days. Anonymizes members who were removed more than 90 days ago (D-11). Prunes `email_outbox` rows older than 180 days. |
| `backup` | Daily, 08:00 UTC | Runs `pg_dump --format=custom` and uploads the result to the backups bucket. The bucket is versioned and encrypted, with a lifecycle rule: 35 daily copies, then 12 monthly copies. A failure sends an error to Sentry. |

**Why hourly and not every 15 minutes.** Neon suspends its compute after 5
idle minutes. A job running every 15 minutes would wake the database 96
times a day, which is roughly 60 CU-hours a month at 0.25 CU. That is most
of the free plan's 100 CU-hours. Hourly jobs use about 15 CU-hours. The cost
is that reminders arrive between 23 and 24 hours before the flight, not at
exactly 24 hours. See C-2.

**Duplicate-send semantics.** Claiming a booking before sending gives
*at-most-once* delivery from the reminder job. The outbox gives
*at-least-once* delivery to the SMTP server. Together, a member may in rare
cases get a duplicate reminder, but never a silently lost one: a failed send
stays visible as `failed` or `dead`.

---

## 13. Email and calendar integration

- **Sender:** `no-reply@<club-domain>`, with display name from
  `club_settings.email_from_name`. `Reply-To` is unset, or set to a club
  officer address if Bob chooses one.
- **Domain authentication (required before the trial, because sign-in
  depends on email):**
  - SPF
  - **DKIM** through SES Easy DKIM
  - **DMARC**: start at `p=none` with reporting, then move to `quarantine`
  - a custom MAIL FROM domain

  SES **production access** must be requested before cutover, because
  sandbox mode only delivers to verified addresses. For the trial, the
  sandbox works if each trial member's address is verified.
- **Bounces and complaints:** SES publishes these to SNS, then to an email to
  Bob. A hard bounce flags the member so admins see "email undeliverable"
  in Admin.
- **Templates:**
  - Every email has a plain-text part and a simple HTML part, both versioned
    in the repo.
  - **Light, neutral HTML** that works in every mail client, with `accent`
    used only for links. This departs from dark-mode-first; see §21.
  - Times in 24-hour format with the time zone stated.
  - No tracking pixels or click tracking. SES click and open tracking stay
    **off**.
- **Content of booking emails:**
  - aircraft tail number and type
  - start and end in club local time
  - instructor
  - notes
  - a link to the booking on the site
  - the `.ics` attachment
  - "Add to Google Calendar" and "Add to Outlook" **as plain text links**
- **`.ics` details:**
  - `UID = <booking-id>@<club-domain>`
  - `SEQUENCE = booking.ics_sequence`, incremented on every change
  - `METHOD:REQUEST` for create and change, `METHOD:CANCEL` for cancel
  - `DTSTART` and `DTEND` in UTC
  - `SUMMARY = "<Tail> flight"`, plus `with <Instructor>` when there is one
  - Members aren't listed as attendees, to avoid "accept/decline" noise. If
    a client handles this badly with `METHOD:REQUEST`, fall back to
    `PUBLISH`. Test this against Gmail, Outlook.com and Apple Mail.
- **Calendar links:** Google's `calendar.google.com/calendar/render?action=TEMPLATE&…`
  and Outlook's `outlook.live.com/calendar/0/deeplink/compose?…`. Events
  added this way **can't be updated or removed by later emails**, and the
  change and cancellation emails say so (C-7).
- **Not in scope:** a per-member iCal subscription feed, which
  `proposed-stack.md` mentions. It is a useful later addition, but it needs
  an unauthenticated secret URL. Assess it as a separate security item.

---

## 14. Security design

Baseline: **OWASP ASVS 5.0 Level 1**. Level 2 controls apply to
authentication, sessions, authorization and personal data (§2). Requirements
are grouped by ASVS chapter name.

### 14.1 Threat model (summary)

| Asset | Threat | Mitigation |
|---|---|---|
| Directory personal data (email, phone for about 50 people) | Account takeover; scraping by a member; leaks through logs | Short-lived single-use sign-in, rate limits, session revocation; no bulk export and capped search; logs don't contain personal data (SEC-L-2) |
| Booking integrity | Concurrent double-booking; editing other members' bookings (IDOR) | DB exclusion constraint; ownership checked server-side on every write |
| Admin and officer powers | A member granting themselves a role; admin account takeover | Server-side role checks; audit log; recent sign-in required for role changes |
| Sign-in | Guessing email codes; spamming members with codes; a non-member signing in with Google; OAuth code interception or CSRF on the callback | Cognito's code expiry and attempt limits; site throttling per email and IP before Cognito is called; no self-signup and a member-only check for Google; PKCE, `state` and `nonce`, exact callback URLs |
| Uploaded documents | Malicious file served to members | PDF only; magic-byte check; served as an attachment from S3 with `nosniff`; only officers can upload |
| Infrastructure | Leaked cloud credentials; supply-chain compromise | GitHub OIDC (no stored keys); least-privilege IAM; Dependabot, pip-audit, npm audit, Trivy; pinned actions |
| Availability | Bot floods driving up cost | CloudFront in front; app-level rate limits; Lambda reserved concurrency cap; budget alerts |

### 14.2 Requirements

**Authentication**

- **SEC-AU-1 (Cognito user pool):**
  - Essentials plan; choice-based sign-in (`USER_AUTH`) with **`EMAIL_OTP`
    only**. Passwords are not an allowed first factor.
  - **Self-signup disabled** (`AllowAdminCreateUserOnly`).
  - **Prevent user existence errors** enabled.
  - Email sent through the club's **own SES setup** (`DEVELOPER`), not
    Cognito's default sender. The default has a low daily limit.
  - Google is the only external identity provider, with scopes
    `openid email profile`.
  - Deletion protection on.
- **SEC-AU-2 (app client):**
  - Confidential client with a secret held in SSM.
  - Auth flows `ALLOW_USER_AUTH` and `ALLOW_REFRESH_TOKEN_AUTH` only.
  - OAuth authorization-code grant **with PKCE**.
  - Exact callback and sign-out URLs on the club domain.
  - The API validates the ID token's signature against Cognito's JWKS, and
    checks `iss`, `aud`, `token_use`, `exp` and the `nonce`. After the
    member's session is created, the API **discards** the Cognito tokens.
    They are never sent to the browser or stored.
- **SEC-AU-3 (members only):**
  - A **pre sign-up Lambda trigger** runs when a Google user first signs in.
    It rejects the sign-up unless Google marks the email verified **and** a
    native Cognito user with that email exists, meaning the person was
    invited.
  - The API then links the Google `sub` to the member in `member_identity`.
  - Only one Google identity per member is allowed.
- **SEC-AU-4 (throttling):** `POST /auth/sign-in` is throttled before
  Cognito is called: at most 5 per email per hour and 20 per IP per hour,
  stored in Postgres. This stops the site being used to flood a member's
  inbox with codes.
  - The client IP is taken from the `CloudFront-Viewer-Address` header,
    which an origin request policy forwards. That header can be trusted only
    because SEC-API-1 rejects requests that didn't come through CloudFront.
  - Never use the socket peer address, which is a CloudFront edge server,
    or a client-supplied `X-Forwarded-For`.
  - Responses are uniform, so they can't be used to find out which emails
    are members.
- **SEC-AU-5:** Sign-in emails (Cognito's template, sent through SES) state
  what the code is for and say "If you didn't request this, ignore this
  email." They follow the email styling in `design.md`.
- **SEC-AU-6:** These actions require that the admin signed in within the
  last 12 hours, or else they must sign in again:
  - changing any role flag (instructor, officer or admin)
  - bulk invite
  - deactivating a member
  - changing a member's email address
- **SEC-AU-7 (account lifecycle):** The API keeps Cognito in step with the
  member's status:
  - **Invite:** `AdminCreateUser`, with `email_verified=true` and Cognito's
    own invitation message suppressed. The site sends its own invitation.
  - **Deactivate:** `AdminDisableUser` plus `AdminUserGlobalSignOut`, and the
    member's app sessions are revoked.
  - **Reactivate:** `AdminEnableUser`.
  - **Email change:** `AdminUpdateUserAttributes`.
  - **Anonymize (D-11):** `AdminDeleteUser`, and the `member_identity` rows
    are deleted.

**Session management**

- **SEC-SE-1:** The cookie is `__Host-session` with `Secure`, `HttpOnly`,
  `SameSite=Lax` and `Path=/`. Its value is an opaque 256-bit random string.
  The server stores only its hash. The cookie name comes from configuration
  (NFR-P-6), so the later Google Cloud version can use the name Firebase
  Hosting requires.
- **SEC-SE-2:** Sessions renew while in use for 30 days, with a 90-day
  absolute maximum. Deactivating a member or changing their email revokes all
  of their sessions **immediately**.
- **SEC-SE-3:** A new session ID is issued on every sign-in, whichever
  method was used. Sign-out revokes the session on the server, and "sign out
  of all devices" also calls `AdminUserGlobalSignOut`.

**Authorization**

- **SEC-AC-1:** Deny by default. Every endpoint declares the role it needs,
  through a FastAPI dependency. Ownership checks look up the record by ID
  **and** check it against the current member.
- **SEC-AC-2:** Removed members can't use any endpoint except the public
  `auth/*` endpoints, and those always give the uniform 202 response.
  `invited` members can use only `auth/*`. Completing sign-in makes them
  `active`, and from then on they hold a normal session.
- **SEC-AC-3:** Authorization tests cover every row of §4.2, for each role
  (§18).

**Web frontend security** (CloudFront response headers policy)

- **SEC-W-1:** `Content-Security-Policy: default-src 'self'; script-src 'self';
  style-src 'self'; img-src 'self' data:; connect-src 'self'
  https://*.ingest.sentry.io; frame-ancestors 'none'; base-uri 'none';
  form-action 'self'`. The S3 bucket host is added to `connect-src`, and
  the upload is done with `fetch`.

  The Google sign-in is a full-page redirect through the API and Cognito,
  so no Google or Cognito host is needed in the CSP.

  A Vite build loads its scripts from external hashed files, with no inline
  bootstrap script, so `script-src 'self'` works as is. `'unsafe-inline'`
  for scripts is not acceptable.

  React sets styles through the DOM, which CSP allows. But FullCalendar v6
  injects `<style>` elements at runtime, and `style-src 'self'` blocks
  those. If FullCalendar is used (C-8), verify this early. The options are:
  - load FullCalendar's CSS as a static file, if the version allows it; or
  - allow `'unsafe-inline'` **for styles only**, accepting the low risk of
    CSS injection, because scripts stay locked down.

  Pick one during Phase 0 and record the choice.
- **SEC-W-2:**
  - `Strict-Transport-Security: max-age=63072000; includeSubDomains`
  - `X-Content-Type-Options: nosniff`
  - `Referrer-Policy: strict-origin-when-cross-origin`
  - `Permissions-Policy` that turns off camera, microphone and geolocation
- **SEC-W-3 (CSRF):** `SameSite=Lax` cookie, **and** every state-changing
  request needs the `X-CSRF: 1` header plus an `Origin` that matches the
  site. The API rejects any request that fails either check.
- **SEC-W-4:** React escapes output by default. `dangerouslySetInnerHTML` is
  banned, and a lint rule enforces this.

**API and web service**

- **SEC-API-1:** The API rejects requests without the CloudFront
  origin-verify header. That header's secret lives in SSM, is rotated
  quarterly, and both the old and new values are accepted during a rotation.
- **SEC-API-2:** Pydantic models enforce strict input validation and reject
  unknown fields. Request bodies are capped at 64 KB.
- **SEC-API-3:** The API Lambda has reserved concurrency of **10**, which caps
  both cost and the load a flood can put on the database.

**File handling**

- **SEC-F-1:** Only PDF files. Content-Length is limited to 25 MB by the
  presigned POST policy. The `%PDF-` magic bytes are checked before a file is
  marked available. The object key is random. The original filename is kept
  only as display metadata, after sanitising. Adding Office formats later
  would need a fresh assessment.
- **SEC-F-2:** Files are downloaded through 5-minute presigned URLs, served
  with `Content-Disposition: attachment` and `X-Content-Type-Options:
  nosniff`. The bucket blocks all public access.

**Cryptography and secure communication**

- **SEC-C-1:** TLS 1.2 or later everywhere: CloudFront with the
  `TLSv1.2_2021` policy, Neon with `sslmode=verify-full`, and SMTP with
  STARTTLS required.
- **SEC-C-2:** Data at rest: Neon encrypts at rest, and the S3 buckets use
  SSE-S3. The backups bucket blocks all public access. Only the jobs role can
  write to it, and only the restore-drill role can read it (§16.3).

**Configuration and secrets**

- **SEC-S-1:** Secrets are kept as SSM SecureString parameters:
  - DB URL
  - SMTP credentials
  - Cognito app client secret
  - Google OAuth client secret (Terraform passes it to the Cognito identity
    provider)
  - origin-verify secret
  - Sentry DSN

  Terraform references them by name. They never appear in the repo, in
  Terraform state as plain text, or in logs.
- **SEC-S-2:** IAM gives each Lambda its own role, scoped to the exact
  resources it needs. CI deploys through a GitHub OIDC role that only
  `main` and the `production` environment can assume.
- **SEC-S-3:** The AWS root user has a hardware MFA key and no access keys.
  Bob's IAM Identity Center user uses MFA. The domain registrar uses MFA and
  has registrar lock on.
- **SEC-S-4:** CI runs `gitleaks` on every push. GitHub secret scanning and
  push protection are turned on.

**Logging and error handling**

- **SEC-L-1:** Audit events are recorded for every admin action, officer
  document action, and booking action (§10). They are append-only for the app's database role.
- **SEC-L-2:** **No personal data in application logs or Sentry.** Log
  member UUIDs, never email or phone. Set Sentry `send_default_pii=False` and
  add a `before_send` scrubber for emails and phone numbers. Never log any
  of these:
  - sign-in codes
  - Cognito tokens or challenge sessions
  - OAuth `code`, `state` or PKCE values
  - cookies
  - the `Authorization` header

  The `/auth/callback` query string is redacted in access logs.
- **SEC-L-3:** Users see generic error messages with the request ID. Stack
  traces appear only in Sentry.

**Secure coding and architecture (supply chain)**

- **SEC-D-1:** Dependencies are locked: `uv.lock` for Python and
  `pnpm-lock.yaml` for the frontend. Dependabot runs weekly. `pip-audit`,
  `pnpm audit` and **Trivy** (image scan) run in CI, and a high or critical
  finding fails the build.
- **SEC-D-2:** GitHub Actions are pinned to commit SHAs. The base image is
  the AWS Lambda Python base image, pinned by digest and refreshed by a
  **weekly scheduled rebuild**. The rebuild runs tests automatically. Deploy
  still needs Bob's approval (C-2).

### 14.3 Security review gates

- Run the `/security-review` skill on every PR that touches auth, sessions,
  authorization, uploads or infrastructure.
- Before the trial opens, and before cutover, a manual pass checks the
  ASVS L1 requirements and the §4.2 authorization matrix.

---

## 15. Privacy and data handling

| Data | Purpose | Who sees it | Retention |
|---|---|---|---|
| Name, email, phone | Sign-in, notifications, directory | All active members (intent's rule) | While a member, then anonymized 90 days after removal (D-11) |
| Bookings | Scheduling | All active members | Kept indefinitely as club records. Bob or the admins MAY set a limit later. |
| Sessions | Keeping members signed in | The system only | Until expiry or revocation, then deleted |
| Sign-in flow state (`auth_flow`) | Authentication | The system only | Expires after 5 minutes; deleted daily |
| Cognito user (email, `sub`, Google link) | Identity | The system and Bob (AWS console) | Deleted when the member is anonymized (SEC-AU-7) |
| Audit events | Accountability | Admins | Indefinite. They contain IDs and changed fields, not contact details. |
| Email outbox | Delivery and retries | Bob, through the database | 180 days |
| Logs | Debugging | Bob | 14 days in CloudWatch; Sentry's own retention. No personal data. |
| Backups | Recovery | Bob | 35 daily copies plus 12 monthly copies. Encrypted. |

- **PRIV-1:** Show a short, plain-language **privacy notice** on the sign-in
  page and in Profile. It says what is stored, that the directory is visible
  to all members as a condition of membership, how long data is kept, and
  whom to contact.
- **PRIV-2:** Only members can see the directory. It is never indexed:
  `robots.txt` disallows everything and the site sends `X-Robots-Tag:
  noindex`. There is no bulk export (FR-D-3).
- **PRIV-3:** A member can ask an admin for a copy of their data. An admin can
  produce it as a JSON export of that one member, from Admin, in P6.
- **PRIV-4:** If the code is open-sourced, member data stays out of the repo,
  and so do the club's name, its domain, and real tail numbers (NFR-M-1).

---

## 16. Observability, backups and operations

### 16.1 Signals

- **Logs:** One structured JSON line per request with these fields:
  - request ID
  - route template
  - status
  - latency
  - member UUID
  - cold-start flag

  Each job logs one summary line per run. Retention is 14 days.
- **Errors:** Sentry for the API, jobs and frontend, with personal data
  scrubbed (SEC-L-2). Releases are tagged with the git SHA.
- **Metrics:** Lambda's built-in CloudWatch metrics. Custom counts, such as
  bookings created, 409 conflicts and emails sent or failed, come from log
  metric filters. Embedded Metric Format is also acceptable.
- **Uptime:** A GitHub Actions scheduled workflow GETs `/api/healthz` and
  the home page every 30 minutes and opens a GitHub issue, which emails Bob,
  if two checks in a row fail. `healthz` doesn't touch the DB, so it doesn't
  use Neon compute. GitHub's scheduled workflows can run late. That is
  acceptable for a monitor at this scale.

### 16.2 Alerts (all go to Bob by email)

The site alerts Bob by email when any of these happens:

- the uptime check fails twice in a row
- a Sentry error rate spike, or any job failure
- an email is marked `dead`
- monthly spend passes $3 or $5 (AWS Budgets)
- the SES bounce rate passes 2% or the complaint rate passes 0.05%
- Neon usage passes 70% of its compute or storage allowance

The Neon alert needs a monthly check by a scheduled job using Neon's API, or
Neon's own email notices.

### 16.3 Backup and restore

- The nightly `pg_dump` to S3 (§12) means **the club owns its data
  independently of Neon** (C-2). A **quarterly restore drill** happens in CI:
  a scheduled workflow restores the latest dump into a throwaway Postgres
  container, then runs smoke queries such as row counts and the constraints'
  presence. It fails loudly if anything is wrong.
- Neon's own point-in-time restore covers mistakes from the last few hours.

### 16.4 Runbook (`docs/runbook.md`, must exist before the trial)

- Deploy, roll back to the previous image (Lambda alias), and roll back a
  migration
- Restore from Neon PITR, or from S3 dump to Neon or to any other Postgres
- Rotate each secret
- Common faults:
  - emails not arriving: SES suppression list, DKIM
  - "site slow": cold starts
  - 409 storms
- **"If Bob is unavailable" page for officers and admins.** It is written for
  non-technical readers and covers three things:
  1. What keeps running by itself, and what doesn't.
  2. That bookourplane.com, or a paper or shared calendar, is the fallback
     if the site goes down.
  3. Where the hosting account, the domain renewal and the billing card are
     recorded. The page records only where these are; it never contains the
     credentials themselves.

### 16.5 Cutover checklist (supports D-10)

1. All phases the officers need are live and accepted (§22).
2. SES is in production mode, and DKIM, SPF and DMARC pass.
3. A restore drill has passed within the last 30 days.
4. Admins have been trained on Admin (one session, about 30 minutes).
   Officers have been shown document upload.
5. Members have been invited, using bulk invite (FR-ADM-1b), and at least
   80% have signed in.
6. A freeze date is announced. Members re-enter their future bookings on the
   new site. There is no data migration, as the intent says. Admins check
   that both schedules match on freeze day.
7. bookourplane.com is set to read-only or retired. Members are told by
   email.

---

## 17. Infrastructure, environments and CI/CD

### 17.1 Environments

| Env | Where | Data |
|---|---|---|
| `local` | Docker Compose: API, Postgres 17, MinIO, Mailpit, frontend | Fictional seed data |
| `ci` | GitHub Actions with a Postgres service container | Fictional fixtures |
| `staging` (optional, recommended before the trial) | Same Terraform with `env=staging`, plus a separate Neon branch | Fictional seed data. SES sends only to verified addresses (sandbox). |
| `production` | AWS account owned by Bob, plus the Neon project | Real members |

### 17.2 Terraform layout

```
infra/
  modules/
    aws-static-site/     # S3 + CloudFront + headers policy + ACM cert
    aws-container-fn/    # ECR repo, Lambda (api/jobs), function URL, IAM
    aws-scheduler/       # EventBridge Scheduler → jobs fn
    aws-email/           # SES identity, DKIM, MAIL FROM, SNS bounces
    aws-observability/   # log groups (14 d), metric filters, budgets
  envs/
    staging/ production/ # thin roots; state in S3 with native lockfile
```

The Neon project is created once by hand, or with the Neon Terraform
provider. Its connection string goes into SSM.

### 17.3 Pipeline (GitHub Actions)

- **On every PR:**
  1. Lint and type-check: ruff, mypy, eslint, tsc.
  2. Run unit and integration tests (pytest with Postgres, Vitest). Check
     that the generated TypeScript API client matches the OpenAPI spec.
  3. Build the image and scan it with Trivy.
  4. Run gitleaks.
  5. Check that the OpenAPI spec hasn't drifted.
  6. Run `terraform plan`, posted as a PR comment.
  7. Run Playwright end-to-end tests and axe checks against a compose stack.
- **On merge to `main`:**
  1. Build and push the image to ECR, tagged with the git SHA.
  2. **Approval gate:** the `production` environment requires Bob's
     approval.
  3. Run `terraform apply`.
  4. Run Alembic migrations as `app_migrator`.
  5. Update the Lambda versions and aliases.
  6. Run `vite build`, upload the hashed assets first, then `index.html`, and
     invalidate `/index.html` in CloudFront.
  7. Smoke-test `/healthz`, `/readyz`, that the home page loads, and that an
     anonymous `POST /auth/sign-in` returns 202. The full sign-in flow is
     tested on staging, against a staging Cognito user pool.
  8. If any step fails, roll the alias back automatically.
- **Scheduled workflows:**
  - weekly dependency and base-image rebuild, with tests (the deploy still
    needs approval)
  - uptime check every 30 minutes
  - quarterly restore drill

**Branch protection.** Bob is the only maintainer, so requiring a second
reviewer is impossible. Branch protection instead requires status checks to
pass and blocks force-pushes to `main`. That limitation is accepted (C-3b).

---

## 18. Testing strategy

| Layer | Tool | Must cover |
|---|---|---|
| Unit | pytest | Time-zone and DST conversion; reminder window maths; `.ics` generation (UID, SEQUENCE, METHOD); token and code hashing; throttling |
| DB / integration | pytest + real Postgres 17 (no SQLite) | **Exclusion constraints:** overlap, back-to-back allowed, cancelled bookings ignored, instructor overlap. **Concurrency test:** N parallel inserts for the same slot leave exactly one success, and the rest get 409. Migrations up and down on an empty DB and on a populated one. |
| API | pytest + httpx | **Authorization matrix:** every endpoint × every role combination (member, instructor, officer, admin, officer+admin, removed, invited, anonymous). Lock-out rule. CSRF and Origin rejection. Missing origin-verify header rejected. Problem+json error shapes. |
| Jobs | pytest | Reminders are idempotent across double runs; outbox retry and dead-lettering; anonymization; the backup command runs (in CI, against the service container) |
| Frontend | Vitest + Testing Library + MSW | Booking sheet conflict display, including 409 handling and cache invalidation; route guards and redirects (TanStack Router); typed search-param validation; time formatting; form error states |
| Auth | pytest with a fake `IdentityProvider`, plus an integration suite against a staging Cognito user pool | Email-code flow; Google callback with bad `state`, `nonce` or audience is rejected; an unknown Google email is refused; one Google account per member; deactivate disables the Cognito user and revokes sessions; the pre sign-up trigger logic |
| End-to-end | Playwright (mobile viewport plus desktop) | Sign-in with a code read from Mailpit (the fake `IdentityProvider` sends codes there locally); book; conflict; cancel; admin invites, bulk-invites and deactivates; officer uploads and a member downloads; directory |
| Accessibility | `@axe-core/playwright` on every screen | Zero serious or critical violations. A manual VoiceOver pass for each phase. |
| Visual tokens | A small test that loads the token CSS and asserts the Appendix A contrast pairs | Prevents a later token tweak from breaking AA |
| Load (once) | k6 or Locust, run locally against staging | 50 simulated members opening the schedule at the same moment stays within the reserved-concurrency limit. Cold-start latency recorded. |

Coverage goal: 85% line coverage on `app/`, and **100% of the §4.2 rows**
covered by authorization tests.

---

## 19. Cost estimate

These are monthly figures at club scale: about 50 members, a few thousand
requests, and about 300 emails a month. Prices are those published by AWS
and Neon as of 2026. Free-tier allowances that last only 12 months are
marked *.

| Item | Expected monthly cost |
|---|---|
| Lambda (api + jobs) | $0 (within the always-free tier) |
| CloudFront | $0 (within the always-free tier) |
| S3: frontend, documents, backups (< 2 GB) | ≈ $0.05 |
| ECR (lifecycle policy keeps the last 5 images) | ≈ $0.05–0.10* |
| SES (~300 booking emails plus Cognito sign-in codes) | ≈ $0.05 |
| Cognito (Essentials, ~50 monthly active users) | $0, within the free tier of 10,000 MAU, which doesn't expire |
| Lambda (Cognito pre sign-up trigger) | $0 |
| EventBridge Scheduler (~800 invocations) | $0 |
| SSM Parameter Store, standard | $0 |
| CloudWatch Logs (< 1 GB, 14 days) | $0 |
| Route 53 hosted zone | $0.50 |
| Domain registration (~$12–15 a year, spread over 12 months) | ≈ $1.00–1.25 |
| Neon Free | $0 |
| Sentry Developer (free) | $0 |
| GitHub Actions | $0 for a public repo. A private repo stays within the 2,000 free minutes a month if e2e tests run only on PRs. |
| **Total** | **≈ $1.70–2.00 a month**, within the **$5 cap** |

**Headroom risk:** Moving to Neon's paid Launch plan would add about $3–6 a
month at this usage, which would put the total at or over the cap (C-2).

---

## 20. Areas of concern and policy conflicts

The items are ordered by impact. Each one says **which policies or goals
conflict**, **what this spec does about it**, and **what is left for Bob to
decide**.

### C-1. Portability vs. the AWS-only services in the stack — *partly resolved; Cognito accepted by Bob*

- **Conflict:** The intent requires portability ("can't be tied to services
  only one provider offers"). `proposed-stack.md` uses Cognito, SES,
  EventBridge Scheduler, SSM and S3/CloudFront, all of which are AWS-only.
  Cognito is the hardest to move away from.
- **Resolution in this spec:**
  - **Cognito is kept, by Bob's decision (D-2, 2026-11-21)**, and its
    lock-in is kept small:
    - **No passwords**, so there are no un-exportable hashes. Moving means
      exporting users (email and attributes), importing them into the new
      provider, and members signing in again by code or Google.
    - Roles and member data stay in Postgres.
    - All calls go through the `IdentityProvider` interface (NFR-P-3).
  - SES is reached **through SMTP**, so switching provider is a
    configuration change.
  - S3 is reached through the S3 API, which GCS's interoperability mode and
    MinIO also support.
  - The scheduler only *triggers* a container command, which ports to Cloud
    Scheduler and Cloud Run Jobs.
  - SSM only fills environment variables at deploy time.
  - What remains AWS-specific is **infrastructure code only**: Terraform
    modules, the CloudFront config and the Lambda handler shim.
- **Remaining cost:**
  - Cognito is a hard AWS dependency. Moving off it means a new identity
    provider, the user export and import, and re-linking Google identities.
    Bob accepts this.
  - Email-code sign-in depends on SES delivery (C-2). Google sign-in
    doesn't, which gives members a second way in if email is slow.
- **Planned Google Cloud rewrite (D-13).** These are the findings from the
  2026-11-21 evaluation, kept for when Bob does the rewrite. Sources are in
  Appendix B.

  | AWS (now) | Google Cloud (later) | Notes for the rewrite |
  |---|---|---|
  | Lambda + AWS Lambda Web Adapter | Cloud Run service | Simpler: a plain container, no adapter, no 6 MB request limit, and one instance handles many requests at once |
  | Lambda job handler + EventBridge Scheduler | Cloud Run Jobs + Cloud Scheduler | Cloud Scheduler gives 3 free jobs per billing account. Keep to 2 schedules (hourly, daily). |
  | S3 + CloudFront, Function URL + origin-verify header | Firebase Hosting with a `/api/**` rewrite to Cloud Run | **Watch out:** Firebase forwards only a cookie named `__session`, so set the cookie name to that and lose the `__Host-` prefix. It can't add an origin-verify header, so the `run.app` URL is publicly reachable and the app must set its own security headers. The trustworthy client IP header must be verified. Add `Cache-Control: no-store` on every API response. Cloud Run's own domain mapping is in Preview and a load balancer costs about $18 a month, so Firebase is the only option within the cap. |
  | S3 presigned URLs and POST | GCS V4 signed URLs and POST policies (signed with IAM `signBlob`) | New `BlobStore` implementation |
  | SSM Parameter Store → environment | Secret Manager mounted as environment variables | 6 free active versions; destroy old versions after rotation |
  | SES over SMTP | An outside SMTP provider, or keep SES | Google Cloud has no built-in transactional email. |
  | CloudWatch, Sentry, uptime checks | Cloud Logging, Error Reporting, Cloud Monitoring uptime checks | Can drop Sentry. Alert conditions have cost $0.10 a month each since May 2026. |
  | GitHub OIDC → IAM role | Workload Identity Federation | CI config |
  | Cognito (email code + Google) | Identity Platform or Firebase Authentication | New `IdentityProvider` implementation. Import users by email. Google sign-in carries over directly. Email sign-in may become an email link rather than a code, depending on what the new provider supports. No passwords to migrate. |
  | Neon (AWS region) | Neon (unchanged) | Neon is AWS-only, so from Google Cloud the database is cross-cloud. Put Cloud Run in the region nearest the Neon region; expect about 10–20 ms per query round trip. Cloud SQL has no free tier. |

### C-2. "Free hosting" and "reliability matters more than features" vs. new single points of failure — *mitigated, not eliminated*

- **Conflict:** The project exists because bookourplane.com is a free
  service that the club doesn't control. The $5 cap pushes the design onto
  **other free tiers the club doesn't control**: Neon Free and Sentry Free.
  On top of that, Lambda container images and Neon's scale-to-zero add
  **cold starts**, which make the site feel less reliable. The same kind of
  risk comes back in a new form.
- **Mitigations in this spec:**
  1. A nightly `pg_dump` to S3 storage the club owns, plus a quarterly
     restore drill. If Neon changes its terms or fails, the data can be
     restored to any Postgres within the RTO.
  2. Standard Postgres only (`btree_gist`, `citext`), with no Neon-specific
     features, so the database can move.
  3. Hourly jobs and a `healthz` endpoint that doesn't touch the DB, which
     keep Neon compute use well inside the free allowance.
  4. Sentry is optional at runtime. If it is unreachable, the app keeps
     working and CloudWatch still has the logs.
  5. Reliability features (monitoring, backups, rollback) are part of
     Phase 0, ahead of new features.
- **Remaining risks and trade-offs:**
  - **Cold starts:** the first request after idle may take about 2–5 s.
  - **Reminder timing:** reminders arrive 23–24 hours before the flight, not
    at exactly 24 hours.
  - **Sign-in depends on email:** if SES or a member's mailbox fails, a
    member whose session has expired can't sign in. The 30-day sliding
    sessions make this rare. Spam and corporate mail filters may also delay
    or hold sign-in emails. Mitigations:
    - correct DKIM, SPF and DMARC
    - a plain sender name, and no links other than the site's own
    - during the trial, asking members to add the sender to their contacts
    - a sign-in page that says "Check your spam folder" after 60 seconds
  - **Neon Free limits:** if the club outgrows them, the upgrade would push
    costs to around $5–8 a month, past the cap.
  - **Facts used:** Neon's current free limits (Appendix B) are 100 CU-hours
    per project each month, 1 GB storage, and scale-to-zero after 5 minutes.
    These terms can change without notice.
- **Bob decides:**
  - whether the 23–24-hour reminder window meets "24 hours before"
  - whether cold starts are acceptable for the trial
  - what to do if Neon's free terms worsen. Options: pay and relax the cap,
    or move to a small always-free VM running Postgres, which trades cost
    for maintenance work.

### C-3. Trial side by side with bookourplane.com, and single-maintainer continuity

- **C-3a, two schedules (conflict between trial goals and booking
  integrity).** If trial members book real flights only on the new site,
  non-trial members on bookourplane.com can book the same airplane at the
  same time. The no-overlap guarantee only holds **within one system**.
  - **Spec:** bookourplane.com stays the official schedule until cutover
    (D-9). The trial site shows a permanent banner. The cutover checklist
    includes a freeze day.
  - **Bob decides:** whether trial users double-enter real bookings, or
    keep to test bookings only.
- **C-3b, "keeps running on its own" vs. only Bob can fix it.** The intent
  explicitly **accepts** this risk, and this spec doesn't override that.
  Cheap mitigations are included anyway:
  - domain and DNS on auto-renew, with a renewal reminder in Bob's calendar
  - a note that **an expired billing card** could suspend AWS and take the
    site down, which is the most likely way it fails while unattended
  - budget alerts
  - Lambda base-image updates are prepared automatically, but deploying them
    still needs Bob
  - the "If Bob is unavailable" runbook page
  - code review can't be enforced by a second person
- **Not proposed:** emergency access for an officer or admin. It contradicts the
  stated ownership model. Bob could revisit it.

### C-4. Member directory with no opt-out vs. a privacy-by-default baseline

- **Conflict:** The intent says members can't hide their email or phone. The
  privacy and data-minimisation principles used as the baseline here (§2)
  normally require an opt-out or consent. Open-sourcing the code raises the
  stakes if a deployment gets this wrong. No regulation is named. A US club
  of this size is probably outside GDPR and CCPA, **but this hasn't been
  checked legally**. If any member lives in the EU or UK, or the club
  operates there, GDPR may apply.
- **Spec:** follows the intent: the directory is mandatory, with mitigations.
  - Only signed-in members can see it.
  - There is no bulk export and searches are capped.
  - Entries are removed immediately when a member leaves.
  - Removed members are anonymized after 90 days.
  - The directory is never indexed by search engines.
  - Personal data doesn't appear in logs or Sentry.
  - A privacy notice states that the listing is a condition of membership
    (PRIV-1).
- **Bob decides:** whether the officers should confirm that listing is a
  condition of membership, ideally in the charter or the membership form.
  That would make the "no opt-out" rule a club rule rather than a software
  rule.

### C-5. `docs/design.md` screen patterns depend on features that are out of scope

- **Conflict:** `design.md` (the brand and UX source) defines these:
  - the Home "Next flight" card showing **flight category** (weather)
  - the aircraft list showing **Hobbs hours until inspection**
  - timeline **maintenance windows**
  - a **"Grounded"** chip

  The intent puts weather, Hobbs and maintenance tracking **out of scope**.
  Following `design.md` literally would mean building out-of-scope features
  or showing placeholders.
- **Spec:**
  - The Next flight card leaves out flight category.
  - The aircraft list leaves out Hobbs.
  - Maintenance windows appear only as admin-created unavailability blocks
    (D-6, Phase 6).
  - The "Grounded" chip becomes "Unavailable".
  - Following `design.md`'s own rule, these changes were proposed for
    `design.md` and accepted on 2026-11-21 (§21).
- **Related finding, now resolved:** the weather tokens didn't all meet AA
  contrast as text. The original `wx-mvfr` (#2F5BD8) measured 2.68:1 on
  `surface-raised`. `design.md` now says weather colors are used only as
  dots or chip fills next to their text label, never as text, and must meet
  3:1. `wx-mvfr` is changed to #4F67DB, which measures 3.20:1 at its lowest.
  Its indigo hue sets it apart from the sky-blue accent (Appendix A).

### C-7. Calendar entries added through the links can't be updated

- **Conflict:** The intent wants calendars to stay in step with bookings
  (open question 3). Google's and Outlook's "add event" links create
  standalone copies, and later emails can't update or remove them.
- **Spec:**
  - The `.ics` attachment, with a stable UID and SEQUENCE, is the primary
    method, and calendars that imported it update themselves.
  - The text links are offered as a convenience.
  - Change and cancellation emails say "If you added this using a link,
    please update your calendar manually."
  - An iCal subscription feed would solve this fully, but it is deferred
    because it needs an unauthenticated secret URL (§13).

### C-8. FullCalendar Premium licensing — *an option, because the club is a legal non-profit*

- **Background:** `design.md`'s per-aircraft horizontal timeline matches
  FullCalendar's **resource timeline**, which is a *Premium* plugin. Premium
  is licensed in one of three ways:
  - **commercial**, from about $480
  - **Creative Commons NonCommercial-NoDerivatives (CC BY-NC-ND)**, free for
    registered non-profit organizations
  - **GPLv3**, or **AGPLv3** from v7, which forces that license on the whole
    project
- **Update (Bob, 2026-11-21):** the club is a legal non-profit, so the
  **CC BY-NC-ND license is available** at no cost. FullCalendar Premium is
  therefore an option. The conditions are:
  - **Eligibility:** FullCalendar's terms cover "registered non-profit
    organizations" and exclude governments and universities. Before relying
    on the license, Bob should confirm with FullCalendar
    (sales@fullcalendar.io) that the club's status qualifies.
  - **No modifications:** the NoDerivatives term means FullCalendar's source
    must not be changed. Configuring it, theming it with CSS, and writing
    custom content renderers are fine. Forking or patching it is not.
  - **License key:** set `schedulerLicenseKey` to the CC key value shown on
    FullCalendar's current license page.
  - **Attribution:** credit FullCalendar in the app's About or credits page
    and in the repository's third-party notices.
  - **Open-sourcing later:** the license covers this club's non-commercial
    use. If the code is published for other clubs, FullCalendar stays an
    npm dependency and must not be copied into the repo. The README must say
    that each deployment needs its own FullCalendar license: non-profit CC,
    commercial, or GPL/AGPL. Alternatively, keep the custom strip as a
    build-time option for clubs that can't use Premium.
  - **Technical checks:** FullCalendar's runtime style injection and the
    CSP (SEC-W-1); keyboard and screen-reader behavior of the resource
    timeline; themeing it to `design.md` tokens with CSS variables; and
    bundle size. The list view stays the accessible alternative either way
    (UX-A-5).
- **Spec:**
  - **Option A, recommended if eligibility is confirmed:** FullCalendar
    Premium `resourceTimeline` for the Schedule day view, plus FullCalendar
    Standard (MIT) for any week or month view. This saves building and
    maintaining a custom timeline.
  - **Option B:** a custom timeline strip, a few hundred lines of
    TypeScript. Use it if eligibility isn't confirmed or the technical
    checks fail.

  Decide in Phase 0 with a one-day spike that renders the two-aircraft day
  view with real tokens.

### C-9. Smaller interpretation calls (for confirmation)

- **D-4b, instructor overlap.** This adds a second booking rule, even though
  the intent says the overlap rule is "the only rule".
- **D-12, input validation.** The UI uses 15-minute steps, and the API
  rejects bookings that end in the past. This spec treats both as input
  validation, not booking rules.
- **Phase 0 additions.** Adding cancel and basic member invitation to Phase
  0 goes slightly beyond the intent's trial list.
- **Admins can cancel any booking.** This power isn't stated in the intent.
  It is inferred from "admins handle day-to-day administration".
- **Light-themed emails.** Emails use a light theme, a departure from
  dark-mode-first (§21).
- **D-13, cloud order.** The site deploys to AWS first, and a Google Cloud
  rewrite of the provider-specific parts comes later (Bob, 2026-11-21).
- **Google marks.** "Continue with Google" uses Google's own button design,
  as Google's guidelines require. `docs/design.md` now allows provider marks
  where the provider's guidelines require them (§21 item 10, UX-G-9).

### C-10. Contradiction within the intent: the portfolio goal includes aviation weather, but weather is out of scope

- **Conflict:** The intent's "Second goal: a portfolio project" lists
  "integrations with outside services, such as email, calendars and aviation
  weather data". Its "Out of scope for now" list excludes "showing weather".
  `design.md` also expects flight category on Home (C-5).
- **Spec:** weather stays **out of scope**, because the scope list is the
  more specific statement, and the email and calendar integrations already
  demonstrate outside-service integration. The architecture leaves room for
  it: a future `WeatherProvider` interface, an aviationweather.gov METAR
  fetch cached in Postgres by the hourly job, and `wx-*` tokens that already
  pass contrast (§21 item 7).
- **Bob decides:** whether weather becomes a later phase, presumably Phase 7,
  through a separate intent as the intent suggests.

### 20.1 Portfolio goal coverage

The intent's second goal is to demonstrate specific skills. This table maps
each one to the part of the spec where it is shown. None of these choices
breaks the cost cap or reduces reliability.

| Portfolio area (from the intent) | Where it is demonstrated |
|---|---|
| Multiple layers: frontend, API, database, infrastructure | §9: Vite + React + TanStack frontend, FastAPI, PostgreSQL, Terraform |
| Designing and building APIs | §11: versioned REST, OpenAPI 3.1, RFC 9457 errors, drift check |
| Delivering working software real users rely on | §3 phasing, §16.5 cutover, §22 acceptance criteria |
| Relational databases | §10: exclusion constraints, `tstzrange`, roles, expand/contract migrations |
| Integrations with outside services | §13: SMTP/SES, `.ics`, calendar links; Cognito with Google federation (§14); weather deferred (C-10) |
| Containers | §9.3: one image serving HTTP and jobs; Docker Compose locally |
| Cloud platforms | §9, §17: AWS with a documented path to GCP (C-1) |
| CI/CD | §17.3: GitHub Actions, OIDC, approval gate, automatic rollback |
| Automated testing | §18: unit, DB concurrency, authorization matrix, e2e, accessibility, restore drill |
| Automation scripts (scheduled jobs) | §12: reminders, outbox, cleanup, backup |
| Debugging and observability | §16: structured logs, Sentry, metrics, uptime, alerts |

---

## 21. Accepted changes to docs/design.md

`design.md` says: "propose an addition to this file rather than inventing a
one-off style". This spec proposed the changes below. **Bob accepted all of
them on 2026-11-21, and they have been applied to `docs/design.md`.**

1. **Form inputs:** `bg` fill, a 1 px `text-muted` border (passes 3:1), and an
   `accent` 2 px border plus focus ring on focus. `border-subtle` is now
   marked **decorative only**, and never marks the edge of an interactive
   element.
2. **Destructive button:** `danger` background with **`bg` text** (6.30:1).
   White text on `danger` fails at 2.79:1.
3. **Status chip labels:** **"Unavailable"** (`danger`) added. "Grounded" is
   kept for when maintenance status is in scope.
4. **Home and aircraft list patterns:** until weather is in scope, the Next
   flight card leaves out flight category. Until Hobbs is in scope, the
   aircraft list leaves out Hobbs.
5. **Email styling:** emails use a light neutral background (white or
   near-white), `#0B0F14` text, `accent` for links only, and no web fonts.
   The reason: dark backgrounds are unreliable across mail clients and get
   inverted by client dark modes.
6. **Timeline block styles:** `surface-raised` for bookings, an `accent`
   outline for your own, and a `danger` hatch plus label for unavailability.
7. **Weather tokens:** weather colors are used only as dots or chip fills
   next to their text label, never as text. Each must meet 3:1 non-text
   contrast on every surface. `wx-mvfr` changes from #2F5BD8 to **#4F67DB**
   (3.93, 3.58 and 3.20:1 on `bg`, `surface` and `surface-raised`). `wx-ifr`
   (4.40:1 at its lowest) and `wx-lifr` (4.34:1) already pass 3:1.
8. **Light theme:** a Themes section records that the app is dark-only for
   now. A light theme may be proposed there after trial feedback on sunlight
   legibility (§8.5).
9. **WCAG version:** "WCAG AA" becomes "WCAG 2.2 AA". A 3:1 rule for
   interactive boundaries and meaningful non-text marks is added.

10. **Provider marks** (accepted and applied later on 2026-11-21): the
    Icons rule changes from "No third-party brand icons or illustrations" to
    "No third-party illustrations. Third-party brand marks are allowed where
    a provider's guidelines require them, such as Google's sign-in button."
    This brings `design.md` in line with Bob's v0.3 decision to allow Google
    sign-in (D-2).

---

## 22. Acceptance criteria by phase

**Phase 0 (Trial) is done when:**

- A trial member who has been invited can sign in on a phone with an
  emailed code or with Google, and stays signed in for 30 days. A Google
  account that isn't a member is refused.
- The member sees both aircraft for any day, books an open slot, and sees it
  on Home as Next flight.
- Two members trying to book overlapping times on the same aircraft at the
  same moment end with exactly one booking. The other member sees who holds
  the slot. This is proven by the concurrency test and by e2e.
- A member cancels their own booking, and the slot becomes free.
- An admin invites and deactivates a member through the site. A
  deactivated member is signed out immediately.
- Every screen passes axe with no serious or critical violations, and passes
  a VoiceOver pass.
- The following are all in place: CI/CD with an approval gate, nightly
  backup, the restore drill passing once, uptime checks, Sentry, budget
  alerts, and `docs/runbook.md`.
- The trial banner states that bookourplane.com remains the official
  schedule.
- Measured cost is at or below $5 a month (expected around $2).

**Phase 1:** Creating, changing or cancelling a booking sends an email to the
booker, and to the instructor if there is one, within 1 minute when SES is
healthy. The `.ics` imports correctly into Gmail, Outlook.com and Apple
Calendar, and a cancellation removes it.

**Phase 2:** Every confirmed booking created more than 24 hours ahead gets
exactly one reminder 23 to 24 hours before its start, including across a DST
change. Running the job twice sends nothing extra.

**Phase 3:** An instructor can be selected. A busy instructor shows as
unavailable with a text label. The instructor gets the emails.
Double-booking an instructor returns 409 (if D-4b is confirmed).

**Phase 4:** Members can search the directory. Removed members don't appear.
No endpoint returns more than 50 members per request.

**Phase 5:** An officer uploads a 20 MB PDF from a phone. Members download
it. A non-PDF file renamed to `.pdf` is rejected. Downloads need a session.
A member who isn't an officer can't upload, even if they are an admin.

**Phase 6:** An admin checks during a usability session that every admin
task in §4.2 works through the UI without technical help, including bulk
invite. Every action appears in the audit log. The system won't remove the
last admin.

---

## Appendix A: contrast measurements

These are calculated from the `design.md` token values using the WCAG 2.x
relative-luminance formula. AA requires 4.5:1 for body text and 3:1 for
large text and UI component boundaries.

| Foreground | on `bg` #0B0F14 | on `surface` #141A22 | on `surface-raised` #1C2430 | Verdict |
|---|---|---|---|---|
| `text` #F2F5F8 | 17.56 | 15.99 | 14.28 | Pass |
| `text-muted` #8A97A8 | 6.47 | 5.89 | 5.26 | Pass (13 px labels OK) |
| `accent` #3B9EFF | 6.88 | 6.26 | 5.59 | Pass (links, focus ring) |
| `accent-hover` #6BB6FF | 8.93 | 8.13 | 7.26 | Pass |
| `success` #2ECC71 | 9.14 | 8.32 | 7.43 | Pass |
| `warning` #F5A623 | 9.48 | 8.63 | 7.71 | Pass |
| `danger` #FF5A5F | 6.30 | 5.73 | 5.12 | Pass |
| `border-subtle` #243041 | 1.44 | 1.31 | 1.17 | **Fails 3:1.** Decorative only; never an input border. |
| `wx-mvfr` #2F5BD8 (old) | 3.30 | 3.01 | 2.68 | Failed 3:1 on raised. **Replaced** (§21 item 7). |
| `wx-mvfr` #4F67DB (new) | 3.93 | 3.58 | 3.20 | Passes 3:1 as a non-text mark. Weather colors are never used as text. |
| `wx-ifr` #FF3B30 | 5.42 | 4.93 | 4.40 | Passes 3:1 as a non-text mark (never used as text) |
| `wx-lifr` #D63AF9 | 5.34 | 4.86 | 4.34 | Passes 3:1 as a non-text mark (never used as text) |

Text placed on a colored fill:

| Pair | Ratio | Verdict |
|---|---|---|
| `bg` text on `accent` (primary button) | 6.88 | Pass |
| `bg` text on `accent-hover` | 8.93 | Pass |
| `bg` text on `danger` (destructive button) | 6.30 | Pass |
| `text` (white) on `danger` | 2.79 | **Fail.** Don't use. |
| `wx-mvfr` #4F67DB vs `accent` (distinctness) | 1.75 | Told apart by hue (indigo vs sky blue) and always by its text label. Weather never sits on accent-colored elements. |

## Appendix B: external facts checked

These facts were checked on 2026-11-21. Recheck them before relying on them,
because vendors change their terms.

- **Neon Free plan.** Neon's FAQ, dated October 2026, gives these limits:
  - 100 CU-hours of compute per project each month
  - 1 GB storage per project
  - compute scales to zero after 5 minutes idle
  - writes are blocked over the storage cap, with no overage billing

  Sources:
  [Neon free plan limits FAQ](https://neon.com/faqs/free-plan-limits-and-quotas) ·
  [Neon plans](https://neon.com/docs/introduction/plans) ·
  [Neon pricing](https://neon.com/pricing)
- **Google Cloud facts for the planned rewrite (D-13, C-1):**
  - Neon deploys to AWS regions only. Its Azure regions were deprecated on
    2026-04-07, and there is no Google Cloud region.
    [Neon regions](https://neon.com/docs/introduction/regions) ·
    [Azure deprecation](https://neon.com/docs/import/azure-regions-deprecation)
  - Firebase Hosting forwards only the `__session` cookie to Cloud Run.
    Community reports agree but one 2026 blog post disagrees, so **verify**
    this.
    [Firebase Hosting + Cloud Run](https://firebase.google.com/docs/hosting/cloud-run.md.txt) ·
    [community report](https://community.shopify.com/t/how-to-solve-the-cloud-run-and-firebase-hosting-cookie-issue-for-a-shopify-app/288852)
  - Cloud Run domain mapping is in Preview and not recommended for
    production.
    [Cloud Run: mapping custom domains](https://docs.cloud.google.com/run/docs/mapping-custom-domains)
  - Cloud Scheduler gives 3 free jobs per billing account, then charges
    $0.10 per job per month.
    [Cloud Scheduler pricing](https://cloud.google.com/scheduler/pricing)
  - Cloud Monitoring has charged $0.10 a month per alert-policy condition
    since 2026-05-01.
    [Manage alerting costs](https://cloud.google.com/monitoring/alerts/cost-control)
  - Secret Manager gives 6 free active versions, and Cloud Run has an
    always-free allowance, both counted per billing account.
    [Google Cloud free features](https://docs.cloud.google.com/free)
- **Amazon Cognito:**
  - Its free tier is 10,000 monthly active users for the Lite and Essentials
    plans. It doesn't expire and covers social sign-in such as Google.
  - Passwordless email OTP needs the Essentials or Plus plan, through the
    `USER_AUTH` flow.
  - The default email sender has a daily limit. Set `DEVELOPER` to send
    through your own SES instead.

  Sources:
  [Cognito pricing](https://aws.amazon.com/cognito/pricing/) ·
  [Feature plans](https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-sign-in-feature-plans.html) ·
  [User pool email settings](https://docs.aws.amazon.com/cognito/latest/developerguide/user-pool-email.html)
- **FullCalendar non-profit license:** registered non-profits can use
  Premium with a free non-commercial CC BY-NC-ND license. It permits no
  source modifications and excludes governments and universities.
  [FullCalendar license](https://fullcalendar.io/license) ·
  [schedulerLicenseKey](https://fullcalendar.io/docs/schedulerLicenseKey)
- **FullCalendar Premium** (the resource timeline) is licensed in one of
  three ways: commercial (from about $480), CC BY-NC-ND (restricted to
  non-profits, no modifications), or GPLv3, which becomes AGPLv3 from v7.
  Sources:
  [FullCalendar license](https://fullcalendar.io/license) ·
  [FullCalendar pricing](https://fullcalendar.io/premium)
- **These were stated from general knowledge and not re-checked in this
  pass.** Verify them during setup:
  - **Lambda Function URL** request payload limit of 6 MB
  - **OAC with Function URLs:** POST and PUT require the client to send a
    payload SHA-256
  - Lambda Web Adapter's handling of non-HTTP events
  - SES sandbox and production access process
  - AWS always-free allowances for Lambda, CloudFront and EventBridge
    Scheduler
  - Neon's minimum compute size of 0.25 CU on Free
  - Google's sign-in branding guidelines for the "Continue with Google"
    button
  - Cognito email OTP details: code length, expiry, attempt limit, and the
    default sender's daily limit
  - Cognito pre sign-up trigger behavior for federated users
    (`PreSignUp_ExternalProvider`)
  - FullCalendar v6 runtime style injection under a strict CSP
  - **New AWS accounts' Lambda concurrency quota.** It can be as low as 10,
    which would make SEC-API-3's reserved concurrency of 10 impossible.
    Request a quota increase, or lower the reservation.
