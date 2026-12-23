# Everturn (45) working notes

## Decisions
- Ring of SIX: exactly one way to move (8 is floppy), smallest centre hole. Exact kinematics in everturn_kin.py (`hinges(a, n, h)`), a = turn, 0..360. Shut at a = 0, 90, 180, 270.
- Tetra i sits between hinge i and i+1. Axes in a tetra: x = along hinge "0", y = along hinge "1", z = from hinge 0 (z=0) to hinge 1 (z=link).
- Each tetra = FRAME + FILLER, split by a four-plane saddle  z = link/2 + k(|y|-|x|)  that runs through the four long edges, so every face is one pure colour.
  FRAME carries both hinges (barrel on its own ridge, two noses with pin holes at its leg tips), so pull never goes through the split.
  FILLER drops in along z and is then trapped under the next frame's barrel (shape capture); a small snap stem only stops rattle.
- PIN: double-D, head at one end, split barbs at the other, both sunk in pill recesses in the noses. Pin turns with the noses' frame, runs in the barrel.
- Even hinges = sun round (frames 0,2,4 #ffd66b + fillers 1,3,5 #e0a021), odd = sea round (#4a78a8), pins #b5653a.
- Four rounds told apart by colour and texture (sun dish, sea dish/dots, sun rays, sea waves).
- Prints ridge down, faces lean 30 deg, no supports. Pin flat.
## Superseded
- project/half.part (mid-plane split with keys, 24 parts) by the first designer: dropped.
## Status
(see end)
