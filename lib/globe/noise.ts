import * as THREE from "three";

/** A small block of soft, seamless noise. The smog is carved out of it. */
export function makeNoise(size = 48): THREE.Data3DTexture {
  let seed = 7;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
  const lattices = [4, 8, 16].map((n) => ({ n, g: Float32Array.from({ length: n ** 3 }, rnd) }));
  const smooth = (t: number) => t * t * t * (t * (t * 6 - 15) + 10);
  const data = new Uint8Array(size ** 3);
  const value = (l: { n: number; g: Float32Array }, x: number, y: number, z: number) => {
    const { n, g } = l;
    const xi = Math.floor(x), yi = Math.floor(y), zi = Math.floor(z);
    const u = smooth(x - xi), v = smooth(y - yi), w = smooth(z - zi);
    const at = (a: number, b: number, c: number) => g[((zi + c) % n) * n * n + ((yi + b) % n) * n + ((xi + a) % n)];
    const mix = (a: number, b: number, t: number) => a + (b - a) * t;
    return mix(
      mix(mix(at(0, 0, 0), at(1, 0, 0), u), mix(at(0, 1, 0), at(1, 1, 0), u), v),
      mix(mix(at(0, 0, 1), at(1, 0, 1), u), mix(at(0, 1, 1), at(1, 1, 1), u), v),
      w,
    );
  };
  let i = 0;
  for (let z = 0; z < size; z++)
    for (let y = 0; y < size; y++)
      for (let x = 0; x < size; x++) {
        let sum = 0, amp = 0.55;
        for (const l of lattices) {
          sum += amp * value(l, (x / size) * l.n, (y / size) * l.n, (z / size) * l.n);
          amp *= 0.5;
        }
        data[i++] = Math.round(255 * Math.min(1, Math.max(0, (sum / 0.9625 - 0.5) * 1.55 + 0.5)));
      }
  const t = new THREE.Data3DTexture(data, size, size, size);
  t.format = THREE.RedFormat;
  t.type = THREE.UnsignedByteType;
  t.minFilter = t.magFilter = THREE.LinearFilter;
  t.wrapS = t.wrapT = t.wrapR = THREE.RepeatWrapping;
  t.unpackAlignment = 1;
  t.needsUpdate = true;
  return t;
}
