# Development Notes

These notes capture project conventions and recent implementation decisions for future maintenance reviews.

## Release/version maintenance

- Keep `bl_info["version"]` synchronized in both add-on entry points:
  - `io_export_mstsexporter/__init__.py`
  - `io_export_mstsexporter/export_msts.py`
- Add a matching revision-history entry near the top of `io_export_mstsexporter/export_msts.py`.
- Add a short release note to:
  - `README.MD`
  - `io_export_mstsexporter/README.md`
- `package_release.py` checks that both `bl_info` versions match before packaging.

## Release packaging

Run from the repository root:

```bash
python package_release.py
```

This creates GitHub release artifacts in `dist/`:

- `MSTS_ORTS_Exporter_AddOn_vX.Y.Z.zip`
- `MSTS_ORTS_Exporter_Documentation_vX.Y.Z.zip`
- `SHA256SUMS.txt`

The add-on ZIP is Blender-installable and contains `io_export_mstsexporter/`. The documentation ZIP contains `Documentation/` plus top-level project docs.

`dist/` is ignored by git. Do not commit generated ZIP files unless the release process explicitly changes.

## Tests and local verification

- The `tests/` folder is intentionally ignored/untracked by git in this repository.
- Use ad-hoc static/helper checks when Blender is not available on PATH.
- Minimum verification after exporter edits:

```bash
python -m py_compile io_export_mstsexporter/__init__.py io_export_mstsexporter/export_msts.py package_release.py
git diff --check
python package_release.py
(cd dist && sha256sum -c SHA256SUMS.txt)
```

If Blender is available, also run a real headless export smoke test.

## Export hierarchy keywords

`IsMSTSDefinedName()` in `export_msts.py` controls object names/prefixes that should be retained instead of merged/collapsed during export.

Recent addition:

- `SNAP` is retained as a neutral utility marker for TSRE targets, avoiding reuse of animation-oriented names such as `MIRROR` or `WIPER`.

## Texture copy behavior

The exporter has an optional `Copy Textures` checkbox in the export dialog.

When enabled:

1. The exporter records only textures used by exported material base-color settings.
2. For a Blender material source such as `crate.tga`, it first looks for a runtime texture with the same base name and expected export extension:
   - `crate.ace` when `Use DDS` is off
   - `crate.dds` when `Use DDS` is on
3. If the matching ACE/DDS file exists, that file is copied beside the exported `.s` file.
4. If no matching ACE/DDS exists, the actual source image used in Blender is copied instead, such as `.bmp`, `.tga`, `.png`, etc.
5. No image conversion is performed.
6. Existing identical destination files are skipped.
7. Existing different destination files are not overwritten; a warning is printed.
8. Missing textures are reported but do not cancel the export.

Key functions:

- `BaseColorImageDetailsFrom(material)`
- `RegisterTextureCopyCandidate(imageName, sourcePath)`
- `FindTextureCopySource(exportedImageName, sourcePath)`
- `CopyReferencedTextures(MSTSFilePath)`

## Current behavior caveats

- The `.s` file still references `.ace` or `.dds` according to `Use DDS`; copied fallback source files such as `.png` or `.tga` are for user convenience and review, not a format conversion.
- Texture discovery is based on the MSTS material `BaseColorFilepath` first, then a linked image texture node feeding Base Color/Color.
- If future users expect Open Rails to consume fallback `.png`/`.tga` directly, verify simulator support before changing `.s` image-reference behavior.

## Export info sidecar reports

The exporter has a `Write Export Info` checkbox. It writes two files beside the exported `.s` file:

- `<shape>_export_info.json` for tools such as OpenRails Engineer
- `<shape>_export_info.txt` for quick human review

The report uses OpenRails/MSTS axes, not Blender labels:

- X = width/right = Blender X
- Y = height/up = Blender Z
- Z = length/forward = Blender Y

The report includes:

- bounding box min/max X/Y/Z
- width, height, and length in meters
- volume sphere center/radius as written to the shape data (JSON only; dropped from the .txt in V5.3.0 because the center is always the scene origin)
- exported image list
- LOD triangle and draw-call summary

Schema version 2 (V5.2.6) adds, without renaming any v1 field:

- `running_gear`: axles, bogies, axles_per_group, body_axles, wheel_radius_m (+ source), rigid_wheelbase_m, bogie_centre_m, features (pantograph/wiper/door/... counts)
- `couplers`: face_length_m, centre_offset_m, height_m, height_difference_m, lateral_offset_m (null when markers are missing)
- `markers`: COUPLER_F / COUPLER_R positions (aliases COUPLER_FRONT / COUPLER_REAR)
- `parts`: BOGIE*/WHEELS*/feature parts with parent, bogie, origin, bounds, copies
- `warnings`: informational list; also printed as `NOTE:` lines on the console

Implementation notes:

- `SummarizeRunningGear()` and its helpers are bpy-free and unit tested in `tests/test_export_info.py` (loaded via AST like `test_animated_names.py`).
- `ExportRunningGearInfo()` collects parts only from LOD collections (what is exported) and markers from the whole scene.
- Wheel radius = wheelset origin height above rail (Y = 0); falls back to half mesh height (includes flange) when the origin is not between 0.15 m and 1.5 m.
- Only MESH objects become geometry, so marker Empties never reach the .s file.
- Headless check: `blender --background --factory-startup --python tests/blender_smoke_export_info.py` (set `SMOKE_OUT` to choose the output folder). Verified with Blender 4.5 and 5.2.
- Consumer: ENGWAGtool (`C:\dev\git\ENGWAGtool`) uses these fields to seed .eng/.wag files.
- Consumer: RSS WAG Builder (`C:\dev\git\rss_or_wag_builder`, `export_info.py`) reads `bounds`, `running_gear` (axles, bogies, bogie_centre_m, wheel_radius_m), `couplers.face_length_m`, `images` and `warnings` for freight .wag files. Its `tests/test_exporter_contract.py` reads this source and fails on a new `schema_version` or a removed key, so update the builder when the schema changes.

Keep the JSON schema stable unless OpenRails Engineer is updated at the same time. Add fields rather than renaming existing ones when possible.

## PBR materials (Open Rails only)

Implemented in V5.3.0, following the TSRE/Shape Viewer PBR S-material proposal (step 3, exporter side). Decision: PBR is an Open Rails only option; Classic stays the default and its output is byte-identical to V5.2.6 (verified on L1, UnionStop and the smoke car, ACE and DDS).

- Material setting `Shading` = `CLASSIC` (default) / `PBR`, plus `OrmFilepath` and `NormalFilepath` overrides; the panel shows the PBR rows and an "Open Rails only" box only for PBR.
- Shaders: `PbrTexDiff` (Opaque, Clip; alpha test stays in the prim state) and `BlendAPbrTexDiff` (Alpha, Alpha Sorted). PBR takes precedence over the EMISSIVE `Tex`/`BlendATex` choice; Lighting still sets the vertex state light material (-5 to -12). Emission goes to `emissive_factor`.
- V5.3.1: the .s layout follows GOKU's TSRE/Shape Viewer excerpt (`shader_names ( 3 TexDiff PbrTexDiff BlendAPbrTexDiff )`, `prim_state Body_Pbr ( 00000000 1 tex_idxs ( 3 0 1 2 ) 0 0 0 0 1 )`): PBR prim states are named `<material>_Pbr` (`PbrPrimStateLabel`; a trailing `_PBR` is not doubled, `.`/space become `_`) and only merge with prim states of the same name; `OrderPbrShaders`/`PbrShaderOrder` moves `PbrTexDiff`, `BlendAPbrTexDiff` after the classic shaders just before writing and remaps `iShader` (no-op without PBR); PBR prim state z bias written as `0` (`{:g}`), classic keeps `0.0`. Classic output unchanged.
- V5.3.1 .sd (GOKU's draft, Elvas Tower topic 40000 post #2): `ESD_TSREMaterial ( texture r g b a metalness roughness normal occlusion clearcoat clearcoatRoughness transmission )`, one line per material inside `shape ( ... )`, keyed by the base texture file name as in the S file. Positional; a line only when a value differs from the defaults, truncated after the last differing value. Defaults: tint 1 1 1 1; metalness/roughness 1 1 with ORM (multipliers), else 0 0.5; normal 1; occlusion 1; clearcoat 0 0; transmission 0. Helpers `TsreMaterialValues`/`TsreMaterialLine`/`BuildTsreMaterialLines`/`MergeSdText` (bpy-free), writer `WritePbrSd` (called from `WritePbrSidecar`). New .sd only when the shape uses PBR (`SIMISA@@@@@@@@@@JINX0t1t______`, Detail_Level 0, Alternative_Texture 0, UTF-16); an existing .sd keeps its encoding and every non-`ESD_TSREMaterial` line, unchanged files are not rewritten, and a classic export removes stale `ESD_TSREMaterial` lines. Same texture with different factors: first wins + warning (`ExportSdWarnings`, also in export info). `PbrFactorsFrom` now also reads Coat Weight/Roughness (Clearcoat in Blender 3.x; roughness only when the coat is > 0) and Transmission Weight, and defaults roughness to 0.5 without ORM. Emission is not in the draft (sidecar only). TSRE colour space per GOKU: base colour sRGB, ORM/normal linear, tint linear.
- V5.3.2: `iLightConfigAdd` used an undefined `op` in the `UVOpReflectMapFull` branch (NameError if ever reached; now `eachop`). UV map choice is `ChooseUVLayerName` (bpy-free): `UVMap` first (old behavior, byte-identical output), else the render UV map, else the first; error only with no UV maps. Every texture in a prim state (Classic, and PBR base/ORM/normal) shares that one UV set and one `uv_op_copy`; current Open Rails reads only `tex_idxs[0]`, `vertex_uvs[0]` and `uv_ops[0]` (Shapes.cs).
- Pitfall: the Hermes patch tool turned `\r\n` escapes inside new Python string literals into real line breaks; edit such strings with a byte-level script.
- `tex_idxs`: always three slots base, ORM, normal; missing = `-1` (`PbrTexIdxs`). Base is always present (`blank` when no image, as for Classic).
- Discovery: panel path first, then shader nodes. ORM = image feeding Roughness/Metallic directly or through Separate Color / Separate RGB; normal = image feeding a Normal Map node. `IsLinkedToBaseColor` now ignores links into Normal Map and Separate Color/RGB nodes (their input is also called `Color`), which could previously pick a normal/ORM image as the base color.
- Factors (glTF names: `base_color_factor`, `metallic_factor`, `roughness_factor`, `normal_scale`, `occlusion_strength`, `emissive_factor`) come from the Principled BSDF; a socket driven by a texture gets factor 1. Different factors make different prim states (`iPrimStateAdd` compares `PbrFactors`).
- Sidecar `<shape>.s.tsre.json`: `{ "materials": { key: { prim_state_index, prim_state_name, ...factors } } }`. Key = prim state name when unique, else its index (`<material>_Pbr` repeats when one material is used under several matrices). Written on every export: other top-level keys in an existing sidecar are kept, `materials` is replaced or removed, and a file with nothing left is deleted. The TSRE task 03 sidecar layout was not available when this was written; if TSRE publishes different field names, change only `BuildPbrSidecar`/`PbrFactorsFrom`.
- Warnings (console `NOTE:`, export info `warnings`, and a WARNING status report): Open Rails only; PBR material without ORM or normal; PBR with ACE references (Use DDS recommended). Export info schema stays 2 (warnings are an existing list).
- `GetMSTSMaterialDetails` reads `blMaterial.original`: evaluated-mesh materials are depsgraph copies whose MSTS settings stay stale after script edits until the material is tagged. Affects Classic settings too (only where they were stale).
- Tests: `tests/test_pbr_materials.py` (bpy-free helpers, AST-loaded) and `tests/blender_pbr_smoke.py` (headless export, sidecar merge/removal, Rebuild nodes): `blender --factory-startup -b --python tests/blender_pbr_smoke.py` with `PBR_OUT` for the output folder. Verified with Blender 4.5, 5.1 and 5.2.
- Not done (later TSRE steps): MSTS test of the new shader names, clearcoat/reflective glass, generated tangents (viewer side).

## Compressed S files

Implemented in V5.4.0. Option `CompressShape` ("Compress S File"), default off; with it off every output is byte-identical to V5.3.2 (verified on L1 and UnionStop, ACE and DDS, Blender 4.5 and 5.3).

- Output is compressed *binary*: ASCII `SIMISA@F` + u32 payload length + `@@@@` + zlib of the `JINX0s1b` token payload, byte-identical to `orzip binary` of the plain export. This is the form MSTS shapes, FFEDIT compress, ShapeViewer, SFM3 and ORZIP `text`/`uncompress` expect.
- Rejected first attempt: compressed *text* (UTF-16 BOM + wide `SIMISA@F` header + zlib of the UTF-16 text, as FFEDIT /c). Open Rails `SBR.Open` reads it, but ShapeViewer 0.6.2 parsed it as plain text (0 LODs) and SFM3/ORZIP refused to uncompress it. Do not go back to it.
- Open Rails `SBR.Open` (Orts.Parsers.Msts/SBR.cs) accepts `SIMISA@F` and `SIMISA@@` only; `SIMISA@B` (FFEDIT Huffman) throws "Unrecognized header".
- Conversion uses an unmodified copy of ORZIP 1.2.0 in `io_export_mstsexporter/orzip_vendor/` (orzip.py, orzip_defs.py, orzip_grammar.py, THIRD_PARTY_NOTICES.md for the BSD msts-tools terrain grammar; see VENDORED.md). `LoadOrzip` imports them only when the option is used: orzip.py imports `orzip_defs`/`orzip_grammar` by plain name, so the folder is put on `sys.path` for the import and removed again, and the loaded modules' paths are checked.
- `STFWriter(filename, compress)` buffers the text; `Close` calls `CompressShapeText` (text_to_payload + compress_container), writes, reads back and `CheckCompressedShape` (payload match plus ORZIP binary -> text -> binary roundtrip). Any ORZIPError becomes `MyException` (export cancelled). About 2.4 s extra for the 4.9 MB L1 text.
- `.sd` files are read by STFReader, which cannot decompress: only `Shape.Write` passes `CompressShape`.
- Not tested in MSTS itself (the format is MSTS's own; ORZIP binary output is FFEDIT-compatible per ORZIP tests).
- Updating ORZIP: copy the files again, bump `OrzipVendorVersion` and VENDORED.md. `tests/test_compress_shape.py` fails when the copies differ from `C:\dev\git\orzip`.
