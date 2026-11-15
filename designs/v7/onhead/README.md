# Neuryo v7 on a realistic head

The SyntheticEyes bust page (https://github.com/aryankalra404/syntheticeyes-xr, copied here with its
assets and the vendored three.js 0.185.1) with the v7 headset on the head. Everything the bust
page does is kept: it looks at you, the mouse walks you round it (scroll to come closer), *Follow:
You (camera)* tracks your face, *View* has the face, both eyes and an eye close-up, and START XR
opens it in a headset browser. Added: the **Headset** On/Off control, `?headset=0`, and a link
back to the v7 model.

Files added to the copy: `neuryo-v7-onhead.glb` (built by `tools/onhead/fit.py`) and
`js/headset.js`; `js/app.js` loads it and hangs it on the head bone, and widens the key light's
shadow to cover the back of the head.

## Credits

- Head: Google GNM Head v3 (Apache-2.0).
- Skin colour of `tex_09` and the skin micro-relief: "Infinite, 3D Head Scan by Lee Perry-Smith",
  based on a work at www.triplegangers.com, licensed under
  [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).
- Rendering: [three.js](https://threejs.org) (MIT).
- Face detection for *Follow: You*: MediaPipe BlazeFace short-range model and tasks-vision 1.1.1
  (Apache-2.0), loaded from jsDelivr.
- Iris, rig, lid shapes, gaze model and the bust page: SyntheticEyes.
