from drv import Game
g=Game(); g.put(virt=True,fps=30,noswap=True); g.step(20,look=[180,-85]); g.put(rec='/home/claude/film/raw/t5'); g.step(3); g.put(rec=''); g.step(1)
