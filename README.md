# Void & Valor — Modelviewer v0.1
Open index.html in your browser (extract the entire folder first). No internet or third-party JavaScript is required. WebGL is required.
The two meshes were built in Blender 4.3.2 from the four-view concepts by procedural geometric modeling. They are first-pass game assets, not automatic exact reconstructions or final optimized assets. The colors are materials, not photorealistic textures.
- models/*.blend: editable source models
- models/*.glb: exports for Godot and compatible 3D programs
- models/*.js: compressed (quantized) display meshes for the web viewer
- references/: concept sheets
- source/build_models.py: Blender generation script
- catalog.js: model registry. Add an entry with its faction, name, reference, downloads and display mesh for each new asset.
Run the generator with Blender in background mode: blender -b --python source/build_models.py. It rebuilds both models.
GitHub Pages: upload the extracted folder contents to the repository root, then in Settings > Pages select Deploy from a branch, main, / (root).

## v0.2 — Infantry and energy props
Three infantry characters (Shock Trooper and male/female Frontline Enforcer) have separately exported unarmed A-pose and static armed variants. The viewer can switch automatically using the weapon toggle. The two fictional energy props also have independent model entries. All are editable concept meshes, not skinned or animated production characters. Run `blender -b --python source/build_infantry.py` to regenerate the new assets.

## v0.3 — Model revisions and vehicle rendering
Shorter infantry heads, revised female and male face/body silhouettes, more restrained energy-prop surfaces and a longer, slimmer plasma cannon. Both armed and unarmed exports were rebuilt. The viewer now supports a 100 m far clipping plane so large vehicles remain visible even at maximum zoom-out. The vehicle meshes are unchanged.

## v0.4 — Shock Trooper graphical pilot
The new vanguard-shock-trooper-refined entry is a separate trial; v0.3 remains intact. Both equipped and unarmed versions use one closed deformable uniform mesh, fitted armor, a 17-bone skin, a packed 1024² procedural surface atlas and Idle / Run / Bend clips. The equipped fictional energy prop is a distinct mesh. The GLB is normalized to 1.95 m and rotated to Godot's +Z forward orientation, like the existing runtime rig. Blender sources remain in viewer orientation (-X forward).
The RTS camera preset matches the Godot v0.13.0 default orthographic height (44 m), actor scale 0.87 and pitch atan(0.90/0.80). Compare uses identical neutral lighting; the fallback views are actual Blender renders. Bend is a fixed visual inspection pose in the viewer (full animation in GLB/Blend).
This is a procedural graphical pilot, not a fully hand-sculpted or hand-painted production asset. Geometry and draw-call LOD optimization should be evaluated in a large-unit game test before adoption; the Godot project itself and other Vanguard models are unchanged.

## v0.4.1 — Shock Trooper helmet
The crown is slightly lower and fuller, on both refined variants. The faceplate, equipment, armature and animation clips remain intact. Viewer asset version bumped to avoid stale cached geometry.
The armor now continues around the rear shoulders, flanks, lumbar region, forearms, upper arms, thighs and calves; individual articulated plates preserve clearance at the elbows and knees.

## v0.5.0 – vernieuwde Vanguard-eenheden

De originele modellen blijven behouden. De afzonderlijke *refined* Enforcers gebruiken dezelfde rig met 17 botten en Idle, Run, Bend als de vernieuwde Shock Trooper. Man en vrouw hebben elk een versie met en zonder de afzonderlijk verwijderbare fictieve plasmacannon. De APC en tank behouden hun oorspronkelijke afmetingen en hebben geschilderde materiaalatlassen en overlappende bepantsering. In de GLB heet de afzonderlijke draaibare koepelnode `TurretYaw`, met lokaal draaipunt en demonstratieanimatie `TurretTurn`. De viewer ondersteunt een afzonderlijke koepelhoek, automatisch draaien en reset. De reserveweergave toont een render met koepel op 90 graden als WebGL ontbreekt. Oud/nieuw kan worden vergeleken; de originele voertuigen en Enforcers hebben in de reserveweergave alleen een standaardrender.

Bouwscripts: `source/build_enforcer_refined.py` en `source/build_vehicles_refined.py`. Alle assets zijn procedureel opgebouwd in Blender, zonder betaalde credits. De assets zijn conceptmodellen; definitieve optimalisatie voor grote aantallen eenheden moet in de game worden gemeten.

## v0.6.0 – Velocity Scout, Field Medic en Vanguard-palet

- Nieuwe lichte Velocity Scout (vrouw) met compacte afzonderlijke sidearm, uitrusting aan/uit en gewrichtstest.
- Nieuwe Field Medic met herkenbare medische rugzak, ivoorkleurige medische panelen, cyaan visor en apart behandelapparaat.
- Beide hebben de 17-bots rig, Idle/Run/Bend en een uitrustingsspecifieke demonstratieanimatie (Ready/Treat).
- Shock Trooper: bestaande helm, mesh, rig en achterpantser behouden; warmer bruin/oranje palet. Update van de bestaande vernieuwde variant, origineel blijft beschikbaar.
- Referentiebladen in references/, Blender-bronbestanden en GLB-downloads in models/. Bron: source/build_support_units.py.

Alle modellen zijn procedureel vervaardigde 3D-conceptassets. Definitieve visuele en RTS-prestatietoets in de game blijft nodig.

## v0.6.1 – Handgrepen en helikopterreferentie

- Scout en Field Medic: gemodelleerde gesloten rechterhand, uitrusting correct uitgelijnd, Ready/Treat-pose bijgewerkt. Uitrusting blijft afzonderlijk.
- Handgreepdetail beschikbaar bij de bewapende modellen.
- [Vanguard AH-327 aanvalshelikopter — referentieblad](references/vanguard-attack-helicopter.png), vier aanzichten; nog geen 3D-model.

## v0.6.2 – opgeruimde modelcatalogus

De viewer toont uitsluitend de meest recente versie per model. De vijf originele varianten zijn niet meer opgenomen in de catalogus; oude deeplinks openen de vernieuwde variant. De oorspronkelijke bestanden blijven bewaard in de repository. De RTS-weergave en uitrustingsopties blijven beschikbaar. Registreer bij toekomstige revisies slechts één actuele variant per model in `VV_CATALOG`; gebruik `VV_MODEL_ALIASES` voor oudere model-ID's.

## v0.7.0 – AH-327 Vanguard Attack Helicopter

Nieuw Blender-conceptmodel gebaseerd op het goedgekeurde vieraanzichtenblad. 28.612 driehoeken, een ingesloten 1K materiaalatlas, afzonderlijke hoofd- en staartrotoren met draaipunten en de GLB-animatie RotorSpin. In WebGL kunnen beide rotoren worden gestart en gereset; in de reserveweergave is een tweede gerenderde rotorstand beschikbaar. De catalogus bevat uitsluitend de meest recente modelvarianten; oudere bestanden en deeplinks blijven behouden. Bron: source/build_helicopter.py.

## v0.7.1 – Bewegende wielen en rupsbanden
- APC: acht afzonderlijke wielassemblages (band, profiel, velg en naaf) met echte draaipunten.
- Tank: zestien afzonderlijke wielen plus twee gesloten rupsbanen met gelijkmatig verdeelde schakels. GLB gebruikt gedeelde schakelgeometrie en een Drive-animatie; TurretTurn blijft afzonderlijk.
- Viewer: rijden starten, stoppen en resetten, onafhankelijk van de koepel; voertuig blijft gecentreerd. De reserveweergave toont een geanimeerde WebP van Blender.
- Godot kan bij daadwerkelijke verplaatsing de beweging afstemmen op de afgelegde afstand. Bronnen: add_vehicle_drive.py, export_drive_gltf.py, render_drive_fallback.py.

## Vanguard uitbreiding · v0.8.0
Negen nieuwe eerste conceptmodellen, elk als bewerkbare Blender-scène en GLB:
- Mobile Resource Harvester (rupsbanden, boor), Resource Transport Drone (vier rotoren, afneembare vracht).
- Combat Engineer (rig, reparatietool), Phantom Marksman (rig, energiewapen), met losse uitrusting en uitgeruste varianten.
- Skyguard (wielen, draaiende koepel), Thunderstrike Artillery (rupsbanden, draaiende bovenbouw).
- Atlas Dropship (twee rotoren, achterklep), Forward Command Center en Mobile Command Center (wielen, schotel, achterklep).

De WebGL-viewer beweegt de onderdelen via dezelfde pivots als de GLB-clips. De statische reserveweergave toont Blender-renders. Animaties zijn demonstratieclips; gameplay, resource-overdracht, IK en definitieve material/LOD-optimalisatie horen bij de Godot-integratie.


### v0.8.1
Skyguard: langere, zwaardere fictieve emitterlopen (uitsluitend visuele geometrie). Atlas Dropship en beide Command Centers: echte achteropeningen met opnieuw bemeten laadkleppen; de eindhoek wordt per model berekend op basis van de laagste punten van de wielen en de rampgeometrie. Dezelfde eindhoek wordt gebruikt in de Blender- en GLB-animatie en in de viewer; reserveweergave toont de volledig geopende stand.

### v0.8.2
Skyguard: replaced the complete paired fictional emitter exterior with continuous flattened octagonal meshes, integrated tapered shoulder and face, and a root-to-tip silhouette approximately two thirds the former length. Existing turret and wheel animation retained.

### v0.8.3
Skyguard: moved both octagonal emitters inward symmetrically, embedding their wide roots further into the turret silhouette. Profile, length, colors and all animations retained.

## Vanguard infantry recognition · v0.9.0
Six classes, seven rigs (both Enforcer variants), each with and without equipment. Large shoulder/helmet color blocks and different outer silhouettes: Shock Trooper brown/copper; Enforcer red and broader shoulder plates; Scout vivid orange and narrow; Medic ivory/cyan; Engineer ochre and tool pack; Marksman dark umber and longer mantle. Existing weapon grip, skeleton and Bend/Ready/Treat/Repair clips retained. Separate role-specific Idle and Run gait keys were regenerated.

"Vergelijk infanterie" opens the actual seven 3D meshes in one shared neutral-light scene at the viewer's 44m RTS distance, with close and gear toggles. The live lineup uses sampled atlas vertex colors for multi-material comparison, not full texture detail; individual model views retain their textures. Without WebGL, the same comparison is provided by Blender renders. GLBs imported successfully into a clean Godot project; gameplay integration and in-engine movement/playtesting remain separate.

## 0.10.0 – Vanguard Infantry Tech Tree
Select an infantry unit and **Tech-upgrades** to toggle additional equipment, including Helix Infusion. The original model and its usual equipped/unequipped views remain available. Download matching modular GLB/BLEND kits, or inspect the separate CE4 barricade. See [tech manifest](tech/manifest.json) and [handover](tech/README.md).

## 0.11.0 – Vanguard Ground Vehicles Tech Tree
APC, Tank, Skyguard and Thunderstrike now have individual modular upgrades. Select **Tech-upgrades tonen**: all components are enabled initially. Use **Basisversie tonen** for direct A/B comparison, uncheck individual tech tags, or deploy/stow the moving radar, APC shutters and artillery supports. The same toolbar behavior applies to infantry.
The [ground vehicle manifest](tech/ground-vehicles-manifest.json) documents node IDs and mounts. The original base models are unmodified. AP3 has an external capacity indicator because the existing APC has no modeled interior. Gameplay VFX and researched state remain the responsibility of Godot.

## 0.12.0 – Vanguard Air Vehicles Tech Tree
Attack Helicopter and Atlas Dropship now have modular upgrade kits, including AG07 AeroCore Integration. The kit tags match the implemented Air Vehicles catalog in patch_000009.pck. The individual upgrades and comparison toggle work as in the ground vehicle kits. Ability effects have a separate preview toggle, and the DS4 ramp guide geometry follows the original RearRamp motion.
See [Air Vehicles manifest](tech/air-vehicles-manifest.json) for node names, attachment points, visual effect tags and GLB/BLEND download paths. The original rotor and ramp animation data remain unchanged.

## v0.13.0 — Mobile Infrastructure / Economy
- Standalone visual tech kits for Mobile Command Center, Forward Command Center and Mobile Resource Harvester. The original assets are untouched.
- MH3 track overlay uses the existing moving track path; MH4 auger collar follows DrillHead; MH5 adds a second independent docking socket, with two reused drones shown in the viewer only.
- Four new transformable building concept models: Mobile Tech Lab, Heli-Hub, Standard Turret, Advanced Turret. Initially built as structures by Combat Engineers, then mechanically pack into their own vehicle chassis. Each has Pack / Deploy / Drive clips, no scaling keys; deployment is staged. No separate Cargo Truck.
- Reference sheets and transformation overview: references/vanguard-building-transformations.jpg.
- Godot asset and mount contract: tech/infrastructure-economy-manifest.json. Gameplay cargo rules and building-specific research modules remain to be integrated/approved.

## v0.14.0 — redesigned Vanguard mobile buildings
The Heli-Hub, Mobile Tech Lab, Standard Turret and Advanced Turret replace their previous assets at identical catalog IDs. Reference art is updated. Rigid animated subassemblies share a 512px painted atlas. Deploy and Pack are 4-second reversible clips; wheel Drive and deployed turret TurretTurn are separate. No animated scale channels. Viewer mesh buffers use gzip; WebGL uses the same sampled rigid transforms as the GLB. Blender source: `source/build_buildings_v2.py`. These are RTS visual assets; Godot placement footprints, collision and gameplay logic need to be updated separately.


## v0.14.1 — mechanical deployment correction
External sectional facade panels replace the front rotating plates of Heli-Hub and Tech Lab. Turret roof slides forward before nose panels extend; forward side wall cassettes travel on outboard rails, upper walls hinge outward and lower walls extend along the upper wall, with a sealed cargo compartment. Stabilizers extend separately. Six-second reversible Deploy/Pack clips, 145 samples. Viewer includes a paused deployment progress slider; fallback renders show quarter-step checkpoints. See `source/build_buildings_v3.py`.

## v0.14.2 — roof aperture and retracting facade carriages
The full turret head now passes through an aperture calculated from its geometry with 0.16 m nominal clearance on each side. Four nested, separately guided roof slats per side move away before the head rises. The Heli-Hub and Tech Lab facade cassettes retract onto body-mounted longitudinal roof tracks before transport. The previous six-second reversible deployment timeline and slider remain. Source: `source/build_buildings_v4.py`. Cabin and head/roof sweeps tested at all 145 animation samples.
