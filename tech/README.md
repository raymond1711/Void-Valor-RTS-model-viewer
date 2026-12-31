# Vanguard Infantry Tech Kit v0.10.0

Visual asset pass based on Vanguard Infantry Tech Tree v1.0 (section 9).
All seven equipped rigs have separate modular kit GLBs and editable Blender files.
The v0.9.0 base models, rig, animations, and original equipment are not replaced.
Every kit has an identical named 17-joint skin and the action clips listed in manifest.json.

Godot: instance the matching equipped base; rebind each kit's mesh Skin/Skeleton3D to the existing skeleton, and transfer action tracks with the existing bone paths. Hide meshes by default and toggle by approved research tags (manifest lists asset keys; map names to actual game tags). G07 uses a local glowing inlay toggled per unit. Full armor materials remain unchanged. Camouflage overlay is a preview shader, not the stealth mechanism. FM5 has three indicators; the game needs to target/animate up to three actual units independently. CE4 is a separate deployable prop; gameplay, collision and lifetime are handled in Godot. FE4, ST5, SC5, MK5, FM4, FM5 and CE4 actions are short prototype clips exported with the kit, not a fully validated gameplay animation state machine.
Stat-only upgrades reuse the existing geometry. The standalone kit is fitted against the equipped rig; bone binding in the separate unequipped variant must be checked before use.
The web preview displays the existing equipped pose plus individual mesh toggles; static fallback shows all kit modules together. It does not play action clips; they are embedded in GLB/BLEND.
