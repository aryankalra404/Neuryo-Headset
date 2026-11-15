// The Neuryo v7 headset on the SyntheticEyes head.
//
// neuryo-v7-onhead.glb is the v7 try-on model (designs/v7/neuryo-v7.glb, built on the shared
// 540 mm mannequin) refitted to this head by tools/fit_onhead.py: millimetres, in the head's own
// glTF frame (the bind pose of head.glb), so it needs only a scale of 0.001 to sit on the skin.
// It is parented to the head bone with that bone's inverse bind matrix, so it turns, nods and
// sways with the head exactly as the scalp does (the scalp is skinned to the head bone).

import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

export function loadHeadset(url) {
  return new GLTFLoader().loadAsync(url).then((g) => g.scene);
}

/**
 * Hang the headset on the head bone. `skin` is the head's skinned mesh, `head` its head bone;
 * call before the rig poses anything (or at any time: the bind data does not change).
 * `envBoost` lifts the headset's reflections: the page keeps the scene's environment at 0.1 so
 * the skin is lit mostly by the key light, and plastic needs more of it to read as plastic.
 */
export function attachHeadset(model, { skin, head, envBoost = 4 }) {
  const sk = skin.skeleton;
  const i = sk.bones.indexOf(head);
  if (i < 0) throw new Error('head bone not in the skeleton');
  const group = new THREE.Group();
  group.name = 'neuryo-v7';
  group.matrixAutoUpdate = false;
  // skinned vertex (head weight 1): boneWorld * boneInverse * bindMatrix * v; the headset is in the
  // same frame as v, in mm
  group.matrix.copy(sk.boneInverses[i]).multiply(skin.bindMatrix)
    .multiply(new THREE.Matrix4().makeScale(0.001, 0.001, 0.001));
  group.add(model);
  model.traverse((o) => {
    if (!o.isMesh) return;
    const m = o.material;
    const unlit = m.isMeshBasicMaterial;                    // labels and print marks
    o.castShadow = !unlit && !m.transparent;
    o.receiveShadow = !unlit;
    if ('envMapIntensity' in m) m.envMapIntensity = (m.envMapIntensity ?? 1) * envBoost;
  });
  head.add(group);
  return group;
}
