import pkgutil
import re
from . import LADXTestBase
from ..LADXR.utils import formatText

MAX_LEN = 423

lines = pkgutil.get_data(__name__, "../LADXR/patches/marin.txt").splitlines(keepends=True)
while lines and lines[-1].strip() == b'':
    lines.pop(-1)

ap_lines = pkgutil.get_data(__name__, "../LADXR/patches/marin_ap.txt").splitlines(keepends=True)
while ap_lines and ap_lines[-1].strip() == b'':
    ap_lines.pop(-1)

lines.extend(ap_lines)

# stubs
rnd = None
def randomOrdinal(min: int, max: int, rnd) -> str:
    return f"{max}xx"
def randomNumber(min: int, max: int, rnd) -> str:
    return str(max)

class TestMarinText(LADXTestBase):
    def test_not_too_long(self):
        for line in lines:
            line = line.strip().decode("unicode_escape")
            line = line.replace("<marinLinesAmount>", str(len(lines)))
            line = re.sub(r'<rnd(?:(-?\d+),)?(-?\d+)>',
                lambda m: randomNumber(int(m.group(1)) if m.group(1) != None else 1, int(m.group(2))+1, rnd), line)
            line = re.sub(r'<ord(?:(-?\d+),)?(-?\d+)>',
                lambda m: randomOrdinal(int(m.group(1)) if m.group(1) != None else 1, int(m.group(2))+1, rnd), line)
            formatted = formatText(line)
            # not a hard limit but its our longest one that works and we really don't need to go longer
            self.assertTrue(len(formatted) <= MAX_LEN, f"{len(formatted)}: {line}")
