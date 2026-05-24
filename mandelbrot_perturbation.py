import numpy as np
import mpmath
from numpy.typing import NDArray

mpmath.mp.dps = 100
ESCAPE_TEST = 1024 * 1024

def mb(width: int, height: int, x_min: mpmath.mpf, x_max: mpmath.mpf, y_min: mpmath.mpf, y_max: mpmath.mpf, max_iter: int, res_mult: float = 1):

  C = find_reference(x_min, x_max, y_min, y_max, round(height / 10), round(width / 10), max_iter)
  
  W = round(width * res_mult)
  H = round(height * res_mult)
  dx = (x_max - x_min) / (W - 1)
  dy = (y_max - y_min) / (H - 1)
  delta_x = np.array([float((x_min + i*dx) - C.real) for i in range(W)], dtype=np.float64)
  delta_y = np.array([float((y_min + j*dy) - C.imag) for j in range(H)], dtype=np.float64)
  DX, DY = np.meshgrid(delta_x, delta_y)
  delta = DX + 1j*DY

  escape_time = np.full(delta.shape, max_iter, dtype=int)
  z_at_escape = np.zeros_like(delta)

  active = np.ones(delta.shape, dtype=bool)

  Z_ref = iterate_zns(C, max_iter)
  Z_ref_np = np.array([complex(z) for z in Z_ref], dtype=np.complex128)
  L = len(Z_ref_np)

  epsilon = np.zeros_like(delta)
  ref_idx = np.zeros(delta.shape, dtype=int)

  for n in range(max_iter):
    Zn = Z_ref_np[ref_idx]
    z_full = Zn + epsilon
    escaped = active & (np.abs(z_full) > 1024)
    z_at_escape[escaped] = z_full[escaped]
    escape_time[escaped] = n
    active &= ~escaped

    if not active.any():
      break

    # Rebasing: when the reference orbit runs out, or the true orbit gets closer
    # to 0 than epsilon (the glitch condition), restart against Z_ref[0] == 0 so a
    # single short reference covers every pixel without glitches.
    rebase = active & ((ref_idx + 1 >= L) | (np.abs(z_full) < np.abs(epsilon)))
    epsilon[rebase] = z_full[rebase]
    ref_idx[rebase] = 0
    Zn = Z_ref_np[ref_idx]

    epsilon[active] = 2*Zn[active]*epsilon[active] + epsilon[active]**2 + delta[active]
    ref_idx[active] += 1

  mask = escape_time < max_iter
  smooth = escape_time.astype(float)
  smooth[mask] = escape_time[mask] + 1 - np.log2(np.log(np.abs(z_at_escape[mask])))
  return smooth

def find_reference(x_min, x_max, y_min, y_max, height, width, max_iter):
  candidates = choose_candidates(x_min, x_max, y_min, y_max, height, width)
  return find_best_candidate(candidates, x_min, x_max, y_min, y_max, height, width, max_iter)

def choose_candidates(x_min, x_max, y_min, y_max, H, W):
  dx = (x_max - x_min) / (W - 1)
  dy = (y_max - y_min) / (H - 1)
  x = np.array([float(x_min + i*dx) for i in range(W)], dtype=np.float64)
  y = np.array([float(y_min + j*dy) for j in range(H)], dtype=np.float64)
  X, Y = np.meshgrid(x, y)
  return X + 1j*Y

def find_best_candidate(candidates, x_min, x_max, y_min, y_max, height, width, max_iter):
  z = np.zeros_like(candidates)
  escape_time = np.full(candidates.shape, max_iter, dtype=int)
  active = np.ones(candidates.shape, dtype=bool)

  for i in range(max_iter):
    z[active] = z[active]**2 + candidates[active]
    escaped = active & (z.real**2 + z.imag**2 > 4)

    escape_time[escaped] = i + 1
    active &= ~escaped

    if not active.any():
      break

  best_iters = np.max(escape_time)
  print(best_iters)
  survivors = np.argwhere(escape_time == best_iters)
  centroid = survivors.mean(axis=0)
  # print(centroid)
  # print(survivors)
  dists = np.linalg.norm(survivors - centroid, axis=1)
  # print(dists)
  y, x = survivors[np.argmin(dists)]
  cx = mpmath.mpf(x_min) + (mpmath.mpf(x_max) - mpmath.mpf(x_min)) * x / (width - 1)
  cy = mpmath.mpf(y_min) + (mpmath.mpf(y_max) - mpmath.mpf(y_min)) * y / (height - 1)
  return mpmath.mpc(cx, cy)

def iterate_zns(C, max_iter):
  Zn = [mpmath.mpc(0)]

  for i in range(max_iter - 1):
    next: mpmath.mpc = Zn[i]**2 + C
    Zn.append(next)
    if next.real**2 + next.imag**2 > ESCAPE_TEST:
      break

  print(len(Zn))

  return Zn