# A bunch of re-usable helper functions

def to_pgvector(values):
    return "[" + ",".join(f"{x:.6f}" for x in values) + "]"
