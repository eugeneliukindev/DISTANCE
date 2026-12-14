def summary(show):
    return {"count": len(show.segments()), "seconds": show.duration()}
