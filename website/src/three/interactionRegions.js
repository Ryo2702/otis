import { Group, Mesh, MeshBasicMaterial, Quaternion, SphereGeometry, Vector3 } from 'three';

// Coordinates are measured in the exported model's Y-up space. Volumes only receive rays.
export const REGIONS = [
  { id: 'mouth', part: 'body', bone: 'HEAD', center: [0, 1.58, 2.58], size: [.55, .19, .20], action: 'OTIS_TONGUE_OUT' },
  { id: 'eye-left', part: 'OTIS_Eye_L', bone: 'EYE_L', center: [-.566, 2.175, 2.48], size: [.24, .25, .17], action: 'OTIS_BLINK' },
  { id: 'eye-right', part: 'OTIS_Eye_R', bone: 'EYE_R', center: [.499, 2.176, 2.48], size: [.24, .25, .17], action: 'OTIS_BLINK' },
  { id: 'forehead', part: 'body', bone: 'HEAD', center: [0, 2.76, 2.04], size: [.78, .24, .22], action: 'OTIS_RAGE' },
  { id: 'belly', part: 'body', bone: 'BODY', center: [0, .82, 2.18], size: [.79, .39, .25], action: 'OTIS_BODY_JIGGLE' },
  { id: 'foot-left', part: 'body', bone: 'ROOT', center: [-1.53, .23, 2.10], size: [.43, .25, .42], action: 'OTIS_SMALL_BOUNCE' },
  { id: 'foot-right', part: 'body', bone: 'ROOT', center: [1.50, .23, 2.10], size: [.43, .25, .42], action: 'OTIS_SMALL_BOUNCE' },
  { id: 'tail', part: 'body', bone: 'TAIL_TIP', center: [0, 2.10, -2.62], size: [.38, .46, .39], normal: [0, 0, -1], action: 'OTIS_TAIL_WIGGLE' },
];

export function createInteractionRegions(scene) {
  scene.updateMatrixWorld(true);
  const meshes = [];
  scene.traverse(object => { if (object.isSkinnedMesh) meshes.push(object); });
  const body = meshes.reduce((largest, mesh) => !largest || mesh.geometry.attributes.position.count > largest.geometry.attributes.position.count ? mesh : largest, null);
  const group = new Group(); group.name = 'OTIS_interaction_regions';
  const geometry = new SphereGeometry(1, 20, 12);
  const material = new MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false, colorWrite: false });
  const point = new Vector3();
  const anchors = REGIONS.map(region => {
    const source = region.part === 'body' ? body : meshes.find(mesh => mesh.name.includes(region.part));
    const bone = scene.getObjectByName(region.bone);
    if (!source || !bone) throw new Error(`Missing mesh or bone for GLOM ${region.id} interaction.`);
    const desired = new Vector3(...region.center);
    const local = source.worldToLocal(desired.clone());
    const positions = source.geometry.attributes.position;
    let index = 0, nearest = Infinity;
    for (let i = 0; i < positions.count; i++) {
      const distance = point.fromBufferAttribute(positions, i).distanceToSquared(local);
      if (distance < nearest) { nearest = distance; index = i; }
    }
    source.getVertexPosition(index, point); source.localToWorld(point);
    const offset = desired.clone().sub(point);
    const restRotationInverse = bone.getWorldQuaternion(new Quaternion()).invert();
    const proxy = new Mesh(geometry, material);
    proxy.name = region.id;
    proxy.scale.set(...region.size);
    proxy.userData.action = region.action;
    const outward = new Vector3(...(region.normal || [0, 0, 1]));
    const normal = outward.clone();
    const originalRaycast = proxy.raycast;
    proxy.raycast = function(raycaster, intersections) {
      // A face hotspot must never be clickable through the back of the character.
      if (raycaster.ray.direction.dot(normal) >= -.08) return;
      originalRaycast.call(this, raycaster, intersections);
    };
    group.add(proxy);
    return { region, source, bone, index, offset, restRotationInverse, proxy, outward, normal };
  });
  function update() {
    scene.updateMatrixWorld(true);
    for (const anchor of anchors) {
      const { source, index, bone, restRotationInverse, proxy, offset, normal, outward } = anchor;
      bone.getWorldQuaternion(proxy.quaternion).multiply(restRotationInverse);
      source.getVertexPosition(index, proxy.position); source.localToWorld(proxy.position);
      proxy.position.add(point.copy(offset).applyQuaternion(proxy.quaternion));
      normal.copy(outward).applyQuaternion(proxy.quaternion);
    }
    group.updateMatrixWorld(true);
  }
  update();
  return { group, anchors, update, dispose() { geometry.dispose(); material.dispose(); group.clear(); } };
}
