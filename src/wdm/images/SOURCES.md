# Test image provenance

- Primary source: USC-SIPI Image Database, 'miscellaneous' volume (https://sipi.usc.edu/database/database.php?volume=misc), 512x512 color TIFF. SIPI volume IDs: lena=4.2.04 (no longer distributed in misc.zip), baboon=4.2.03, peppers=4.2.07.
- Fallback source (used per image when absent from SIPI): GitHub mirror mint-lab/cv_tutorial, data/<name>.tif (512x512 TIFF).
- Processing (identical for all images): PIL `convert('L')` (ITU-R 601-2 luma) -> `resize((256, 256), Image.LANCZOS)` -> 8-bit grayscale PNG.

| Image | File | Original | Source URL | SHA256 (of the 256x256 PNG) |
|---|---|---|---|---|
| lena | `lena_256.png` | 512x512 RGB | https://raw.githubusercontent.com/mint-lab/cv_tutorial/master/data/lena.tif | `73ffe0f01f8fbbaa819db8140cdd62cbdbbbf4e7d11885be6b41e2d01ca231f5` |
| baboon | `baboon_256.png` | 512x512 RGB | https://sipi.usc.edu/database/misc.zip (member misc/4.2.03.tiff) | `a0eb771e0cb687d8fdbac792ac0a9209f68ad9a58d6dd793c73508c737390b10` |
| peppers | `peppers_256.png` | 512x512 RGB | https://sipi.usc.edu/database/misc.zip (member misc/4.2.07.tiff) | `1c981387698b1e88e2719146c007dfb10fbefaf08247160be5c5618311ddc673` |
