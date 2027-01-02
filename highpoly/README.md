# Vanguard high-detail pass · v0.40.0

Aetherion and Solari & Mycari are the reference for density and material finish, not for faction designs. This is a non-destructive, automated refinement of the Vanguard assets, **not** a manual sculpture/retexture of each unit. The RTS GLBs and all original Blender files remain intact.

The viewer's High Poly mode refines the actual geometry and adds material micro-normal shading while retaining motion ranges. Disable it for the original mesh. High Poly GLB exports use the original GLB's node hierarchy, animation channels, skin inverse bind matrices, and weighted skin geometry, with curvature-aware edge subdivision and material-specific normal / roughness textures. The exported GLB is editable via Blender's glTF importer. The high-detail mode does not replace the game assets, and the original source blend remains the master. The new normal/roughness textures are procedural; material colors and existing painted base maps are preserved.

Rebuild the images with Python + NumPy, SciPy and Pillow. Offline batch export:
```sh
node highpoly/test.js highpoly/models.json output-directory
```
Run from the root of the repository. The exporter is the same code as browser export. Expect considerably larger meshes and files; use original RTS models for bulk gameplay or bake the high-poly details onto optimized meshes.
