# Intent: flying club aircraft booking site

Author: Bob McCarter (club member; product owner and maintainer).
Status: draft.

Bob has all decision rights on this project. He is building it on his own
initiative to show the club officers; the officers have not yet been asked
to adopt it.

## Problem

Our flying club (about 40 members, two airplanes) books aircraft on
bookourplane.com, a free third-party site. It works for basic booking:
members log in, see a calendar for both airplanes, and reserve an open slot.

The site depends on legacy code and, as far as we know, a single outside
maintainer. It goes down for short periods from time to time. If the
maintainer loses interest or becomes unavailable, the site could go offline
with nobody able to restore it, and members would have no way to book the
airplanes. The club has no control over that risk.

The current site also falls short in a few ways:

- No email reminders before an upcoming reservation.
- A dated interface.
- No member directory.
- No place to keep club documents such as meeting minutes and the club
  charter.

## Proposed outcome

A booking site the club controls, built on current technology. It replaces
the current site and adds a few things the club has wanted.

- **Booking:** Logged-in members see a calendar for both airplanes and book
  any open slot. The only rule is that an airplane can't be booked by two
  people at the same time.
- **Booking with an instructor:** When booking, a member can choose to fly
  with one of the club's instructors.
- **Booking confirmation:** When a member books an airplane, they get a
  confirmation email. The email lets them add the reservation to Google
  Calendar or Outlook.
- **Reminders:** Members get an email reminder 24 hours before each
  reservation.
- **Modern interface:** It's easy to use on a phone at the airport and on a
  computer at home. The look and feel follow `docs/design.md`.
- **Member directory:** Logged-in members can look up any other member's
  name, email address and phone number. Members can't hide these details;
  being listed is part of membership.
- **Club documents:** Officers can upload meeting minutes and the club
  charter. Any logged-in member can read them.
- **Officer administration:** Any officer can be an admin. Admins handle
  day-to-day administration through the site without technical skills or
  touching code.

What success looks like:

1. A working site that a group of members can try out.
2. Bob improves it based on their feedback until they're happy with it.
3. Bob shows it to the officers and they want the club to use it.
4. Eventually the whole club books on the new site and stops using
   bookourplane.com.

### Start basic, then add features

The first trial version only needs to be a working site members can try:
log in, see the two airplanes' calendars, and book without double-booking.
Everything else in the list above is added afterward, one feature at a
time, in whatever order Bob chooses based on member feedback.

### Out of scope for now

These weren't asked for and aren't part of this intent. Any of them could
come back as a separate intent later. *(Inferred from the interview; please
confirm.)*

- Billing members for flight time, and collecting payments or dues
- Checking pilot currency, medical certificates or aircraft checkouts
  before allowing a booking
- Replacing the club's accounting or treasurer records
- Logging Hobbs time, tracking maintenance due dates, and showing weather
  (mentioned in `docs/design.md`, but not requested yet)
- Serving more than one club

### Second goal: a portfolio project

Bob is also building this to show hands-on skill in the areas a target job
description asks for. The project should show real, working examples of:

- Working across multiple layers of the stack: frontend, API, database and
  infrastructure
- Designing and building APIs
- Delivering working software that real users rely on
- Relational databases
- Integrations with outside services, such as email, calendars and
  aviation weather data
- Containers
- Cloud platforms
- CI/CD
- Automated testing
- Automation scripts, such as scheduled reminder jobs
- Debugging and observability

This goal helps explain some choices that a club this size wouldn't
otherwise need, such as infrastructure as code and several layers of
automated tests. Those choices are fine as long as they don't break the cost
limit or make the site less reliable for members.

### Continuity: what improves and what doesn't

What improves:

- The code lives in a repository Bob controls and the club can see. It may
  later be open-sourced so other clubs can use it.
- Day-to-day administration doesn't depend on one person, because any
  officer can do it.

What doesn't: Bob is the only person who maintains the code, approves
changes, and holds the hosting account and the domain. No other officer has
emergency access to any of these. A second maintainer isn't planned for at
least five years. If Bob is unavailable, the site should keep running on its
own, but nobody else could fix it. This risk is accepted for now: the club is
trading an unknown outside maintainer for a known one inside the club.

## Affected users and systems

- **Members** (about 40 now, up to about 50): log in, book and cancel
  reservations, choose an instructor if they want one, get confirmations and
  reminders, use the directory, and read club documents.
- **Instructors:** members who are available to fly with other members.
  They can do exactly what a member can do and nothing more. The only
  difference is that members can pick them when booking.
- **Officers:** president, treasurer, secretary, head of maintenance, and a
  couple of additional voting officers. They have everything members have,
  plus they can upload club documents and act as admins. Officers are not
  technical.
- **Maintainer (Bob):** owns the code, the hosting account and the domain;
  reviews and approves changes; and keeps the site running.
- **bookourplane.com:** the current booking site, to be retired once the
  club switches over.
- **Email:** used to send booking confirmations and 24-hour reminders.
- **Members' personal calendars** (Google Calendar, Outlook): where members
  add their reservations from the confirmation email.

## Constraints

- **Scale is small:** 2 airplanes and about 40 to 50 members. Beyond what
  the portfolio goal calls for, the design shouldn't take on complexity for
  scale the club won't reach.
- **Admins are not technical.** Every routine admin task has to be possible
  through the site. *(Inferred from the interview; please confirm.)*
- **The site has to keep running without a developer stepping in day to
  day.** Members can't book airplanes when it's down, and no one but Bob can
  fix it, so reliability matters more than features. *(Inferred from the
  interview; please confirm.)*
- **Hosting costs at most $5 a month, and free is preferred.** The current
  site being free is one of its strengths. Hosting that only runs when
  someone uses the site, such as AWS Lambda, is acceptable and is the
  expected way to stay within budget.
- **Bob owns the hosting account and domain.**
- **It runs on AWS first and must be portable.** It may move to Google Cloud
  later, so it can't be tied to services only one provider offers.
- **The app runs in containers.** This is also what makes moving between
  cloud providers practical.
- **Python is the preferred language.** Bob works in Python now.
- **Use current, modern technology.** Part of the reason for replacing the
  current site is that its technology is dated. This has to stay compatible
  with the cost limit and with the site running reliably without anyone
  watching it.
- **Only members can get in.** Booking, the directory and club documents all
  require login.
- **No data migration.** At cutover, members create new accounts and
  re-enter their existing future bookings themselves.
- **No booking rules** beyond preventing overlapping reservations on the
  same airplane: no limits on length, advance booking or weekends.
- **One club for now.** The site serves a single club. If it works well, Bob
  may later make it available to other clubs. The design shouldn't build
  multi-club support now, but it shouldn't make it impossible either.
- **The code may be open-sourced later.** Club-specific data and secrets
  must stay out of the repository.
- **Naming other products is fine; imitating them isn't.** The repository
  may name providers and tools. The site must not copy another product's
  look or branding (see `docs/design.md`).

## Open questions

1. **Member accounts:** Who adds and removes members: officers, or anyone
   who signs up and gets approved? How do members log in: email and
   password, a login link sent by email, or a Google account? Who marks a
   member as an instructor or officer?
2. **Instructor bookings:**
   - Does the instructor get an email when someone books with them?
   - Can an instructor be booked on both airplanes at the same time, or
     should the site prevent that the same way it prevents double-booking an
     airplane?
   - Can members see whether an instructor is free before choosing them?
3. **Cancellations and changes:** If a member cancels or changes a booking,
   should they get an email? Should the entry in their calendar be updated
   or removed too?
4. **Maintenance:** Can an airplane be marked unavailable for maintenance?
   Who does that (presumably the head of maintenance), and what happens to
   bookings that already exist for that time?
5. **Trial and cutover:** How many members try the site first, and how are
   they chosen? Do the old and new sites run side by side during the trial?
   Bob decides when it's ready to show the officers, but does switching the
   whole club then need a vote?
