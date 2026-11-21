# Design

This document defines the visual language for the flying club booking app.
All UI work should draw from these principles and tokens. When a decision
isn't covered here, favor clarity and restraint, and propose an addition to
this file rather than inventing a one-off style.

## Principles

- **Dark mode first.** Near-black backgrounds; cards separated by subtle
  shade steps rather than borders.
- **One accent color.** Sky blue, used sparingly for primary actions, the
  active state, and key numbers. If everything is blue, nothing is.
- **One dominant element per screen.** Each screen has a single focal point
  (e.g., the "Next flight" card on Home). Everything else is secondary.
- **Generous negative space.** Let content breathe; avoid dense tables on
  mobile.
- **Numbers are first-class.** Times, Hobbs hours, and dates use tabular
  numerals and consistent formatting.
- **Actions live in bottom sheets.** Booking, cancelling, and logging time
  open as bottom sheets on mobile and centered dialogs on desktop.
- **Quick, understated motion.** 150–200 ms ease-out transitions; no bouncy
  or decorative animation.
- **Mobile first.** Design for a phone at the airport, then scale up.

## Color tokens

| Token          | Value     | Use                                      |
|----------------|-----------|------------------------------------------|
| bg             | #0B0F14   | App background                           |
| surface        | #141A22   | Cards                                    |
| surface-raised | #1C2430   | Sheets, dialogs, hovered cards           |
| border-subtle  | #243041   | Decorative dividers only (see note)      |
| text           | #F2F5F8   | Primary text                             |
| text-muted     | #8A97A8   | Secondary text, labels                   |
| accent         | #3B9EFF   | Primary buttons, active states, links    |
| accent-hover   | #6BB6FF   | Hover / pressed                          |
| success        | #2ECC71   | Aircraft available, confirmations        |
| warning        | #F5A623   | Booked, maintenance due soon             |
| danger         | #FF5A5F   | Unavailable, errors, destructive actions |

Values are a starting point; adjust by eye using the swatch page. Any
adjustment must keep the contrast ratios in the Accessibility section.

`border-subtle` is decorative only. Its contrast (1.2–1.4:1) is too low to
mark the edge of anything interactive, such as an input, a button or a
checkbox. Interactive boundaries use `text-muted` or `accent`.

## Weather (flight category) tokens

Reserved exclusively for weather. Never use these for UI actions or status.

| Token        | Value     | Category |
|--------------|-----------|----------|
| wx-vfr       | #2ECC71   | VFR      |
| wx-mvfr      | #4F67DB   | MVFR     |
| wx-ifr       | #FF3B30   | IFR      |
| wx-lifr      | #D63AF9   | LIFR     |

Flight category is always shown with its text label (e.g., "MVFR"), never by
color alone. MVFR blue must remain visibly distinct from the accent color.

Weather colors appear only as a dot or chip fill next to the text label.
They are never used as the color of text. Each one meets 3:1 non-text
contrast against `bg`, `surface` and `surface-raised`. `wx-mvfr` was changed
from #2F5BD8, which measured 2.68:1 on `surface-raised`, to #4F67DB, which
measures 3.20:1 at its lowest. Its indigo hue keeps it apart from the sky-blue
accent.

## Typography

- Typeface: Inter, with system sans-serif fallback.
- Tabular numerals (`font-variant-numeric: tabular-nums`) for all times,
  hours, and dates.
- Scale:
  - Display: 40px / 600 — the single dominant number or headline
  - Title: 24px / 600
  - Heading: 18px / 600
  - Body: 16px / 400
  - Label: 13px / 500, text-muted
- Times in 24-hour format with local time zone; show Zulu where pilots
  expect it (weather, flight planning).

## Spacing, radius, elevation

- Spacing on a 4px grid; common steps 8, 12, 16, 24, 32, 48.
- Radius: 12px for cards, 20px top corners for bottom sheets, full pill for
  status chips and primary buttons.
- No drop shadows on cards; elevation is expressed by surface shade
  (bg → surface → surface-raised).

## Components

- **Primary button:** accent background, dark text, pill shape. One per
  screen where possible.
- **Secondary button:** surface-raised background, text color.
- **Destructive button:** danger background with dark (`bg`) text, pill
  shape. Always used inside a confirmation step. Never use white text on
  `danger`: it measures 2.79:1 and fails AA.
- **Form input:** `bg` fill, 1px `text-muted` border. On focus, a 2px
  `accent` border plus the focus ring.
- **Status chip:** small pill with status color dot and label
  (Available, Booked, Unavailable). "Grounded" is reserved for when
  maintenance status tracking is in scope.
- **Card:** surface background, 16–24px padding, no border.
- **Bottom sheet:** surface-raised, drag handle, primary action pinned to
  the bottom.
- **Icons:** Lucide, 20px default, stroke style. No third-party
  illustrations. Third-party brand marks are allowed where a provider's
  guidelines require them, such as Google's sign-in button.

## Screen patterns

- **Home:** A dominant "Next flight" card — tail number, date and time,
  aircraft, and current flight category for the departure airport. Below
  it, today's aircraft list with status chips. Until weather is in scope,
  the card leaves out flight category.
- **Aircraft availability:** A horizontal timeline strip per aircraft for
  the selected day, showing booked blocks and maintenance windows. Tapping
  an open slot opens the booking sheet. Blocks are styled as follows:
  - bookings: `surface-raised` fill
  - the viewer's own bookings: `surface-raised` fill plus a 2px `accent`
    outline
  - unavailability: a `danger` diagonal hatch plus the text label
    "Unavailable"
- **Aircraft list:** Each row shows tail number, type, status chip, and
  Hobbs hours remaining until the next inspection. Until Hobbs tracking is
  in scope, the row leaves out Hobbs hours.
- **Booking sheet:** Aircraft, start/end time, optional instructor, notes.
  Conflicts are shown inline before submission.

## Email

Email clients render dark backgrounds unreliably, and their own dark modes
can invert colors. So emails don't follow dark mode first. Instead they use:

- a light neutral background, white or near-white
- `#0B0F14` text
- `accent` for links only
- no web fonts, using the system font stack

## Themes

The app is dark only for now. A light theme may be added if trial users find
the dark interface hard to read in bright sunlight. If one is wanted, propose
its tokens here first.

## Accessibility

- Text meets WCAG 2.2 AA contrast against its background.
- Boundaries of interactive elements, and other meaningful non-text marks,
  meet 3:1 against their background.
- Status and weather are never conveyed by color alone; always pair with a
  label or icon.
- All interactive elements are keyboard reachable with a visible focus ring
  in the accent color.
- Tap targets are at least 44×44px.

## Boundaries

- All visual assets are original or from openly licensed sources (Lucide,
  Inter).
- The repository may name the providers, tools and services the app uses.
- The app's interface must not copy or imitate another company's product,
  branding or design.
