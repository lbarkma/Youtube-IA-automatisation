# Une seule image : la miniature.
FPS = 24; N = 12; D = N / FPS
F = lambda t: max(1, min(N, int(round(t * FPS)) + 1))
PLANS = [(0, 'P', 'mini')]; DEB = {'mini': 0}; FIN = {'mini': D}
