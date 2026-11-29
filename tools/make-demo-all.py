#!/usr/bin/env python3
"""Generate one sample file per supported extension into web/demo/all/.

Every file is either produced here (text formats, PIL images, ffmpeg media,
tar/gzip archives, a minimal ODS, a minimal GLB) or copied from the existing
demo set. Formats this machine cannot synthesise are reported at the end; the
template still lists them, marked as having no sample.
"""
import json, os, shutil, subprocess, sys, zipfile, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEMO = ROOT / "web" / "demo"
OUT = DEMO / "all"
OUT.mkdir(parents=True, exist_ok=True)

def w(name, text, mode="w"):
    p = OUT / name
    p.write_text(text) if isinstance(text, str) else p.write_bytes(text)
    return p

def cp(src, name):
    shutil.copyfile(DEMO / src, OUT / name)

made, copied, failed = [], [], []

# ---------------------------------------------------------------- text family
TEXT = {
 "notes.txt": "A plain text note.\nSecond line, so the viewer has something to scroll.\n",
 "example.md": "# Markdown\n\nA heading, **bold**, `code`, and a [link](https://example.com).\n",
 "example.markdown": "# Markdown (long extension)\n",
 "example.ini": "[section]\nkey = value\n",
 "example.cfg": "key=value\nother=42\n",
 "example.conf": "server {\n  listen 80;\n}\n",
 "example.log": "2026-11-29T10:00:00Z INFO started\n2026-11-29T10:00:01Z WARN example\n",
 "example.html": "<!doctype html><title>Example</title><p>Hello.</p>\n",
 "example.htm": "<!doctype html><title>Example</title><p>Hello (htm).</p>\n",
 "example.css": ":root { --ink: #111; }\nbody { color: var(--ink); }\n",
 "example.js": "export const add = (a, b) => a + b;\n",
 "example.mjs": "export default function greet(name) { return `hi ${name}`; }\n",
 "example.ts": "export const add = (a: number, b: number): number => a + b;\n",
 "example.tsx": "export const A = () => <span>hello</span>;\n",
 "example.jsx": "export const B = () => <span>hello</span>;\n",
 "example.py": "def add(a, b):\n    return a + b\n\nprint(add(2, 3))\n",
 "example.rb": "def add(a, b) = a + b\nputs add(2, 3)\n",
 "example.go": "package main\n\nimport \"fmt\"\n\nfunc main() { fmt.Println(2 + 3) }\n",
 "example.rs": "fn add(a: i32, b: i32) -> i32 { a + b }\n\nfn main() { println!(\"{}\", add(2, 3)); }\n",
 "example.c": "#include <stdio.h>\nint main(void){ printf(\"%d\\n\", 2+3); return 0; }\n",
 "example.h": "#pragma once\nint add(int a, int b);\n",
 "example.cpp": "#include <iostream>\nint main(){ std::cout << 2+3 << \"\\n\"; }\n",
 "example.hpp": "#pragma once\ninline int add(int a, int b){ return a+b; }\n",
 "example.cs": "class P { static void Main(){ System.Console.WriteLine(2+3); } }\n",
 "example.java": "class P { public static void main(String[] a){ System.out.println(2+3); } }\n",
 "example.kt": "fun main(){ println(2+3) }\n",
 "example.lua": "print(2+3)\n",
 "example.sh": "#!/bin/sh\necho \"hello from sh\"\n",
 "example.bash": "#!/usr/bin/env bash\nset -euo pipefail\necho \"hello from bash\"\n",
 "example.zsh": "#!/usr/bin/env zsh\nprint \"hello from zsh\"\n",
 "example.sql": "select id, name from parts order by id;\n",
 "example.glsl": "#version 330 core\nout vec4 frag;\nvoid main(){ frag = vec4(1.0); }\n",
 "example.hlsl": "float4 main() : SV_Target { return float4(1,1,1,1); }\n",
 "example.vsh": "#version 330 core\nvoid main(){ gl_Position = vec4(0.0); }\n",
 "example.fsh": "#version 330 core\nvoid main(){ gl_FragColor = vec4(1.0); }\n",
 "example.vue": "<template><p>{{ msg }}</p></template>\n<script>export default { data: () => ({ msg: 'hi' }) }</script>\n",
 "example.svelte": "<script>let msg = 'hi';</script>\n<p>{msg}</p>\n",
}
for n, t in TEXT.items():
    w(n, t); made.append(n)

# ------------------------------------------------------------------ data
DATA = {
 "example.json": '{"name": "example", "count": 3, "ok": true}\n',
 "example.jsonc": '{\n  // comment\n  "name": "example",\n  "count": 3\n}\n',
 "example.yaml": "name: example\ncount: 3\nparts:\n  - id: 1\n  - id: 2\n",
 "example.yml": "name: example\ncount: 4\n",
 "example.toml": '[project]\nname = "example"\nversion = "1.0.0"\n',
 "example.xml": '<?xml version="1.0"?>\n<parts><part id="1"/><part id="2"/></parts>\n',
 "example.plist": '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n<plist version="1.0"><dict><key>name</key><string>example</string></dict></plist>\n',
}
for n, t in DATA.items():
    w(n, t); made.append(n)

# ------------------------------------------------------------ sheets + csv
w("example.csv", "id,name,qty\n1,bracket,4\n2,washer,12\n"); made.append("example.csv")
w("example.tsv", "id\tname\tqty\n1\tbracket\t4\n2\twasher\t12\n"); made.append("example.tsv")
cp("inventory.xlsx", "example.xlsx"); copied.append("example.xlsx")
# xlsm is an xlsx package plus a vba project; the sheet part alone is still readable
cp("inventory.xlsx", "example.xlsm"); copied.append("example.xlsm (xlsx package)")
# minimal, valid ODS: mimetype must be the first, stored entry
with zipfile.ZipFile(OUT / "example.ods", "w") as z:
    z.writestr(zipfile.ZipInfo("mimetype"), "application/vnd.oasis.opendocument.spreadsheet")
    z.writestr("content.xml", """<?xml version="1.0"?>
<office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
 xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0"
 xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" office:version="1.2">
 <office:body><office:spreadsheet><table:table table:name="Sheet1">
  <table:table-row><table:table-cell office:value-type="string"><text:p>id</text:p></table:table-cell>
  <table:table-cell office:value-type="string"><text:p>part</text:p></table:table-cell></table:table-row>
  <table:table-row><table:table-cell office:value-type="float" office:value="1"><text:p>1</text:p></table:table-cell>
  <table:table-cell office:value-type="string"><text:p>bracket</text:p></table:table-cell></table:table-row>
 </table:table></office:spreadsheet></office:body></office:document-content>""")
made.append("example.ods")

# ------------------------------------------------------- notebook, ebook
cp("ring-buffer.ipynb", "example.ipynb"); copied.append("example.ipynb")
cp("field-notes.epub", "example.epub"); copied.append("example.epub")
w("example.fb2", """<?xml version="1.0" encoding="UTF-8"?>
<FictionBook xmlns="http://www.gribuser.ru/xml/fictionbook/2.0">
 <description><title-info><book-title>Example</book-title></title-info></description>
 <body><section><title><p>Chapter one</p></title><p>FictionBook text.</p></section></body>
</FictionBook>
"""); made.append("example.fb2")

# ---------------------------------------------------------------- subtitles
w("example.srt", "1\n00:00:00,000 --> 00:00:02,000\nFirst cue.\n\n2\n00:00:02,500 --> 00:00:04,000\nSecond cue.\n"); made.append("example.srt")
w("example.vtt", "WEBVTT\n\n00:00.000 --> 00:02.000\nFirst cue.\n"); made.append("example.vtt")
w("example.ass", "[Script Info]\nScriptType: v4.00+\n\n[Events]\nFormat: Layer, Start, End, Style, Text\nDialogue: 0,0:00:00.00,0:00:02.00,Default,First cue.\n"); made.append("example.ass")
w("example.ssa", "[Script Info]\nScriptType: v4.00\n\n[Events]\nFormat: Marked, Start, End, Style, Text\nDialogue: Marked=0,0:00:00.00,0:00:02.00,Default,First cue.\n"); made.append("example.ssa")
w("example.sbv", "0:00:00.000,0:00:02.000\nFirst cue.\n"); made.append("example.sbv")

# ------------------------------------------------------- calendar + contacts
w("example.ics", "BEGIN:VCALENDAR\nVERSION:2.0\nPRODID:-//Nookstacks//EN\nBEGIN:VEVENT\nUID:1@example\nDTSTART:20261129T100000Z\nSUMMARY:Review\nEND:VEVENT\nEND:VCALENDAR\n"); made.append("example.ics")
w("example.vcf", "BEGIN:VCARD\nVERSION:3.0\nFN:Example Person\nEMAIL:example@example.com\nEND:VCARD\n"); made.append("example.vcf")

# ------------------------------------------------------------------- geo
cp("site.geojson", "example.geojson"); copied.append("example.geojson")
w("example.gpx", """<?xml version="1.0"?>
<gpx version="1.1" creator="Nookstacks" xmlns="http://www.topografix.com/GPX/1/1">
 <trk><name>Example</name><trkseg>
  <trkpt lat="51.500" lon="-0.120"/><trkpt lat="51.501" lon="-0.118"/>
 </trkseg></trk>
</gpx>
"""); made.append("example.gpx")
w("example.kml", """<?xml version="1.0"?>
<kml xmlns="http://www.opengis.net/kml/2.2"><Document><Placemark><name>Site</name>
<Point><coordinates>-0.120,51.500,0</coordinates></Point></Placemark></Document></kml>
"""); made.append("example.kml")

# --------------------------------------------------------------- diagrams
cp("flow.mmd", "example.mmd"); copied.append("example.mmd")
w("example.mermaid", "graph TD\n  A[Start] --> B{Choice}\n  B -->|yes| C[Done]\n"); made.append("example.mermaid")
cp("flow.drawio", "example.drawio"); copied.append("example.drawio")
cp("bracket.dxf", "example.dxf"); copied.append("example.dxf")

# ------------------------------------------------------------------ midi
cp("scale.mid", "example.mid"); copied.append("example.mid")
cp("scale.mid", "example.midi"); copied.append("example.midi")

# -------------------------------------------------------------- 3d models
cp("cube.3mf", "example.3mf"); copied.append("example.3mf")
cp("example-washer.stl", "example.stl"); copied.append("example.stl")
cp("rogue.obj", "example.obj"); copied.append("example.obj")
w("example.ply", """ply
format ascii 1.0
element vertex 3
property float x
property float y
property float z
element face 1
property list uchar int vertex_indices
end_header
0 0 0
1 0 0
0 1 0
3 0 1 2
"""); made.append("example.ply")
w("example.gltf", json.dumps({
  "asset": {"version": "2.0", "generator": "Nookstacks demo"},
  "scenes": [{"nodes": [0]}],
  "nodes": [{"mesh": 0}],
  "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1}]}],
  "buffers": [{"uri": "data:application/octet-stream;base64,AAAAAAAAAAAAAAAAAACAPwAAAAAAAAAAAAAAAAAAgD8AAAAA", "byteLength": 36}],
  "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 36, "target": 34962}],
  "accessors": [{"bufferView": 0, "componentType": 5126, "count": 3, "type": "VEC3",
                 "min": [0,0,0], "max": [1,1,0]}]
}, indent=1)); made.append("example.gltf")
# minimal binary glTF: JSON chunk only
gl = json.dumps({"asset": {"version": "2.0"}, "scenes": [{"nodes": []}], "scene": 0}).encode()
gl += b" " * ((4 - len(gl) % 4) % 4)
with open(OUT / "example.glb", "wb") as f:
    f.write(b"glTF" + (2).to_bytes(4, "little") + (12 + 8 + len(gl)).to_bytes(4, "little"))
    f.write(len(gl).to_bytes(4, "little") + b"JSON" + gl)
made.append("example.glb")
w("example.dae", """<?xml version="1.0" encoding="utf-8"?>
<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1">
 <asset><unit meter="1"/><up_axis>Y_UP</up_axis></asset>
 <library_geometries><geometry id="tri"><mesh>
  <source id="pos"><float_array id="pos-array" count="9">0 0 0 1 0 0 0 1 0</float_array>
   <technique_common><accessor source="#pos-array" count="3" stride="3">
    <param name="X" type="float"/><param name="Y" type="float"/><param name="Z" type="float"/>
   </accessor></technique_common></source>
  <vertices id="v"><input semantic="POSITION" source="#pos"/></vertices>
  <triangles count="1"><input semantic="VERTEX" source="#v" offset="0"/>
   <p>0 1 2</p></triangles>
 </mesh></geometry></library_geometries>
 <scene><instance_visual_scene url="#scene"/></scene>
</COLLADA>
"""); made.append("example.dae")

# ----------------------------------------------------------------- images
cp("board-render.png", "example.png"); copied.append("example.png")
try:
    from PIL import Image
    im = Image.open(DEMO / "board-render.png").convert("RGB")
    im = im.resize((320, 200))
    for ext, fmt in [("jpg","JPEG"), ("jpeg","JPEG"), ("webp","WEBP"), ("bmp","BMP"), ("gif","GIF")]:
        im.save(OUT / f"example.{ext}", fmt); made.append(f"example.{ext}")
    try:
        im.save(OUT / "example.avif", "AVIF"); made.append("example.avif")
    except Exception:
        failed.append("avif (no AVIF encoder in Pillow)")
except Exception as e:
    failed.append(f"images: {e}")
w("example.svg", """<svg xmlns="http://www.w3.org/2000/svg" width="120" height="80" viewBox="0 0 120 80">
 <rect width="120" height="80" fill="#101418"/>
 <circle cx="60" cy="40" r="24" fill="#5ac8fa"/>
 <text x="60" y="74" font-size="10" fill="#fff" text-anchor="middle">SVG</text>
</svg>
"""); made.append("example.svg")

# -------------------------------------------------------------------- pdf
cp("example-sheet.pdf", "example.pdf"); copied.append("example.pdf")

# ---------------------------------------------------------- archive family
cp("bundle.zip", "example.zip"); copied.append("example.zip")
subprocess.run(["tar","-cf",str(OUT/"example.tar"),"-C",str(DEMO),"notes.md","config.json"], check=True); made.append("example.tar")
subprocess.run(["tar","-czf",str(OUT/"example.tgz"),"-C",str(DEMO),"notes.md","config.json"], check=True); made.append("example.tgz")
shutil.copyfile(OUT/"example.tgz", OUT/"example.tar.gz"); made.append("example.tar.gz")
with open(OUT/"example.gz","wb") as fh, open(DEMO/"notes.md","rb") as src:
    import gzip as _gz
    fh.write(_gz.compress(src.read())); made.append("example.gz")

# ------------------------------------------------------------- media (ffmpeg)
def ff(args):
    r = subprocess.run(["ffmpeg","-y","-loglevel","error",*args], capture_output=True, text=True)
    return r.returncode == 0, r.stderr.strip()

AUD = DEMO/"example-tone.mp3"
for ext, codec in [("wav","pcm_s16le"),("ogg","libvorbis"),("m4a","aac"),("flac","flac"),("opus","libopus")]:
    ok, err = ff(["-i",str(AUD),"-t","3",str(OUT/f"example.{ext}")] if codec=="pcm_s16le" else
                 ["-i",str(AUD),"-t","3","-c:a",codec,str(OUT/f"example.{ext}")])
    (made if ok else failed).append(f"example.{ext}" if ok else f"{ext}: {err[:80]}")
cp("example-tone.mp3", "example.mp3"); copied.append("example.mp3")

VID = DEMO/"example-clip.mp4"
for ext, codec in [("webm","libvpx-vp9"),("mov","h264"),("mkv","h264"),("m4v","h264")]:
    args = ["-i",str(VID),"-t","2","-c:v",codec,"-an",str(OUT/f"example.{ext}")]
    if codec == "libvpx-vp9": args += ["-b:v","1M"]
    ok, err = ff(args)
    (made if ok else failed).append(f"example.{ext}" if ok else f"{ext}: {err[:80]}")
cp("example-clip.mp4", "example.mp4"); copied.append("example.mp4")

print(f"generated {len(made)} files, copied {len(copied)}")
print("cannot synthesise here:", failed)
print("total files in demo/all:", len(list(OUT.iterdir())))
