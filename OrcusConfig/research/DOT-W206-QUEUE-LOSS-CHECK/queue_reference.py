"""Independent ordinary input queue contract, not firmware or device integration.
A refused item remains caller-owned; queue does not silently drop it.
"""
from collections import deque
from dataclasses import dataclass

@dataclass(frozen=True)
class Sample:
    status: int
    x: int
    y: int


def within(x): return -32768 <= x <= 32767

class Queue:
    def __init__(self, capacity=8):
        if capacity < 1: raise ValueError('capacity')
        self.capacity=capacity
        self.items=deque()
    def offer(self, s):
        if not isinstance(s, Sample) or not (within(s.x) and within(s.y)):
            raise ValueError('invalid sample')
        if len(self.items)<self.capacity:
            self.items.append(s)
            return True
        # Merge only adjacent like-status events and only if exact sums are representable.
        t=self.items[-1]
        if t.status==s.status and within(t.x+s.x) and within(t.y+s.y):
            self.items[-1]=Sample(s.status,t.x+s.x,t.y+s.y)
            return True
        return False
    def take(self):
        return self.items.popleft() if self.items else None
