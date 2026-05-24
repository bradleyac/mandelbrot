from matplotlib import pyplot as plt
from matplotlib import colormaps
from matplotlib.colors import PowerNorm
from matplotlib.widgets import RectangleSelector
import mpmath

from mandelbrot_perturbation import mb as mbt
from mandelbrot import mb

colormaps_list = list(colormaps.keys())


class MandelbrotViewer:
  def __init__(self, width, height, max_iter):
    self.width = width
    self.height = height
    self.max_iter = max_iter

    x_min = mpmath.mpf('-2.5')
    x_max = mpmath.mpf('1.0')
    y_min = mpmath.mpf('-1.25')
    y_max = mpmath.mpf('1.25')


    self.fig, self.ax = plt.subplots(figsize=(10, 8), dpi=100)
    self.color_index = 0
    self.res_mult = 1
    self.mb = mbt

    bbox = self.ax.get_window_extent()
    target_aspect_ratio = mpmath.mpf(bbox.width) / mpmath.mpf(bbox.height)

    cx, cy = (x_min + x_max) / mpmath.mpf(2),(y_min + y_max) / mpmath.mpf(2)
    w, h = x_max - x_min, y_max - y_min

    selection_aspect_ratio = w / h
    if selection_aspect_ratio < target_aspect_ratio:
      w = h * target_aspect_ratio
    else:
      h = w / target_aspect_ratio

    print("view aspect:", float(w/h))
    print("disp aspect:", bbox.width / bbox.height)

    self.selector = RectangleSelector(self.ax, self.on_select, button=[1], minspanx=5, minspany=5, spancoords='pixels', useblit=True, interactive=False)
    self.fig.canvas.mpl_connect('button_press_event', self.on_click)
    self.fig.canvas.mpl_connect('key_press_event', self.on_key)

    toolbar = self.fig.canvas.manager.toolbar
    if toolbar is not None:
      toolbar.home = self.go_home
    
    self.render(cx - w/2, cx + w/2, cy - h/2, cy + h/2)
    
  def on_key(self, event):
    if event.key == 'left':
      self.color_index = (self.color_index - 1) % len(colormaps_list)
      print(colormaps_list[self.color_index])
      self.rerender()
    if event.key == 'right':
      self.color_index = (self.color_index + 1) % len(colormaps_list)
      print(colormaps_list[self.color_index])
      self.rerender()
    if event.key == 'up':
      self.res_mult += .25
      print(self.res_mult)
      self.rerender()
    if event.key == 'down':
      self.res_mult -= .25
      print(self.res_mult)
      self.rerender()
    if event.key == 'P':
      self.mb = mbt if self.mb == mb else mb
      print(self.mb == mb)
      self.rerender()

  def go_home(self, *args, **kwargs):
    self.render(*self.default_bounds)

  def on_select(self, eclick, erelease):
    print(eclick, erelease)
    if eclick.xdata is None or erelease.xdata is None:
      return
    
    bbox = self.ax.get_window_extent()

    fx0 = (eclick.x - bbox.x0) / bbox.width
    fx1 = (erelease.x - bbox.x0) / bbox.width
    fy0 = (eclick.y - bbox.y0) / bbox.height
    fy1 = (erelease.y - bbox.y0) / bbox.height

    fx0, fx1 = sorted([fx0, fx1])
    fy0, fy1 = sorted([fy0, fy1])

    span_x = self.x_max - self.x_min
    span_y = self.y_max - self.y_min

    x_min = self.x_min + fx0 * span_x
    x_max = self.x_min + fx1 * span_x
    y_min = self.y_min + fy0 * span_y
    y_max = self.y_min + fy1 * span_y

    # if x_max - x_min < 1e-12 or y_max - y_min < 1e-12:
    #   return

    bbox = self.ax.get_window_extent()
    target_aspect_ratio = mpmath.mpf(bbox.width) / mpmath.mpf(bbox.height)

    cx, cy = (x_min + x_max) / mpmath.mpf(2),(y_min + y_max) / mpmath.mpf(2)
    w, h = x_max - x_min, y_max - y_min

    selection_aspect_ratio = w / h
    if selection_aspect_ratio < target_aspect_ratio:
      w = h * target_aspect_ratio
    else:
      h = w / target_aspect_ratio

    print("view aspect:", float((w) / (h)))
    print("disp aspect:", bbox.width / bbox.height)

    self.render(cx - w/2, cx + w/2, cy - h/2, cy + h/2)

  def on_click(self, event):
    if event.button == 3 and event.inaxes == self.ax:
      x_min, x_max = self.ax.get_xlim()
      y_min, y_max = self.ax.get_ylim()

      cx, cy = (x_min + x_max) / 2,(y_min + y_max) / 2

      half_w, half_h = x_max - x_min, y_max - y_min

      self.render(cx - half_w, cx + half_w, cy - half_h, cy + half_h)

  def rerender(self):
    x_min, x_max = self.ax.get_xlim()
    y_min, y_max = self.ax.get_ylim()
    self.render(x_min, x_max, y_min, y_max)

  def render(self, x_min, x_max, y_min, y_max):
    self.x_min = x_min
    self.x_max = x_max
    self.y_min = y_min
    self.y_max = y_max
    escape_time = self.mb(self.width, self.height, x_min, x_max, y_min, y_max, self.max_iter, self.res_mult)
    mask = escape_time < self.max_iter

    self.ax.clear()
    
    plt.imshow(escape_time, cmap=colormaps.get(colormaps_list[self.color_index]), 
        extent=[float(x_min), float(x_max), float(y_min), float(y_max)],
        origin='lower',
        norm=None) #PowerNorm(gamma=.3, vmin=escape_time[mask].min(), vmax=escape_time[mask].max())
    self.ax.set_xlim(float(x_min), float(x_max))
    self.ax.set_ylim(float(y_min), float(y_max))
    self.fig.canvas.draw_idle()