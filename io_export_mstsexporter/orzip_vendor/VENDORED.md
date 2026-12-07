# ORZIP (vendored)

These files are an unmodified copy of ORZIP 1.2.0 (C:\dev\git\orzip, commit ebee102):

- orzip.py
- orzip_defs.py
- orzip_grammar.py
- THIRD_PARTY_NOTICES.md (msts-tools terrain grammar, BSD licence, James Ross)

The exporter uses them only when "Compress S File" is ticked: the exported S text is converted
to MSTS binary tokens (JINX0s1b) and written as a zlib compressed SIMISA@F file, the same form as
the original MSTS shapes, FFEDIT compress and ORZIP `binary`.

Do not edit these files here. To update, copy the three .py files and THIRD_PARTY_NOTICES.md from
ORZIP again, update the version/commit above and OrzipVendorVersion in export_msts.py, and run
tests/test_compress_shape.py (it checks the copies still match the ORZIP checkout).
