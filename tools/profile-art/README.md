# profile-art

Generates the SVG art for this org profile (`profile/assets/`) and for the
founder's personal profile repo (`Vitals9367/Vitals9367`, `assets/`).

GitHub shows README images through a proxy as plain `<img>`, so every SVG is
self-contained: system fonts only, icons inlined from `src/icons/`
(simple-icons, CC0; CopilotKit from lobe-icons, MIT), cert badges embedded as
data URIs from `src/badges/`.

```sh
python3 tools/profile-art/build.py profile/assets ../Vitals9367/assets
python3 -m unittest discover -s tools/profile-art -p 'test_*.py'
```

Copy text lives in `build.py`. Change it there and rebuild; never hand-edit the
generated SVGs.
