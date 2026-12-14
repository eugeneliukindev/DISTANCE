from clip import Clip
from player import back, skip
from remote import forward

clip = Clip(60000)
assert skip(clip) == 7000
assert forward(clip, 3) == 10000
assert back(clip) == 3000
assert clip.position_ms() == 3000
