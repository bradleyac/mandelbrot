from matplotlib.colors import LogNorm, PowerNorm
import matplotlib.pyplot as plt

from mandelbrot import mb
from mandelbrot_viewer import MandelbrotViewer


def main():
    width = 1000
    height = 800
    max_iter = 500
    viewer = MandelbrotViewer(width, height, max_iter)
    plt.show()

if __name__ == "__main__":
    main()
