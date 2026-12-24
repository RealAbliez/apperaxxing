# Thumb globe with a ratchet lock

Replaces the pod and the collar. The ball already printed from `../pla` still fits.

1. `1-print-first-collar-and-test-ring.3mf`: the real collar, and the top slice of the new pod to try it in.
2. `2-new-pod.3mf`: the whole pod. Print it once the collar clicks into the ring.

Why: neither earlier collar (`../pla`, `../easy`) locked when printed. They relied on hidden bumps 0.2 to 0.35 mm high at one exact angle.

How it locks: three lugs 2 mm deep slide under a ramp, so the collar pulls itself tight like a jar lid, wherever the print's size puts that. Three arms click over notches every 10 degrees and hold it there.

Simulated from every face 0.1 mm undersized to 0.2 mm oversized (`turn_test.py`): drops in, turns, and passes at least one click. At 0.25 mm oversized it doesn't click. **Not printed yet.** `lock.py` makes the parts from the plain shapes in `base/`.
