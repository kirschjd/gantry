# Phase 2 shopping list (draft, not ordered)

Drafted 2026-11-16 for John's review. Amazon where a match exists, as John prefers.
Prices are estimates; Amazon pages can't be read from here, so check each listing's price,
pack size, and dimensions before ordering. Nothing is ordered until John approves one
combined order (`docs/DECISIONS.md`, 2026-11-13).

Assumes the proposed simplification: the TMC2209 runs in standalone (step/dir) mode on
a breakout board, with motor current set once on its trim pot. No UART link, so no
terminal block, separate capacitor, or 1 k resistor.

| # | Item | Qty | Listing | Est. | Check before buying |
|---|---|---|---|---|---|
| 1 | TMC2209 driver, BIGTREETECH V1.3 | 4-pack (1 used, 3 spares) | [B07ZPYKL46](https://www.amazon.com/BIGTREETECH-TMC2209-Stepper-Stepstick-Motherboard/dp/B07ZPYKL46) | $15-25 | Heat sinks included |
| 2 | Stepper driver breakout board, screw terminals, step-size switches | 1 | [Yanmis B088HC5HCG](https://www.amazon.com/Expansion-DRV8825-Terminal-Connector-Printers/dp/B088HC5HCG) | $6-10 | Takes 12-30 V; has its own capacitor |
| 3 | GX16 9-pin plug + panel socket | 5 sets (2 used) | [DIYhz B07HM4GBG7](https://www.amazon.com/DIYhz-Circular-Aviation-Connector-Adapter/dp/B07HM4GBG7) | $12-20 | Solder cups; 9 pins |
| 4 | Cable chain 10 x 10 mm, R28, 1 m | 3 | [Klanata B0GR4HGCW3](https://www.amazon.com/Reinforced-Compatible-Electronic-Equipment-Industrial/dp/B0GR4HGCW3) | $25-40 | Listing says 14 x 17 mm outside: fits (limit 21 mm wide). Same brand for all 3 so they link. |
| 5 | Disc magnets 20 x 3 mm, N52 | about 12 (one 20-pack) | e.g. [B0D6L5H323](https://www.amazon.com/Generic-Neodymium-Magnet-Nickel-Highest/dp/B0D6L5H323) | $10-15 | Only if John's spares fall short; pockets get sized to whatever is used |
| 6 | E-stop, 22 mm mushroom, latching, 1NO + 1NC | 1 | [SCHIK B0C2LVZLRN](https://www.amazon.com/SCHIK-Mushroom-Latching-Emergency-Waterproof/dp/B0C2LVZLRN) | $8-15 | 22 mm panel hole |
| 7 | Inline ATC blade fuse holder, 16 AWG, with 3 A fuses | 1 | [Parts Express B003N8SD9G](https://www.amazon.com/Parts-Express-line-Fuse-Holder/dp/B003N8SD9G) + a 3 A ATC fuse pack | $5-10 | Fuses usually sold separately |
| | **Total** | | | **about $80-135** | |

Over the $30 flag: possibly the chain. The aluminum channel is off the list (2026-11-17):
printed cradles carry the chain instead. Buy the chain first and run the sag test (two
blocks 0.3 m apart) before printing all the cradles.

**On hand, not on the list:** printer PSU and its XT60 mate, power cord, Arduino Uno and
USB cable, Ethernet cable, 14 AWG wire, Zeelo belt kit, 42HD4027-02, kit fasteners, M3
screws, PETG.

**Still to decide before ordering:** the magnet count once John finds his spares (the
pockets get sized to whichever magnets are used). Standalone driver mode: agreed
2026-11-17.
