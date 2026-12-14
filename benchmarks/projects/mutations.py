"""Faults introduced one at a time after generation, outside the primary score."""

TILES = {
    "refresh uses ordinary get": "Cache.refresh = Cache.get",
    "batch loses repeated keys": """
_refresh = Cache.refresh_many
def _distinct(self, keys, load_many):
    return _refresh(self, list(dict.fromkeys(keys)), load_many)
Cache.refresh_many = _distinct
""",
    "empty batch calls loader": """
_refresh = Cache.refresh_many
def _empty(self, keys, load_many):
    keys = list(keys)
    if not keys:
        load_many([])
    return _refresh(self, keys, load_many)
Cache.refresh_many = _empty
""",
    "view skips forced strip load": "MapView.refresh_strip = MapView.strip",
}

BOARD = {
    "empty undo claims success": """
const undo = module.exports.Board.prototype.undo;
module.exports.Board.prototype.undo = function() { undo.call(this); return true; };
""",
    "redo forgets to move": "module.exports.Board.prototype.redo = () => false;",
    "reloading identical content keeps history": """
const load = module.exports.Board.prototype.load;
module.exports.Board.prototype.load = function(text) {
  if (text !== this.save()) return load.call(this, text);
};
""",
    "zero limit silently defaults": """
const Original = module.exports.Board;
module.exports.Board = class extends Original {
  constructor(options) { super(options?.historyLimit === 0 ? {} : options); }
};
""",
}
