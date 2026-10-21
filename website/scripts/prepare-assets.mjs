import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';
import { readFile, writeFile, stat } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import assert from 'node:assert/strict';

await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready]);
const input = new URL('../../output/OTIS_actions.glb', import.meta.url);
const output = new URL('file:///tmp/OTIS_actions-web.glb');
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({
  'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder,
});
const document = await io.read(input.pathname);
const hash = value => createHash('sha256').update(value).digest('hex');
function snapshot(doc) {
  const digest = accessor => {
    if (!accessor) return null;
    const array = accessor.getArray();
    const canonical = new Float64Array(array.length);
    for (let i = 0; i < array.length; i++) canonical[i] = array[i] || 0;
    return hash(new Uint8Array(canonical.buffer));
  };
  const indices = accessor => {
    const a = accessor.getArray(), triangles = new Uint32Array(a.length);
    // Meshopt may rotate triangle indices cyclically; winding and topology stay identical.
    for (let i = 0; i < a.length; i += 3) {
      const start = a[i] <= a[i+1] && a[i] <= a[i+2] ? 0 : a[i+1] <= a[i+2] ? 1 : 2;
      for (let j = 0; j < 3; j++) triangles[i+j] = a[i+(start+j)%3];
    }
    return hash(new Uint8Array(triangles.buffer));
  };
  const attributes = primitive => Object.fromEntries(primitive.listSemantics().map(key => [key, digest(primitive.getAttribute(key))]));
  return {
    meshes: doc.getRoot().listMeshes().map(mesh => ({name: mesh.getName(), primitives: mesh.listPrimitives().map(p => ({ attributes: attributes(p), indices: indices(p.getIndices()), targets: p.listTargets().map(attributes) }))})),
    animations: doc.getRoot().listAnimations().map(clip => ({name: clip.getName(), channels: clip.listChannels().map(channel => ({node: channel.getTargetNode().getName(), path: channel.getTargetPath(), input: digest(channel.getSampler().getInput()), output: digest(channel.getSampler().getOutput()), interpolation: channel.getSampler().getInterpolation()}))})),
    nodes: doc.getRoot().listNodes().map(node => ({ name: node.getName(), translation: node.getTranslation(), rotation: node.getRotation(), scale: node.getScale(), weights: node.getWeights() })),
    skins: doc.getRoot().listSkins().map(skin => ({joints: skin.listJoints().map(joint => joint.getName()), matrices: digest(skin.getInverseBindMatrices())})),
  };
}
const original = snapshot(document);
const textures = document.getRoot().listTextures().map(texture => hash(texture.getImage()));
const clips = document.getRoot().listAnimations().map(clip => clip.getName()).sort();
for (const accessor of document.getRoot().listAccessors()) accessor.setSparse(false);
// Deliberately omit quantization, simplification and filtering: keep the original precision.
document.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
await io.write(output.pathname, document);
const decoded = await io.read(output.pathname);
const result = snapshot(decoded);
assert.deepEqual(result, original, 'Compression must preserve all mesh, morph, rig and animation values');
assert.deepEqual(decoded.getRoot().listTextures().map(texture => hash(texture.getImage())), textures);
assert.deepEqual(decoded.getRoot().listAnimations().map(clip => clip.getName()).sort(), clips);
const report = { source: '../output/OTIS_actions.glb', sourceSha256: hash(await readFile(input)), originalBytes: (await stat(input)).size, webBytes: (await stat(output)).size, meshesVerified: result.meshes.length, exactDataPreserved: true, clips };
console.log(report);

// Keep each static asset below common CDN limits without reducing model quality.
const packed = await readFile(output);
const jsonLength = packed.readUInt32LE(12);
const gltf = JSON.parse(packed.subarray(20, 20 + jsonLength).toString());
const binary = packed.subarray(28 + jsonLength);
const references = gltf.bufferViews.flatMap(view => {
  const entries = view.buffer === 0 ? [view] : [];
  const compressed = view.extensions?.EXT_meshopt_compression;
  if (compressed?.buffer === 0) entries.push(compressed);
  return entries;
}).sort((a, b) => a.byteOffset - b.byteOffset);
const chunks = [{ buffers: [], bytes: 0, index: 0 }];
const externalStart = gltf.buffers.length;
for (const reference of references) {
  let chunk = chunks.at(-1);
  assert.ok(reference.byteLength < 20 * 1024 * 1024, 'Unexpected oversized buffer view');
  if (chunk.bytes + reference.byteLength > 20 * 1024 * 1024) {
    chunk = { buffers: [], bytes: 0, index: externalStart + chunks.length - 1 };
    chunks.push(chunk);
  }
  const data = binary.subarray(reference.byteOffset || 0, (reference.byteOffset || 0) + reference.byteLength);
  reference.byteOffset = chunk.bytes;
  reference.buffer = chunk.index;
  chunk.buffers.push(data);
  chunk.bytes += data.length;
  const padding = (4 - chunk.bytes % 4) % 4;
  if (padding) { chunk.buffers.push(Buffer.alloc(padding)); chunk.bytes += padding; }
}
gltf.buffers[0].byteLength = chunks[0].bytes;
for (let i = 1; i < chunks.length; i++) {
  const name = `OTIS_actions-${i}.bin`;
  gltf.buffers.push({ byteLength: chunks[i].bytes, uri: name });
  await writeFile(new URL(`../public/models/${name}`, import.meta.url), Buffer.concat(chunks[i].buffers));
}
const json = Buffer.from(JSON.stringify(gltf));
const paddedJSON = Buffer.concat([json, Buffer.alloc((4 - json.length % 4) % 4, 0x20)]);
const header = Buffer.alloc(20);
header.writeUInt32LE(0x46546c67, 0); header.writeUInt32LE(2, 4);
header.writeUInt32LE(28 + paddedJSON.length + chunks[0].bytes, 8);
header.writeUInt32LE(paddedJSON.length, 12); header.writeUInt32LE(0x4e4f534a, 16);
const binHeader = Buffer.alloc(8);
binHeader.writeUInt32LE(chunks[0].bytes, 0); binHeader.writeUInt32LE(0x004e4942, 4);
const webGLB = new URL('../public/models/OTIS_actions.glb', import.meta.url);
await writeFile(webGLB, Buffer.concat([header, paddedJSON, binHeader, ...chunks[0].buffers]));
assert.deepEqual(snapshot(await io.read(webGLB.pathname)), original, 'Split-buffer model must decode identically');
report.files = ['OTIS_actions.glb', ...chunks.slice(1).map((_, i) => `OTIS_actions-${i+1}.bin`)];
await writeFile(new URL('../public/models/model-manifest.json', import.meta.url), JSON.stringify(report, null, 2) + '\n');
console.log('Verified deployable assets:', report.files);
