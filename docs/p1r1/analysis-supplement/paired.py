import functools, numpy as np

k = np.array([
    [0, 1, 10, 370, 17, 1, 1],
    [0, 5, 33, 267, 71, 17, 7],
    [1, 8, 43, 245, 78, 18, 7],
    [0, 0, 0, 400, 0, 0, 0],
    [3, 11, 29, 299, 35, 15, 8],
    [3, 11, 29, 299, 35, 15, 8]
])

p = [functools.reduce(np.convolve, [r / 400] * 400) for r in k]

q = np.array([np.searchsorted(d.cumsum(), [0.025, 0.975]) for d in p])

s = np.column_stack((k @ np.arange(-3, 4), q - 1200))

print(np.round(100 * s / 1200, 2))
