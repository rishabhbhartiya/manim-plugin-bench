from manim import *
from statanim.charts.bar_chart3d import GroupedBarChart3D


class Grouped(ThreeDScene):
    def construct(self):
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES, zoom=0.8)
        chart = GroupedBarChart3D(
            [[3, 4], [5, 2], [2, 6]], category_labels=["Q1", "Q2", "Q3"],
            series_labels=["A", "B"], x_start=-2, z_scale=0.5, scene=self,
        )
        self.play(chart.animate_grow())
        self.play(chart.animate.highlight_series(1))
        self.wait()
