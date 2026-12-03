# Neon Dragon

A personalized ivory-and-scarlet name tag with a four-legged red dragon that walks, flies, breathes fire, and eats contracts.

## Usage

Open **Neon Dragon** from the badge menu to meet Redline Dragon, a rounded red dragon
with a golden belly and white horns beneath the **Edward Li** name tag.
The ivory, charcoal, and red palette is inspired by the supplied Crosby website
screenshot; Redline Dragon's artwork is adapted from the user-provided dragon illustration.

The badge displays the complete tagline:
"Ask me about my dragon or legal review of commercial contracts!"

| Control | Action |
| --- | --- |
| UP | Open the dedicated LinkedIn QR screen. Press BACK there to return. |
| DOWN | Cycle the selected contract: NDA (1 food unit), DPA (2), MSA (3). |
| LEFT | Feed Redline Dragon the selected contract. Each food unit adds 18 fullness points, up to 100. |
| SELECT | Play together: Redline Dragon hops with hearts, and about one play in three (always by the third) it breathes fire. |
| RIGHT | Redline Dragon flaps its wings and flies across to the other side of the strip. |
| MENU | Cycle Scarlet, Ink, and Charcoal accent colors. |
| BACK | Toggle companion mode and a quieter name-tag display, or return from the QR screen. |
| HOME | Save and return to the badge menu. |

The name, tagline, and status row sit above a full-width strip where Redline Dragon
trots on four legs to random spots, faces the way it walks, pauses, and sometimes sits
and blinks. A speech bubble follows it. Feeding shows the contract being chomped.
Snacks and joy decrease gently only
while companion mode is open; Redline Dragon never dies and there is no offline decay.
Name-tag mode hides the meters and pauses their decay, but keeps the animation
and interactions available. The selected contract is shown beside the snacks
meter. Needs, colors, and display mode are saved after
interactions and on normal exit. An abrupt power loss can discard decay since
the last save.
The LinkedIn screen shows a QR code and profile photo when you add your own
`assets/linkedin_qr.png` (160x160, with a white quiet zone) and
`assets/linkedin_photo.png` (44x44). They are not included in this repository;
without them the screen shows a placeholder.

## Customization

Edit `DISPLAY_NAME`, `TAGLINE`, and `DRAGON_NAME` near the top of `__init__.py`.
The name shrinks to fit; the current tagline wraps onto two lines.
The 4x3 dragon sprite sheet (walk, stand, blink, fire, sit, and wing-flap
frames, each 100x88, facing left and mirrored at runtime) is in `assets/dragon.png`,
with its matching
24x24 menu portrait in `icon.png`.

## Requirements

Requires the Universe 2026 firmware and its bundled
`/system/assets/fonts/DynaPuff-Medium.af` font. No Wi-Fi, credentials, network,
or additional hardware is needed. Saved data uses the `neon_dragon` state key.

Preview in the Badge Simulator before deploying. On a physical badge, check
the menu icon, all five app controls, HOME/reopen persistence, and controls in
both orientations.
