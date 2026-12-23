Exact full-quality master (three parts, no compression or changes):
```sh
cat ferret-master.mp4.part01 ferret-master.mp4.part02 ferret-master.mp4.part03 > ferret-master.mp4
sha256sum ferret-master.mp4
```
Expected 22892445 bytes, SHA256 43f79c9c3d1127c525c77925bab3d89b0519356f97c0f0798662e9878cff0e1b. Parts were fetched and concatenation proved byte-identical. This avoids the connector's 16 MiB request maximum; do not upload the parts individually.