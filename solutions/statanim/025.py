from manim import *
from statanim.charts.scatter_plot3d import ScatterPlot3D, ScatterSeries


class Scatter(ThreeDScene):
    def construct(self):
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES, zoom=0.8)
        rng = np.random.default_rng(0)
        x = rng.normal(size=30)
        series = ScatterSeries(x, 2 * x + rng.normal(size=30) * 0.5, rng.normal(size=30))
        plot = ScatterPlot3D(series)
        self.play(plot.animate_plot_points())
        self.play(plot.animate_fit_plane())
        self.play(plot.animate_draw_residuals())
        self.wait()
