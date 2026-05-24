import mpmath
import numpy as np

def mb(width: int, height: int, x_min: mpmath.mpf, x_max: mpmath.mpf, y_min: mpmath.mpf, y_max: mpmath.mpf, max_iter: int, res_mult: float = 1):
  x = np.linspace(float(x_min), float(x_max), round(width*res_mult))
  y = np.linspace(float(y_min), float(y_max), round(height*res_mult))
  X, Y = np.meshgrid(x, y)
  c = X + 1j * Y

  z = np.zeros_like(c)
  escape_time = np.full(c.shape, max_iter, dtype=int)
  z_at_escape = np.zeros_like(c)

  active = np.ones(c.shape, dtype=bool)

  for i in range(max_iter):
    z[active] = z[active]**2 + c[active]
    escaped = active & (z.real**2 + z.imag**2 > 1024*1024)
    z_at_escape[escaped] = z[escaped]

    escape_time[escaped] = i + 1
    active &= ~escaped

    if not active.any():
      break

  mask = escape_time < max_iter
  smooth = escape_time.copy()
  smooth[mask] = escape_time[mask] + 1 - np.log2(np.log(np.abs(z_at_escape[mask])))
  return smooth
