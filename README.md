# Redline Contracts Dragon

A GitHub Universe 2026 badge app: an ivory-and-scarlet name tag with Redline Dragon, a four-legged red pocket dragon that walks, flies, breathes fire, and eats contracts.

The app lives in [`badge/apps/neon_dragon`](badge/apps/neon_dragon/README.md), which lists its controls and customization options.

## Install on a badge

1. Put the badge in USB disk mode by opening the **Mass Storage** app or double-tapping RESET.
2. Copy `badge/apps/neon_dragon` into `apps/` on the `BADGER` volume.
3. Eject the volume, and the badge reboots to the menu.

Built for the [badger/home](https://github.com/badger/home) 2026 firmware.

## Tests

```bash
python3 -m unittest tests/test_neon_dragon.py
```

## License

[MIT](LICENSE)
