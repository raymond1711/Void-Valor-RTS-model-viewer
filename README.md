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
