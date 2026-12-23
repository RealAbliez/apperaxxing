from fidgetkit import *
import everturn_kin as K
SECONDS = 8
N, LINK = 6, 31.3
def turn(t):                      # four quarter turns, with a short rest each time a round of faces lies open
    return keys(t, [(0, 0), (0.3, 0), (2, 90), (2.3, 90), (4, 180), (4.3, 180), (6, 270), (6.3, 270), (8, 360)])
def place(t): return K.places(turn(t), N, LINK)
