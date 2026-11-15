# Fitting v7 onto the realistic head

Builds `designs/v7/onhead/neuryo-v7-onhead.glb`: the v7 try-on model (`designs/v7/neuryo-v7.glb`,
made on the shared 540 mm mannequin) refitted to the SyntheticEyes head
(`designs/v7/onhead/assets/head.glb`, GNM head v3), in that head's glTF frame, millimetres.

Needs Python with `numpy`, `scipy`, `trimesh` and `rtree`. From this folder:

```
python3 align.py scale      # similarity fit of the mannequin skull to the head -> align_s.json
python3 fit.py              # writes ../../designs/v7/onhead/neuryo-v7-onhead.glb
python3 check.py ../../designs/v7/onhead/neuryo-v7-onhead.glb   # parts that now go into the skin
```

How it fits:

1. **Correspondence.** A thin-plate spline from the mannequin to the head through the eye centres,
   nasion, the forehead sites (Fpz, Fp1/2, AFz, AF7/8, F7/8) and under-eye EOG sites (placed at the
   same offset from the eyes, scaled by the eye spacing), the ears (pinna centre, top, earlobe), and
   the skull surface (top, sides, back) from the similarity fit. The head is about 8 % larger than the
   mannequin, wider and lower above the eyes, so a plain scale would put the forehead strip on the brows.
2. **Flexible parts** (head ring, midline band, linings, forehead strip, nape section, leads): each
   vertex keeps its height above the skin. Its foot point on the mannequin's skull (ears filled) goes
   through the spline onto the head's skin (pinnae left out), and the vertex goes back out along the
   new normal by the same height. Near a rigid part they blend into that part's move, so lead ends
   and the ring in the pod tunnels stay attached.
3. **Rigid parts** (side pods, anchor, Fz/Pz carriages and pods, mastoid and EOG electrodes, cam lock,
   dial, small fittings): one rotation and translation each, the best fit to that same map, then
   pushed out if they would sit closer to the skin than they did on the mannequin. The earlobe clip
   is moved from the mannequin's earlobe frame to the head's.

`check.py` lists meshes with vertices more than 0.5 mm inside the skin that were not inside on the
mannequin; on the current fit only the earlobe clip shows, whose jaws close round the lobe there too.
