"""Small helpers around the KiCad 7 pcbnew Python API (headless)."""
import pcbnew

MM = 1e6

def mm(v):
    return int(round(v * MM))

def V(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))

def load(path):
    return pcbnew.IO_MGR.Load(pcbnew.IO_MGR.KICAD_SEXP, path)

def save(board, path):
    pcbnew.IO_MGR.Save(pcbnew.IO_MGR.KICAD_SEXP, path, board)

def xy(v):
    return (v.x / MM, v.y / MM)
