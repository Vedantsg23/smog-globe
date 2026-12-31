/** Soot and dust in the liquid. A small simulation: a swirl that dies down,
 *  eddies while the globe is stirred, and slow settling. */
export class Flakes {
  readonly n: number;
  readonly pos: Float32Array; // x, y, z, seed
  private vel: Float32Array;
  private t = 0;

  constructor(n: number) {
    this.n = n;
    this.pos = new Float32Array(n * 4);
    this.vel = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      const a = Math.random() * 6.283, u = Math.random() * 2 - 1, r = 0.93 * Math.cbrt(Math.random());
      const s = Math.sqrt(1 - u * u);
      this.pos[i * 4] = r * s * Math.cos(a);
      this.pos[i * 4 + 1] = Math.max(-0.42, r * u);
      this.pos[i * 4 + 2] = r * s * Math.sin(a);
      this.pos[i * 4 + 3] = (i + 0.5) / n;
    }
  }

  step(dt: number, swirl: number, stir: number, kickX: number, kickY: number) {
    const { pos, vel, n } = this;
    const t = (this.t += dt);
    const follow = 1 - Math.exp(-dt * 3.2), calm = 0.028 + stir * 0.5;
    for (let i = 0; i < n; i++) {
      const p = i * 4, q = i * 3;
      const x = pos[p], y = pos[p + 1], z = pos[p + 2], seed = pos[p + 3];
      const r = Math.hypot(x, z);
      const heavy = (seed * 13.7) % 1;
      const ph = seed * 50;
      const fall = 0.016 + 0.085 * heavy * (1 - 0.6 * Math.min(1, stir));
      // the water spins; it rises at the wall, turns inwards at the top and sinks in the middle.
      // (the swirl term cancels the outward drift that comes from flakes lagging behind the water)
      const up = stir * 0.95 * (2.2 * r * r - 1.0) * Math.max(0, 0.62 - y), inward = -stir * 0.4 * Math.max(y, -0.15) - (swirl * swirl) / 3.2;
      const tx = -z * swirl + x * inward + kickX * (0.4 + y) + calm * (Math.sin(y * 4.3 + t * 0.9 + ph) + 0.6 * Math.sin(z * 7.1 - t * 1.3 + ph * 2));
      const tz = x * swirl + z * inward + calm * (Math.sin(x * 4.7 - t * 1.1 + ph) + 0.6 * Math.sin(y * 6.3 + t * 1.2 + ph * 3));
      const ty = up + kickY + calm * 0.8 * Math.sin(x * 3.9 + z * 3.1 + t * 0.7 + ph) - fall;
      vel[q] += (tx - vel[q]) * follow;
      vel[q + 1] += (ty - vel[q + 1]) * follow;
      vel[q + 2] += (tz - vel[q + 2]) * follow;
      let nx = x + vel[q] * dt, ny = y + vel[q + 1] * dt, nz = z + vel[q + 2] * dt;
      if (ny < -0.425) {
        ny = -0.425;
        vel[q + 1] = stir > 0.08 && Math.random() < stir * 0.25 ? 0.5 * stir + 0.1 : 0;
        const drag = Math.exp(-dt * 5);
        vel[q] *= drag;
        vel[q + 2] *= drag;
        // the finest dust never stays down
        if (heavy < 0.45 && Math.random() < dt * 0.25) vel[q + 1] = 0.05 + Math.random() * 0.12;
      }
      const d = Math.hypot(nx, ny, nz);
      if (d > 0.955) {
        const k = 0.955 / d;
        nx *= k; ny *= k; nz *= k;
        const out = (vel[q] * nx + vel[q + 1] * ny + vel[q + 2] * nz) / (0.955 * 0.955);
        if (out > 0) { vel[q] -= out * nx; vel[q + 1] -= out * ny; vel[q + 2] -= out * nz; }
      }
      pos[p] = nx; pos[p + 1] = ny; pos[p + 2] = nz;
    }
  }
}
