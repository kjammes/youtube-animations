"""Blender entry point for one clip (build.sh calls this; you rarely need to).

  blender -b --factory-startup --python common/run_clip.py -- \
      --clip topics/<topic>/clips/NN_name.py --out build/<topic>/NN_name.blend [--sfx 0]

Puts common/ and the topic folder on sys.path (so a clip can
`from animkit import *` and import the topic's own modules), loads
topics/<topic>/topic.json into animkit.TOPIC, then runs the clip script.
"""
import json
import os
import runpy
import sys

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
clip = os.path.abspath(argv[argv.index("--clip") + 1])
topic_dir = os.path.dirname(os.path.dirname(clip))
common = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [common, topic_dir]

import animkit  # noqa: E402

with open(os.path.join(topic_dir, "topic.json")) as f:
    animkit.TOPIC.update(json.load(f))
animkit.TOPIC.setdefault("name", os.path.basename(topic_dir))
runpy.run_path(clip, run_name="__main__")
