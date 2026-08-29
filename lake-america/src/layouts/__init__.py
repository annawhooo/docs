"""Layout registry: designs.yaml `layout:` -> render function(job, ctx) -> RGBA."""
from . import badge, big_word, centered_lines, collegiate, distressed, label, local, retro, stack

LAYOUTS = {
    "stack": stack.render,
    "big_word": big_word.render,
    "label": label.render,
    "collegiate": collegiate.render,
    "centered_lines": centered_lines.render,
    "distressed": distressed.render,
    "badge": badge.render,
    "local": local.render,
    "retro": retro.render,
}
