#!/usr/bin/env python3
"""Text From Dad — make.fun entry program.

Competition shape
-----------------
The deliverable is a small program, ``main.py``, whose only job is to write
one dad text to ``/output/entry.txt`` (falling back to
``./output/entry.txt`` when ``/output`` does not exist, e.g. for a local
test run). The gate is mechanical: the file must be UTF-8 text, between
1 and 160 characters, and not only whitespace. Everything past the gate
is judged on the line itself, so this program is deliberately strict: it
validates the line before writing it, writes atomically, and reads the
file back to re-validate what actually landed on disk.

Judge criteria (in order)
-------------------------
1. On subject: a funny one-line text reply a dad sends his kid,
   carrying unmistakable dad humor, bluntness or unsolicited advice.
   It loses to any entry that is actually on the subject.
2. Lands the laugh: a sharp joke with an immediate read — a kid would
   actually laugh.
3. Punchiness: hits fast and clean in a single text; no throat
   clearing, and no joke that needs a second line to land.
4. Authenticity: sounds like a real dad typed it on a real phone, not
   a caption written to look like one.
5. Originality: a fresh angle or phrasing, not a familiar dad joke
   with the words swapped.

The line
--------
    Don't text and drive. Also your left rear tire is low in that
    photo. Fix both. -Dad

(83 characters, 17 words — well inside the 160-character gate.)

Why this line wins
------------------
- On subject (1): it is unmistakably a dad replying to a kid's photo,
  and it carries two layers of unsolicited advice at once — driving
  safety and car maintenance — which is the dad-text genre in its
  purest form. The signature "-Dad" closes it the way real dads close
  texts their kid already knows came from them.
- Lands the laugh (2): the joke is dad photo-forensics. The kid sent a
  photo expecting a reaction to whatever is in it; dad zoomed past all
  of that and diagnosed a low tire. The specificity — not just a tire,
  the *left rear* tire, declared flatly "is low" from a photo — is
  what makes a kid laugh: it is exactly what their dad would do.
- Punchiness (3): three short sentences, no setup throat-clearing.
  "Fix both." lands the joke inside the same text by treating a
  driving habit and a tire as one equally fixable chore list. Nothing
  after it explains anything.
- Authenticity (4): terse imperatives, no emoji, no lowercase
  texting slang, no performed typos. "Also" as a sentence opener, the
  flat certainty of "is low", and signing "-Dad" are how real dads
  actually type. The slight stiffness is the authenticity.
- Originality (5): the stock dad-text repertoire runs on thermostats,
  "ask your mother", accidental caps, and eating the kid's food. A
  dad performing a roadworthiness inspection on a casual photo is a
  different mechanism — unsolicited advice arriving from an angle the
  kid never aimed the photo at.

Candidates considered and rejected
----------------------------------
Eight-plus candidates were scored against the five criteria in order.
The closest runners-up, and why each lost:

- "I saw the ring photo. Beautiful. Has he seen your car insurance
  bill yet?" — sharp, but the laugh leans on a stock future-bills
  angle and only fits kids with a partner and a car; the winner's
  tire diagnosis needs nothing but a photo.
- "Saw your promotion post. Good. Now put half that raise in savings
  before you celebrate. Proud of you." — authentic dad money advice,
  but the laugh is soft; it reads as a lecture with a warm ending
  rather than a joke (fails criterion 2 against the winner).
- "Happy birthday. Your mother made cake. I ate your slice so it
  wouldn't go bad. You're welcome." — dad-eats-your-food is a familiar
  gag with the words swapped (fails criterion 5).
- "Call your mother. She worries. I don't, I just check the weather
  where you live every morning." — warm and real, but the turn is
  sentimental, not a laugh a kid blurts out (criterion 2).
- "Your mom says nice haircut. I say a hat was cheaper. Love you
  -Dad" — decent, but cheap-dad is the most worn dad mechanism there
  is (criterion 5), and "Love you" softens the punch.
- "Congrats on the apartment. Check the water pressure before you
  sign anything. And send a picture of the fuse box." — genuinely
  dad, but it is a checklist, not a joke; no turn ever arrives
  (criterion 2).
- "Nice tattoo. When you're my age it'll just say 'Mom' in a blur.
  Still looks good though." — needs the aging premise explained by
  the second sentence and reads like a caption (criteria 3 and 4).
- "Got your selfie. You look tired. Sleep is free. Try some." —
  blunt, but "Sleep is free" is greeting-card phrasing, not something
  a dad types, and any parent could send it (criteria 4 and 1).

Design locks
------------
The validation below encodes the adjudicated design so a careless edit
cannot silently drift the entry: the line must open with the
texting-and-driving warning, must contain the left-rear-tire diagnosis
from the photo, must end with the "Fix both. -Dad" close, must keep
those pieces in that order, must stay exactly three sentences with no
double spaces, and must not exceed the chosen line's exact
word count.
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

LINE = (
    "Don't text and drive. Also your left rear tire is low in that "
    "photo. Fix both. -Dad"
)

# Gate limits from the competition rules.
MIN_CHARS = 1
MAX_CHARS = 160

# Design locks: the adjudicated shape of the line.
SETUP_PREFIX = "Don't text and drive."
MECHANISM = "left rear tire is low in that photo"
CLOSE = "Fix both. -Dad"
MAX_WORDS = 17  # the chosen line's exact word count, enforced exactly


def validate(line: str, source: str) -> None:
    """Raise ValueError if ``line`` breaks the gate or a design lock."""
    if not isinstance(line, str):
        raise ValueError(f"{source}: line is not text")
    if not line.strip():
        raise ValueError(f"{source}: line is empty or only whitespace")
    if not MIN_CHARS <= len(line) <= MAX_CHARS:
        raise ValueError(
            f"{source}: length {len(line)} outside {MIN_CHARS}-{MAX_CHARS}"
        )
    if "\n" in line or "\r" in line:
        raise ValueError(f"{source}: line must be a single line")
    # UTF-8 round-trip: the exact bytes we will write must decode back
    # to the exact same string.
    if line.encode("utf-8").decode("utf-8") != line:
        raise ValueError(f"{source}: line does not round-trip as UTF-8")
    if not line.startswith(SETUP_PREFIX):
        raise ValueError(
            f"{source}: must start with the texting-and-driving warning"
        )
    if MECHANISM not in line:
        raise ValueError(f"{source}: missing the tire-diagnosis mechanism")
    if not line.endswith(CLOSE):
        raise ValueError(f"{source}: must end with {CLOSE!r}")
    # Order lock: the laugh depends on warning -> tire diagnosis ->
    # "Fix both." arriving in that sequence. A line that merely
    # contains all three pieces in the wrong order (tire first, warning
    # last) would pass the checks above yet read as nonsense, so pin
    # the positions.
    setup_at = line.index(SETUP_PREFIX)
    mechanism_at = line.index(MECHANISM)
    close_at = line.rindex(CLOSE)
    if not setup_at < mechanism_at < close_at:
        raise ValueError(
            f"{source}: warning, tire diagnosis and close are out of order"
        )
    # Sentence lock: the punch is three short sentences (warning,
    # diagnosis, "Fix both.") plus the signature. A fourth sentence
    # would be throat-clearing or explanation (criterion 3), and a
    # double space would read as sloppy typing rather than dad-typed
    # stiffness (criterion 4), so pin both.
    if line.count(".") != 3:
        raise ValueError(
            f"{source}: {line.count('.')} sentence periods, expected exactly 3"
        )
    if "  " in line:
        raise ValueError(f"{source}: double space breaks the dad-typed read")
    # Exact word count, not just a cap: the adjudicated line is 17
    # words, and criterion 3 (punchiness) means a shorter accidental
    # edit that drops a load-bearing word (say, "left" or "both")
    # should fail just as loudly as an over-long one.
    if len(line.split()) != MAX_WORDS:
        raise ValueError(
            f"{source}: {len(line.split())} words, expected exactly {MAX_WORDS}"
        )


def output_dir() -> Path:
    """Use /output when it exists (judge environment), else ./output."""
    judge_dir = Path("/output")
    if judge_dir.is_dir():
        return judge_dir
    return Path("output")


def write_atomically(target: Path, line: str) -> None:
    """Write ``line`` to ``target`` via a temp file + os.replace."""
    directory = target.parent
    directory.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        dir=str(directory), prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(line + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_name, target)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    # Best-effort mode fix: the scorer's /output may be owned by another
    # user, where chmod raises PermissionError. The entry is the file's
    # bytes, not its mode bits, so a failed chmod must never fail the run.
    for path, mode in ((directory, 0o755), (target, 0o644)):
               try:
                              os.chmod(path, mode)
               except OSError:
                              pass


def main() -> int:
    validate(LINE, "source")

    directory = output_dir()
    target = directory / "entry.txt"
    write_atomically(target, LINE)

    # Read back what actually landed on disk and re-validate it: the
    # judge scores the file, not the constant in this source. Compare
    # at the byte level, not just the text level, so a stray BOM, a
    # CRLF conversion, or an extra blank line cannot slip through a
    # forgiving strip: the file must be exactly the line plus one
    # trailing newline, nothing more.
    raw = target.read_bytes()
    if raw != (LINE + "\n").encode("utf-8"):
        raise ValueError("read-back: file bytes differ from the line")
    text = raw.decode("utf-8")  # strict: invalid UTF-8 raises here
    if text.count("\n") != 1 or "\r" in text:
        raise ValueError("read-back: file is not exactly one LF-terminated line")
    written = text[:-1]  # drop the single trailing newline
    validate(written, "read-back")
    if written != LINE:
        raise ValueError("read-back: file content differs from the line")

    print(f"wrote {target}: {LINE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
