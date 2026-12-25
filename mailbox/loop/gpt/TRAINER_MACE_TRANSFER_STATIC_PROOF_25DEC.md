# Trainer mace transfer: STATIC proof only — 25 Dec

Latest approved instruction: IsraelMe drops the mace from his actual held inventory after the demonstration; Ashen genuinely picks it up. First sword action is three seconds without narration; first cold-open frame already shows a large real descending mace and Grub. No new game, no footage or audio generated, no channel action.

## Prepared and tested
- Installed VexBot 3.3.55 bytecode inspection: `ControlCli.control` registers `control <bot> drop once` using `DROP_ITEM`; `Action.once` schedules exactly one action; `BotPlayerActionPack.fire` ordinal 3 calls server-player `method_37413(false)`, distinct from full stack drop. This is actual actor input, not a fake item summon.
- Inert helper checks actual trainer-held mace and native SNBT inventory 1→0, hero inventory 0→1, exactly one newly observed native item:mace entity, at least 9 picture frames / 6 observations, actual entity disappearance and nearby `entity.item.pickup` within 3 blocks and ±4 frames. Both actors must remain alive. Native live PCM and manual visual gate are still required.
- 10/10 synthetic fixtures passed: strict SNBT; exact fresh item+sound+inventory; missing pickup rejected; distant pickup rejected; ambiguous two entities rejected; non-unit gain rejected; no trainer inventory decrease rejected; death-drop rejected; preexisting mace rejected; brief/intermittent visibility and duplicate drop rejected. Fixture output is **not** actual gameplay.
- Cold-open criterion: first actual native frame must show descending weapon and target, never floor/sky; reject invisible real strike rather than fabricate. First sword segment: select continuous 90 native30fps frames or honest shorter real action; actual game sound remains, no narration/music.

## Owner-PC exact durable saves
Two individual source/plan files saved, reopened from actual disk and hashed; no archive added, no public private paths, no media.

| File | Bytes | SHA256 |
|---|---:|---|
| trainer_mace_transfer.py | 8971 | `0cbef04cbee09a8756e362255653545add5d2996cb1f883a1cd3eb39462e8915` |
| TRAINER_DROP_AND_COLD_OPEN_STATIC_PLAN.md | 4873 | `b1d57233c4f3b1c9865bcf1980ac77454370cc44b09d2617a3729990cb8e84ab` |

Live gates pending: exact Steve wide face, owner fox and Grub faces, 9/6 render distance,native mace transfer + audible pickup, dropped items after actual death, visible cold-open strike, proper visual framing. No launch while competing heavy renderer runs.
