# Sound effect sources

- `step_*`, `hit_*`, `punch*`, `metal*`, `wood_knock`, `plate`, `cloth`, `door_*`, `ui_*`: Kenney "Impact Sounds", "RPG Audio", "Interface Sounds" (kenney.nl), CC0 1.0 public domain.
- Not included in this edition: the BigSoundBank.com sounds (`bodyfall_*`, `whoosh_*`, `bird_*`, `fire_alarm`, `bus_pass`, `amb_*`), because their licence does not allow passing on the raw files. Without them the engine uses its built-in synth sounds or skips that sound. To add them back for free: download the sounds from bigsoundbank.com yourself and ask Claude to run `bounce/tools/build_sfx_lib.py`.

Rebuild with `python bounce/tools/build_sfx_lib.py <kenney_extract_dir> <bigsoundbank_mp3_dir>`.
