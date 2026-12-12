---
name: Hotel aspects
description: Aspect-based hotel search that reads like a station departure board.
colors:
  mulberry-rail: "#5b1a3a"
  mulberry-rail-hover: "#74274c"
  on-rail: "#ffffff"
  rail-muted: "#e3c3d2"
  ground: "#f7f3f5"
  paper: "#ffffff"
  ink-text: "#21151b"
  muted-text: "#5d5258"
  rule: "#e4dbe0"
  rule-strong: "#bdaeb6"
  track: "#ebe3e7"
  signal-lime: "#b8e62e"
  signal-lime-soft: "#eef8cf"
  aspect-column: "#f6fbe6"
  sentiment-positive: "#1f6fb2"
  sentiment-neutral: "#8d9096"
  sentiment-negative: "#b0213b"
  action-lava: "#e8501b"
  action-lava-hover: "#cc4413"
  error-surface: "#fbeae6"
  error-rule: "#efc3b9"
typography:
  display:
    fontFamily: "Barlow, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "2.25rem"
    fontWeight: 700
    lineHeight: 1.15
    letterSpacing: "-0.01em"
  headline:
    fontFamily: "Barlow, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "1.5rem"
    fontWeight: 700
    lineHeight: 1.2
  plate:
    fontFamily: "Barlow, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "1.75rem"
    fontWeight: 700
    lineHeight: 1.1
    letterSpacing: "0.04em"
  score:
    fontFamily: "Barlow, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "1.375rem"
    fontWeight: 700
    lineHeight: 1.1
    fontFeature: "tnum"
  title:
    fontFamily: "Barlow, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 600
    lineHeight: 1.5
  body:
    fontFamily: "Barlow, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.5
    fontFeature: "tnum"
  label:
    fontFamily: "Barlow, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "0.75rem"
    fontWeight: 600
    letterSpacing: "0.08em"
rounded:
  sm: "2px"
  lg: "8px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "12px"
  lg: "16px"
  xl: "24px"
  2xl: "32px"
  3xl: "48px"
components:
  rail:
    backgroundColor: "{colors.mulberry-rail}"
    textColor: "{colors.on-rail}"
    height: "56px"
    padding: "0 24px"
  button-primary:
    backgroundColor: "{colors.action-lava}"
    textColor: "{colors.on-rail}"
    rounded: "{rounded.sm}"
    height: "44px"
    padding: "0 18px"
  button-primary-hover:
    backgroundColor: "{colors.action-lava-hover}"
  button-ghost:
    textColor: "{colors.mulberry-rail}"
    rounded: "{rounded.sm}"
    height: "44px"
    padding: "0 18px"
  button-ghost-hover:
    backgroundColor: "{colors.paper}"
  input-search:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink-text}"
    rounded: "{rounded.sm}"
    height: "64px"
    padding: "0 8px 0 20px"
  chip:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink-text}"
    rounded: "{rounded.sm}"
    height: "40px"
    padding: "0 14px"
  chip-selected:
    backgroundColor: "{colors.signal-lime-soft}"
  city-plate:
    backgroundColor: "{colors.mulberry-rail}"
    textColor: "{colors.on-rail}"
    typography: "{typography.plate}"
    rounded: "{rounded.sm}"
    padding: "14px 16px"
  board-header:
    backgroundColor: "{colors.mulberry-rail}"
    textColor: "{colors.on-rail}"
    typography: "{typography.label}"
    padding: "10px 12px"
  board-header-aspect:
    backgroundColor: "{colors.signal-lime}"
    textColor: "{colors.mulberry-rail}"
  board-cell-aspect:
    backgroundColor: "{colors.aspect-column}"
    typography: "{typography.score}"
    padding: "12px"
  rank-plate:
    backgroundColor: "{colors.mulberry-rail}"
    textColor: "{colors.on-rail}"
    rounded: "{rounded.sm}"
    size: "28px"
  rank-plate-active:
    backgroundColor: "{colors.signal-lime}"
    textColor: "{colors.mulberry-rail}"
  page-button:
    backgroundColor: "{colors.paper}"
    rounded: "{rounded.sm}"
    size: "40px"
  page-button-current:
    backgroundColor: "{colors.action-lava}"
    textColor: "{colors.on-rail}"
  back-button:
    backgroundColor: "{colors.action-lava}"
    textColor: "{colors.on-rail}"
    size: "44px"
  rank-marker:
    backgroundColor: "{colors.action-lava}"
    textColor: "{colors.on-rail}"
    size: "30px"
  city-pin:
    backgroundColor: "{colors.action-lava}"
    size: "24px 32px"
  icon-tile:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.mulberry-rail}"
    rounded: "{rounded.lg}"
    size: "80px"
  dialog:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink-text}"
    rounded: "{rounded.lg}"
    width: "820px"
---

# Design System: Hotel aspects

## Overview

**Creative North Star: "The Station Timetable"**

Hotels are listed the way a station board lists departures: aligned columns, thin rules, numbers that line up, and one column that holds the thing you came for. The searched aspect is that column. It is the only bright thing on the screen, so the eye lands on it first and reads straight down. Everything else is a deep mulberry rail, a pale mulberry-grey ground, white paper, and near-black text.

The system is for an Operate surface: someone picking a hotel by one aspect. Its character comes from precise details: signage type on the city plate, column rules in the ranking, square-ish plates for ranks and map markers. There's no decoration. The design rejects the booking-site default of photo cards with star badges. A hotel is a row on a board, not a card in a grid. Decoration is limited to the search page, all added at Niaz's request in bolt F02 and none of it carrying information: the icon tile beside the heading, which cycles through 30 hotel icons, and two background illustrations in the side gutters, a dashed flight path on the left and a hotel room on the right.

Density is medium. Board cells carry 12px padding, body type is 1rem and above, and the board leaves room for a map beside it on desktop. Motion is short and functional: a 120 ms colour change on hover, and a 200 to 260 ms ease-out when the location step or the hotel dialog opens. All of it collapses to near zero under reduced motion. The icon tile is the one thing that moves on its own: a 200 ms crossfade every 3 seconds, which stops while hovered and doesn't run at all under reduced motion. **Known gap (Niaz's call, 2026-12-11):** it has no pause button, so it misses WCAG 2.2.2, which asks for a way to pause anything that moves on its own for more than 5 seconds. Hover is the only pause.

**Key Characteristics:**
- One bright accent (lime) that marks only the searched aspect and the current selection.
- Mulberry carries structure: the rail, board headers and plates.
- Lava marks what you can press: filled buttons, the back button, the current page, rank markers, your pin and the city pins.
- Signage type: Barlow, uppercase and letter-spaced, only on plates and column headers.
- Tabular figures everywhere, so scores and counts line up down the column.
- Flat surfaces separated by 1px rules. Shadows only on things that float.

## Colors

A two-voice palette: a dark, structural mulberry and a single acid lime, on cool paper neutrals, with sentiment colours kept apart from both.

### Primary
- **Mulberry Rail** (`mulberry-rail`): the structure colour. The header rail, board column headers, city plates, rank plates in the board, the pressed list/map toggle, the decorative icon tile's stroke and the keyboard focus ring on light surfaces. White text on it measures 12.70:1.
- **Mulberry Rail, Lit** (`mulberry-rail-hover`): the thin rules between board header cells.

### Action
- **Lava** (`action-lava`): what you can press. Filled buttons, the round back button, the current page button, the map's rank markers, the dropped pin and the city pins. Hover darkens to **Lava, Deep** (`action-lava-hover`, #cc4413). It's a second accent beside lime by Niaz's choice (2026-12-11); lime still marks only the searched aspect and the current selection.
- **Known contrast exception.** White labels on lava measure 3.75:1. That passes the 3:1 minimum for large text and for shapes, but not WCAG AA's 4.5:1 for normal-size text such as button labels and rank numbers. Niaz chose white over ink labels (4.71:1). The design detector reports this pair, and it's the one finding allowed. On hover the label reads at 4.77:1.

### Secondary
- **Signal Lime** (`signal-lime`): the searched aspect and the active selection, and nothing else. The aspect column header, the active row's aspect cell, the query tag in the results bar, the active rank plate and map marker, and the focus ring on mulberry surfaces. Mulberry text on it measures 8.71:1.
- **Lime Wash** (`signal-lime-soft`): the quiet form of the accent. Autocomplete highlight, selected chip, the active board row, text selection, and the highlight behind the aspect word inside a review.
- **Aspect Column Tint** (`aspect-column`): the faint lime behind every cell of the searched-aspect column, so the column reads as one band even at rest.

### Tertiary
- **Positive Blue** (`sentiment-positive`): positive sentiment. It's blue on purpose, so praise never reads as the lime selection or the mulberry structure. 5.28:1 on paper.
- **Neutral Grey** (`sentiment-neutral`): neutral sentiment in bars and legends. Text labels use the darker #62656b.
- **Crimson** (`sentiment-negative`, #b0213b): negative sentiment, error text, invalid-field borders and the error plate. It replaced rust (#b84a1f) in bolt F02, because rust sits close to lava (ΔE 21) and a complaint would read as a button. 6.72:1 on paper, 6.11:1 on the ground.

### Neutral
- **Mulberry Ground** (`ground`): the page background behind the board and the search view.
- **Paper** (`paper`): every surface that holds content: search field, board, dialog, chips, state panels.
- **Ink** (`ink-text`): all primary text. 16.08:1 on ground, 17.68:1 on paper.
- **Muted Ink** (`muted-text`): secondary text: counts, hints, sub-lines, legends. 6.79:1 on ground.
- **Rule** (`rule`): 1px dividers: board rows and columns, section breaks, panel borders.
- **Strong Rule** (`rule-strong`): borders on controls (chips, selects, page buttons, ghost buttons) and the city-average bar.
- **Track** (`track`): the empty part of bars, and loading skeletons.
- **Rail Muted** (`rail-muted`): secondary text on the mulberry rail and dialog header. 7.86:1.
- **Error Surface / Error Rule** (`error-surface`, `error-rule`): the "no city here" plate and error panels. Crimson on Error Surface measures 5.76:1, so the darker rust workaround the plate needed before is gone. The plate's sub-line uses a deep crimson, #7a1428 (9.2:1).

### Named Rules
**The One Bold Column Rule.** Lime marks the searched aspect and the active selection, and nothing else. If lime appears anywhere that isn't the aspect or the current choice, it's a bug.

**The Sentiment Is Not Brand Rule.** Positive is blue and negative is crimson. Neither may be lime, green, mulberry, red-violet or the lava action orange, so sentiment never reads as selection, structure or something to press.

## Typography

**Display Font:** Barlow (with system-ui, -apple-system, Segoe UI, sans-serif)
**Body Font:** Barlow (same stack)

**Character:** One DIN-like signage sans for everything, self-hosted at weights 400, 500, 600 and 700. Hierarchy comes from size and weight, plus uppercase tracking where something should read like a sign.

### Hierarchy
- **Display** (700, 2.25rem, 1.15, −0.01em): the search view's one heading. It drops to 1.75rem on phones.
- **Plate** (700, 1.75rem, 1.1, +0.04em, uppercase): the city plate, the station sign. The inline version in the results bar uses the same tracking at body size.
- **Headline** (700, 1.5rem, 1.2): section and dialog headings, such as the list head, location step and hotel name.
- **Score** (700, 1.375rem, 1.1, tabular): the aspect score in the board's bold column. It's the largest number on the results screen.
- **Title** (600, 1.0625rem): hotel names in the board, dialog section heads, review text.
- **Body** (400, 1rem, 1.5, tabular): everything else. Review text is capped at 68ch, and state messages at 60ch.
- **Label** (600, 0.75rem, +0.08em, uppercase): board and mini-table column headers only.

### Named Rules
**The Signage Rule.** Uppercase with letter-spacing is reserved for the city plate and column headers. Body copy, buttons and hotel names are never uppercase.

**The Tabular Figures Rule.** Every number is set in tabular figures (`font-variant-numeric: tabular-nums` on the body), so a column of scores lines up digit for digit.

## Layout

- **Rail.** A sticky 56px mulberry rail sits on every view. It holds the brand at the left and a note at the right.
- **Search view.**
  - Content is a single centred column, 760px max, with the heading in the upper third of the viewport.
  - Example aspects sit as a row at the bottom of the first viewport.
  - Once an aspect is entered, the location step opens below as a two-column grid: the map, then a 340px panel holding the city plate and Search button.
- **Results view.**
  - A query bar runs across the top: the aspect tag, the city plate, and a change-search button.
  - Below it, a 45 / 55 split: the map on the left, the ranked board on the right, which scrolls independently.
  - The board fills its column with 24px side padding, and a pager sits under it.
- **Hotel dialog.** It's 820px max, centred over a mulberry-tinted backdrop, with a sticky mulberry header. Inside, two-column grids (aspect comparison and sentiment; strongest and weakest aspects) stack to one column on phones.
- **Spacing.** Built on a 4px step: 4, 8, 12, 16, 24, 32, 48. Panels use 24px padding (16px on phones), and board cells 12px.
- **Breakpoints.**
  - **960px:** the location step stacks with the map on top, and results switch to a list/map toggle showing one pane at a time.
  - **640px:** side padding drops to 16px, the board loses its side borders and the "from your pin" part of each distance, and the dialog goes full-screen.

## Elevation & Depth

The system is flat. Surfaces are separated by 1px rules and the step from ground to paper, not by shadow. Shadows appear only on elements that float over other content, and each is tinted mulberry rather than grey so it belongs to the palette.

### Shadow Vocabulary
- **Search lift** (`box-shadow: 0 6px 20px -12px rgba(91, 26, 58, 0.28)`): under the search field, the one resting shadow, marking it as the place to start.
- **Dropdown** (`box-shadow: 0 12px 28px -14px rgba(91, 26, 58, 0.32)`): the autocomplete list.
- **Marker** (`box-shadow: 0 2px 6px -1px rgba(0, 0, 0, 0.35)`): rank markers on the map, so they separate from map tiles.
- **Dialog** (`box-shadow: 0 24px 60px -20px rgba(45, 12, 28, 0.5)`): the hotel dialog, over a `rgba(45, 12, 28, 0.55)` backdrop.

### Named Rules
**The Float-Only Rule.** A shadow means "this sits above the page". Board rows, chips, buttons and state panels never get one, including on hover.

## Shapes

Corners are nearly square: 2px on everything (buttons, inputs, chips, plates, rank markers, review boxes, bars), so controls read as signs and plates rather than pills. The exceptions: the hotel dialog and the home page's icon tile use 8px, and the results page's back button is a 44px circle, at Niaz's request (bolt F02), so the way back is the one round thing on the screen. On phones, where it fills the screen, it drops to square corners. Rules are 1px solid. A dashed 1px rule marks only empty or placeholder states, such as the empty city plate. Legend swatches and sentiment dots are 8 to 10px squares with 1px corners, never circles.

## Components

### Buttons
- **Shape:** nearly square (2px), 44px tall (48px inside the search field, 40px in compact bars), weight 600.
- **Primary:** lava fill, white text, 18px side padding. Hover darkens to Lava, Deep. Disabled turns grey (#c9ccd2 fill, #50545b text) with a not-allowed cursor.
- **Ghost:** no fill, mulberry text, Strong Rule border. Hover gives a paper fill and a mulberry border.
- **Focus:** a 3px mulberry outline with 2px offset on light surfaces, lime on mulberry surfaces. Colour changes run 120 ms; nothing lifts or scales.

### Chips
- **Style:** paper, Strong Rule border, 2px corners, 40px tall, weight 500, with a muted mention count after the label.
- **State:** hover darkens the border to mulberry. Selected (`aria-pressed`) gets the Lime Wash fill and a mulberry border.

### Inputs / Fields
- **Search field:** the signature input. 64px tall on paper with a 2px mulberry border and the Search lift shadow. The text is 1.25rem weight 500, with a mulberry caret.
- **Focus:** a 3px lime outline inside a 5px mulberry ring, the most emphatic focus state in the system, because typing an aspect is the start of every task.
- **Error:** the border turns crimson, and the hint below turns crimson weight 500.
- **Autocomplete:** a paper list with a Strong Rule border and the Dropdown shadow. The active option gets Lime Wash, with the count in muted text on the right.

### Navigation
- **Rail:** on the search page only. The brand is in white at 700 / 1.125rem, with a GitHub link (mark plus "GitHub", Rail Muted, white on hover) on the right that opens the repository in a new tab. There's no nav menu.
- **Back button:** the results page has no rail. Its query bar ends with a 44px lava circle at the right edge, holding a white left arrow, named "Back to search", which returns to the search page with the aspect and pin kept.
- **City pins:** on the location map, one 24 by 32px lava pin with a white dot per city, at the city's centre; the city's name shows on hover and is the pin's accessible name. Your pin is larger, with a lime dot, and the city your pin is in loses its own city pin, so the two never overlap. Clicking one, or Tab then Enter, drops your pin there, zooms in one level and centres the map on the city. They hide at zoom 10 and closer, so they don't sit on hotels. They replace the old "pick a city" dropdown.
- **Background art:** removed from the search page for now (Niaz, 2026-12-11). The two drawings are kept in `web/src/assets/` (`home-flight.svg`, `home-bedroom.svg`) to bring back later. When they were shown, each sat in a side gutter beside the 760px column, sized to the gutter minus 32px, hidden below 1200px wide, `aria-hidden` with empty alt text.
- **Icon tile:** an 80px paper square with a Rule border and 8px corners, left of the search heading (above it on phones), showing one 44px Tabler outline icon in mulberry. The tile is hidden from screen readers.
- **Pager:** 40px square page buttons on paper with Strong Rule borders. The current page is lava-filled with white text, and disabled arrows are grey. A muted "11 to 20 of 280" sits on the left.

### City Plate (signature)
The station sign. It's a mulberry block, at least 84px tall, with the city name in Plate type (uppercase, +0.04em) and a muted sub-line. It has three states:
- **Resolved:** the mulberry block.
- **Empty:** dashed Strong Rule border, muted sentence-case text.
- **None found:** Error Surface with crimson text. See the contrast note under Colors.

An inline version (a mulberry tag with uppercase city) sits in the results bar.

### Timetable Board (signature)
The ranked list, built as a real table.
- **Header:** a mulberry header row in Label type with Mulberry Rail, Lit rules between cells. The searched-aspect header is lime with mulberry text.
- **Cells:** rows are separated by 1px Rules, with vertical Rules between columns.
- **Columns:** the rank column holds a 28px mulberry rank plate. The aspect column is right-aligned on the Aspect Column Tint, in Score type. The other number columns are right-aligned and muted.
- **States:** hover tints the row faintly. The active row gets Lime Wash, its aspect cell goes full lime, and its rank plate turns lime with a mulberry inset ring.
- **Hotel names:** Title-weight links that show a mulberry underline on row hover.

### Rank Markers
Map markers are 30px square plates in lava with a white 2px border, the rank number in white 700 weight, and the Marker shadow. The active marker turns lime with a mulberry border and scales to 1.18. The dropped location pin is a separate drawn pin in lava, not a plate.

### Hotel Dialog
It has a sticky mulberry header with the hotel name in Headline type, a muted sub-line, and the close button at the right. The reference UI also shows the overall guest score there; the API contract has no overall score, so the Vue build leaves it out. The body sections are divided by Rules.
- **Aspect comparison:** horizontal bars, mulberry for the hotel and Strong Rule grey for the city average, on Track. Scores can be negative, so the bars grow from a centre zero line. Every hotel's bars run from −1 to +1, so bar lengths compare across hotels; a score past ±1 fills its half, and the number shows the real value. The second bar is labelled "{city} average", or "All-cities average" when the city borrows it, and a muted line under the bars gives the hotel's own plain average.
- **Strongest and weakest aspects:** mini tables with uppercase muted headers.
- **Best reviews:** reviews in 2px boxes. The aspect word is highlighted with Lime Wash and a 2px lime underline. The reference UI also sets the opinion word bold; the API doesn't return where the opinion sits in the text, so the Vue build marks the aspect only.

The sentiment split bar (blue, grey, crimson segments with a square-swatch legend) is styled here but is **not in bolt F01** (backlog.md, item 1).

### States
Empty, loading and error panels are paper with a Rule border, a Headline-sized heading, muted body capped at 60ch, and chip or button actions. Error panels use the Error Rule border and a crimson heading. Loading uses 12px shimmer skeletons on Track.

## Do's and Don'ts

### Do:
- **Do** keep lime to the searched aspect and the current selection (The One Bold Column Rule).
- **Do** set every number in tabular figures, and right-align numeric columns.
- **Do** use 2px corners on controls and plates. Reserve 8px for the one large floating container.
- **Do** separate surfaces with 1px Rules and the ground-to-paper step, not shadows.
- **Do** give every interactive element a visible 3px focus ring: mulberry on light surfaces, lime on mulberry ones.
- **Do** keep sentiment in blue (positive), grey (neutral) and crimson (negative).

### Don't:
- **Don't** present hotels as photo cards with star badges. A hotel is a row on the board.
- **Don't** use uppercase or letter-spacing outside the city plate and column headers.
- **Don't** add shadows or hover lifts to rows, chips, buttons or panels.
- **Don't** introduce a third accent colour, or use lime as decoration. Lava is the one second accent, and it marks only what you can press.
- **Don't** round controls into pills or use circular badges; plates and markers stay square-ish. The back button is the one circle.
- **Don't** colour sentiment in green, lime, mulberry or red-violet.
