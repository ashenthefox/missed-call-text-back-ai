# d76581fa camera/loot audit — static only

Pinned upstream d76581fa1e4695450d91cbb3c41e0b01f2629ce5. Upstream commit reports its own real-game test; Juno has not locally launched this candidate. Five exact files from pinned upstream independently verified against Git blob SHA1 (act.py, duel.py, Cam.java, MxInfo.java, film.jar). New camera 31,000B; ZIP CRC20/20, 16 Java21 classes, 196 explicit intermediary method/field references all resolve in actual 1.21.11 mapping. No music/media entries. Prior camera and local fallback mixin unchanged; new binary separately staged only.

## Decisions and static verification
- Actual Cam source and javap: exact official `wide/steve` resolves vanilla pack texture directly, bypasses fox default texture override, maps by name to PlayerInfo's Supplier<PlayerSkin>, WIDE field_41123, reapplies local visual override each tick. No auth/UUID upload in that approved branch. Generic FileInputStream and empty reset exist but are not exercised. Guard permits only IsraelMe + exact wide/steve; 4 fixture groups pass including other identity, reset, local path, traversal, URL, slim and malformed protocol rejection. Live visual preflight owed.
- Reviewed forge helper retains native keep_inventory set/read, botleaveondeath on-first, requires rec=false, bounded native lava query, conditional native lava+air guard and actual grate readback. Fixture tests pass malformed/out-of-bound/recording rejection before any block edit. No local world edit or game launch.
- Upstream spoils is useful framing, but nearby selection and inventory gain alone are insufficient; retain strict observed unique native entity ID, inventory deltas, native pickup sound, continuity and manual visible hold. Trainer handover remains actual bot drop once, not death loot.
- Upstream foe issues direct preflight damage/heal, duel edits story slow.mcfunction then expects director state; incompatible unchanged with disabled story ticks and approved Grub story. Do not execute unchanged or film preflight damage. Preserve prior natural input-only trial and strict probes.

## Durable owner-PC individual saves, exact disk reopen
Seven files, 42,384B total; no new archive, binary/footage/audio not put on GitHub. Actual disk source bytes compared and SHA256 rechecked.

| File | Bytes | SHA256 |
|---|---:|---|
| film.jar | 31000 | `d5d57ed20ab9d8c03870dfbc67602509c3e880ddb0cd1e4801b17f043348bf81` |
| skin_protocol_guard.py | 1107 | `8642a006508e5e6e5c3ff9081a1e4ca44177aa7d5fbcd927e9f9accbe897cd95` |
| test_skin_protocol_guard.py | 1367 | `0bc903b7b336b556c5b1bacba396fce2050721f9056fb5da80f76702076f56e5` |
| forge_rules_guard.py | 2545 | `10486b96b0d0c155b9f586fe8aaab6aca2cd7651848fb5ec04b4f55ca7b1e3de` |
| test_forge_rules_guard.py | 1143 | `b5f781be1fdead86c9ef3aca112c3062590288c4921b851c5770cc179ca03c70` |
| STATIC_AUDIT_RECEIPT.md | 4228 | `9ce5c70155eb35eabee6cd8dd26d06ebf8f193ebb09ee0b504de87727dbe21b8` |
| SOURCE_HASH_RECEIPT.json | 994 | `bd8a333fe5ae7b63e020d35e62c7643b70a0c6ef923dfee5ba544d82ce67d668` |

Actual jar reopened: CRC20/20. Static-only status; no local game launch, media or channel action. Wait for single heavy render restriction, then visual Steve/Grub/fox, distance, real pickup/death-drop and native PCM gates.
