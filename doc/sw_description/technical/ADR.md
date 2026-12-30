# Architecture Decision Records (ADR)

The design decisions of the project and why they were made, so that nobody (a person or an AI agent) undoes them
without knowing. Read this before changing a design. The details of how things work are in the other pages: this one
only says what was chosen, and what it rules out.

Each record (ADR-1, ADR-2...) has a number that is never reused, a status and a date:

- **Accepted:** decided by the owner of the project. Follow it.
- **Proposed:** recommended, waiting for the owner. Don't build against it until it's accepted.
- **Replaced by ADR-n:** a later decision changed it. It stays here as history.

A new decision gets the next number at the end. To change one, add a new decision and mark the old one as replaced:
never rewrite an accepted decision.

## ADR-1. Rendering stays in the modes

- **Status:** Accepted, 2026-12-24.
- **Decision:** each mode calls `rendering.render` itself, with its own rows and options. There's no shared layer
  between the modes and the rendering.
- **Reason:** the refactor that moved it into helpers was tried and reverted: the modes read better top to bottom.
- **Rules out:** moving code around only for structure, or a helper for something used once.

## ADR-2. Every gym image has six rows

- **Status:** Accepted, 2026-12-24.
- **Decision:** gym_start and gym_finish draw `GYM_SIZE` rows, the missing ones left empty.
- **Reason:** every gym image has the same height, so they line up in the summary and side by side.

## ADR-3. With the tributes clause, gym_start takes six pairs

- **Status:** Accepted, 2026-12-24.
- **Decision:** with the tributes clause, the team is six pairs, or every pair available if there are fewer. Without
  it, 1 to 6.
- **Reason:** with tributes, a smaller team would avoid giving tributes.

## ADR-4. A defeat keeps the level cap and gets its own image

- **Status:** Accepted, 2026-12-29.
- **Decision:** when the whole team dies and other pairs can still fight, gym_finish draws a new numbered
  `_defeat` image (Defeat!, the cracked Poké Ball and the laurel), never replacing an earlier one, empties the
  leader's team and keeps the level cap. No tributes are asked. The program checks for itself whether every Pokémon
  died, without asking.
- **Reason:** the players retry the same leader; every defeat stays as a record for the summary.

## ADR-5. The program never ends a run by itself

- **Status:** Accepted, 2026-12-29.
- **Decision:** after a wipe, or when gym_start has no pair left, the program warns and asks whether to end the run
  (Enter = no).
- **Reason:** the players decide: they may want to fix the list by hand first.

## ADR-6. The summary is the gym images in order

- **Status:** Accepted, 2026-12-29.
- **Decision:** end_run's summary takes the images of `images/gyms/` in the order fought: each gym's defeats, then its
  end image, or else its start image. It doesn't need to know which images are defeats.
- **Reason:** simple, and it shows whatever happened.

## ADR-7. Box doesn't copy an open pokemon_list.xlsx

- **Status:** Accepted, 2026-12-29.
- **Decision:** when the list is locked (open in Excel), the program asks the user to close it and retries
  (`files.retry_if_locked`). It doesn't work on a temporary copy.
- **Reason:** tried and reverted: a copy can drift from what the players are editing.

## ADR-8. Images from others aren't put in the program

- **Status:** Accepted, 2026-12-29.
- **Decision:** images with a watermark or from a third party (such as a reference picture) are only references.
  What goes in `app/static/images/` is made for the project or cut from the owner's own files.
- **Reason:** licences and credit.

## ADR-9. No unofficial WhatsApp servers

- **Status:** Accepted, 2026-12-29.
- **Decision:** to share an image, the program can copy it to the clipboard or open its folder. Sending through
  WhatsApp Web needs the user's confirmation for every message. No unofficial WhatsApp MCP servers or libraries.
- **Reason:** they break WhatsApp's terms (the account can be banned) and would read every chat.

## ADR-10. Images are rendered whole, every time

- **Status:** Accepted, 2026-12-30.
- **Decision:** box, gym and encounters draw the whole image each time, with no templates or stitched pieces.
- **Reason:** measured: a gym image takes about 0.36 s, and templates would save about 0.1 s; box takes 0.24 s with 6
  rows and 0.72 s with 42, and about 40% of that is saving the PNG. The design stays easy to change.
- **Rules out:** templates of static pieces (backgrounds, headers, banners) made once and reused; that ToDo item was
  removed. If speed ever matters, measure first: saving the PNG is the biggest share.

## ADR-11. The CLI stays when the web service comes

- **Status:** Accepted, 2026-12-30.
- **Decision:** the web service and the CLI share one service layer: the logic of each mode, split from its questions.
  The CLI asks in the terminal, the web through forms; both call the same functions and the same `render`. Images
  are cached by a hash of their rows and options.
- **Reason:** one set of logic and tests for both.
