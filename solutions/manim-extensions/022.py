from manim import *
from manim_extensions.algorithm.node import Node
from manim_extensions.algorithm.queue import Queue


class QueueOps(Scene):
    def construct(self):
        q = Queue(capacity=4, init_data=[7], total_width=8)
        self.add(q)
        for value in ["3", "9"]:
            self.play(Queue.Enqueue(q, Node(value).next_to(q, RIGHT, buff=1.5)))
        self.wait(0.5)
        self.play(Queue.Dequeue(q))
        self.wait(0.5)
