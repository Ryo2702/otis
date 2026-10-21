import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { GLTFLoader, MeshoptDecoder } from 'three-stdlib';
// Node has no canvas. Validate the real embedded PNG header here; GPU rendering is browser QA.
globalThis.self = globalThis;
globalThis.createImageBitmap = async blob => {
  const png = Buffer.from(await blob.arrayBuffer());
  assert.equal(png.toString('hex', 0, 8), '89504e470d0a1a0a');
  return { width: png.readUInt32BE(16), height: png.readUInt32BE(20), close() {} };
};
globalThis.ProgressEvent = class { constructor(type, values) { this.type = type; Object.assign(this, values); } };
const nativeFetch = globalThis.fetch;
globalThis.fetch = async (resource, options) => {
  const url = typeof resource === 'string' ? resource : resource.url;
  if (url.startsWith('file:')) return new Response(await readFile(new URL(url)));
  return nativeFetch(resource, options);
};

export async function loadModel() {
  const file = new URL('../public/models/OTIS_actions.glb', import.meta.url);
  const data = await readFile(file);
  const loader = new GLTFLoader().setMeshoptDecoder(typeof MeshoptDecoder === 'function' ? MeshoptDecoder() : MeshoptDecoder);
  return loader.parseAsync(data.buffer.slice(data.byteOffset, data.byteOffset + data.byteLength), new URL('./', file).href);
}
