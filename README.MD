# README

December 7, 2026

Release 5.4.0 - New export option *Compress S File*, off by default. When ticked, the .s is written compressed in MSTS binary form (`SIMISA@F`, the same form as the original MSTS shapes, FFEDIT compress and ORZIP `binary`), usually 95-97% smaller. ShapeViewer, Shape File Manager, ORZIP and Open Rails read it; it cannot be read in a text editor (export again with the option off, or convert it with ORZIP). The conversion uses a bundled, unmodified copy of ORZIP 1.2.0. The exporter reads the file back after writing it and stops with an error if it does not match. The .sd file is never compressed. With the option off, output is unchanged.

November 17, 2026

Release 5.3.2 - Meshes whose UV map is not named `UVMap` (for example FBX or glTF imports) now export using their render UV map instead of stopping with "Missing UVMap"; a note names the UV map used. Fixed a latent crash in the reflection-map UV operation code. Output for meshes with a `UVMap` is unchanged.

November 2, 2026

Release 5.3.1 - PBR .s output now follows the TSRE/Shape Viewer layout: PBR prim states are named `<material>_Pbr` (e.g. `Body_Pbr`), `tex_idxs` always has three entries (base, ORM, normal; `-1` when missing), `shader_names` lists the classic shaders first and then `PbrTexDiff`, `BlendAPbrTexDiff`, and the PBR prim state z bias is written as `0`. Shapes with PBR materials also get a `<shape>.sd` file with one `ESD_TSREMaterial ( texture r g b a metalness roughness normal occlusion clearcoat clearcoatRoughness transmission )` line per material inside the shape block; an existing .sd keeps all its other lines. Classic output is unchanged.

Release 5.3.0 - PBR materials (Open Rails only): a new Shading setting in the MSTS Materials panel. PBR materials export the PbrTexDiff / BlendAPbrTexDiff shaders with base color, ORM and normal textures, and write their factors to `<shape>.s.tsre.json`. MSTS cannot display PBR materials; Classic stays the default and its output is unchanged. MSTS material settings are now read from the original Blender material, so changes made from scripts are no longer missed.

October 15, 2026

Release 5.2.6 - Export info schema 2: counts WHEELS*/BOGIE* running gear (axles, bogies, wheel radius, rigid wheelbase, bogie centres) and reads optional COUPLER_F / COUPLER_R Empty markers for coupler face length, coupler height, and centring checks. Warnings are written to the sidecar files and the console.

September 18, 2026

Release 5.2.5 - Adds a Write Export Info option that writes OpenRails/MSTS bounding box and export summary sidecar files beside the exported S file.

September 10, 2026

Release 5.2.4 - Copy Textures now prefers a matching ACE/DDS file for the material base name, then falls back to copying the actual source texture used in Blender when no matching runtime texture exists.

September 10, 2026

Release 5.2.3 - Adds an optional Copy Textures export setting that copies referenced ACE/DDS files beside the exported S file when matching files are available. It does not convert image formats. (baby steps)

August 2, 2026

Release 5.2.1 - Fixes Blender 5.2 Action/f-curve export handling for animated ENGINE objects and prevents the cancel callback from reporting a Context object as an error message.

July 15, 2026

Release 5.2.0 - Blender 5.2 LTS compatibility update.

Verified registration and a minimal export smoke test with Blender 5.2 LTS while maintaining the existing Blender 5.x compatibility path.


June 21, 2026

Release 5.1.1 - Animation Update

 Add to the list of known Animation types.

June 19,  2026

 Release 5.1.0 - Blender 5.x compatible release.  
 Maintain support for older releases and fix minor compatibility issues. 
 Tweaks how Animations are handled.

January 3, 2026

Release 4.8.2 - Removes Attempts to make operational for Blender 5.  Maintains Blender 4.5 functionality.


October 8, 2025

Release 4.8.1 - do not use - there are ongoing issues with V5.0 Compatibility.

Repackage for easier installation in Blender.  **Use the Releases link on the right.**

The ADD-ON is packaged and made available under the *Releases* section of this repository.
The Documentation ane examples are packaged a separate Zip file.

Run `python package_release.py` from the repository root to create both GitHub release ZIP files in `dist/`:

- `MSTS_ORTS_Exporter_AddOn_vX.Y.Z.zip`
- `MSTS_ORTS_Exporter_Documentation_vX.Y.Z.zip`

The script reads the version from the exporter add-on and writes `SHA256SUMS.txt` beside the ZIP files.

See `DEVELOPMENT_NOTES.md` for maintenance notes, release/version checklist items, packaging behavior, and recent exporter implementation decisions.

This has been done to make the installation cleaner and easier. The Add-On code no longer needs to be extracted if you just want the documentation, and only the add-on code gets installed into the Blender environment.  This eliminates some extra steps. 

Release 4.8.0

This update adds support for Blender 4.5 LTS, which changed some shader sockets, breaking the "UPDATE SHADER" checkbox in the exporter.

January 19, 2024

Release 4.7.0

This update adds a fix for the Specular material setting that has been deprecated as an attachment in the Principled BSDF shader in place of an Incidence of refraction setting. It will still use the old setting for older Blender releases to maintain functionality. However, these settings have no impact on the exported model.

December 12, 2024

Update the exporter to support Blender 4.3, handling some deprecated items while still allowing it to run on older versions of Blender (like 3.6 LTS). The API is deprecating a `mesh` related call that was used by the exporter. When using Blender 4.x, the newer API method is used.

April 3, 2024

This update adds support for Blender 4.1 to address breaking changes in the Python API for this version of Blender and newer.
	
The Blender API no longer supports the older autosmooth options, so calls to "calc_normals_split" no longer function in version 4.1 and newer.

Overall, the exporter will now recognize when you are using a newer version of Blender and will not call deprecated API items; instead, it will rely on the replacements for these functions.

 Report Problems to me, and I will try to fix them.

pete willard
