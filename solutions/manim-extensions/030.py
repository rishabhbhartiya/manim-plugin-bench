from manim import *
from manim_extensions.data_structures import MArray, MArrayDirection, MArrayPointer


class Pointer(Scene):
    def construct(self):
        arr = MArray(self, [4, 8, 15, 16, 23], label="nums")
        self.add(arr)
        ptr = MArrayPointer(self, arr, index=0, label="i", pointer_pos=MArrayDirection.UP)
        self.play(Create(ptr))
        ptr.shift_to_elem(2)
        arr.append_elem(42)
        ptr.shift_to_elem(5)
        ptr.update_mob_label("end")
        self.wait(0.5)
