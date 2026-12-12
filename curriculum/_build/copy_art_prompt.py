"""Copy one radical-art prompt from a batch file to the clipboard (macOS pbcopy).

Usage, from the repo root:
    python3 curriculum/_build/copy_art_prompt.py <index> [batch-file]

<index> is 1-based, in batch-file order. The batch file defaults to the newest
*-batch.md in the radical-art staging folder.
"""
import glob
import os
import re
import subprocess
import sys

STAGE = 'curriculum/_build/generate_content/web/radical-art'

if len(sys.argv) not in (2, 3) or not sys.argv[1].isdigit():
    sys.exit(__doc__)
path = sys.argv[2] if len(sys.argv) == 3 else max(
    glob.glob(os.path.join(STAGE, '*-batch.md')), key=os.path.getmtime)

# Each section: "## <slug>", blank line, then the fenced prompt.
sections = re.findall(r'^## (\S+)\n\n```\n(.*?)\n```$', open(path).read(), re.M | re.S)
index = int(sys.argv[1])
if not 1 <= index <= len(sections):
    sys.exit(f'{path} has {len(sections)} prompts; pick 1-{len(sections)}')

slug, prompt = sections[index - 1]
subprocess.run(['pbcopy'], input=prompt.encode(), check=True)
print(f'Copied {index}/{len(sections)}: {slug}  ({path})')
