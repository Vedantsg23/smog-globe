import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import { Flakes } from "./flakes";
import { makeNoise } from "./noise";
import * as S from "./shaders";

export type Look = {
  /** how thick the smog is, 0 (clear) to about 3 */
  smog: number;
  /** share of the flakes that are visible, 0 to 1 */
  flakes: number;
  /** colour of the air, as #rrggbb; the page behind the globe has the same colour */
  air: string;
};
export type Frame = { x: number; y: number; w: number; h: number };

const EYE = new THREE.Vector3(0, 1.32, 6.7);
const AIM = new THREE.Vector3(0, -0.1, 0);
const SUN = new THREE.Vector3(-0.62, 0.72, 0.60).normalize();
const ENV_TURN = 0.18;
const NEAR = 4.2, FAR = 9.2;
const EXTENT_W = 2.5, EXTENT_H = 2.62; // the globe and its base, with a little room, in globe units

const ease = (a: number, b: number, dt: number, rate: number) => a + (b - a) * (1 - Math.exp(-dt * rate));

/** the tone curve run backwards, so a chosen page colour survives it unchanged */
function untone(c: THREE.Color): THREE.Color {
  const k = 0.62, f = (v: number) => (v <= k ? v : k - (1 - k) * Math.log(Math.max(1e-3, 1 - (v - k) / (1 - k))));
  return new THREE.Color(f(c.r), f(c.g), f(c.b));
}

async function loadRoom(url: string): Promise<THREE.DataTexture> {
  const im = await new THREE.ImageLoader().loadAsync(url);
  const cv = document.createElement("canvas");
  cv.width = im.width; cv.height = im.height;
  const cx = cv.getContext("2d", { willReadFrequently: true })!;
  cx.drawImage(im, 0, 0);
  const src = cx.getImageData(0, 0, im.width, im.height).data;
  // the picture stores brightness on a log scale, so its window can be 40 times brighter than its walls
  const lut = Float32Array.from({ length: 256 }, (_, i) => (2 ** ((i / 255) * Math.log2(1 + 40 * 12)) - 1) / 12);
  const out = new Uint16Array(im.width * im.height * 4);
  for (let y = 0; y < im.height; y++)
    for (let x = 0; x < im.width; x++) {
      const a = (y * im.width + x) * 4, b = ((im.height - 1 - y) * im.width + x) * 4;
      for (let c = 0; c < 3; c++) out[b + c] = THREE.DataUtils.toHalfFloat(lut[src[a + c]]);
      out[b + 3] = 15360;
    }
  const t = new THREE.DataTexture(out, im.width, im.height, THREE.RGBAFormat, THREE.HalfFloatType);
  t.mapping = THREE.EquirectangularReflectionMapping;
  t.wrapS = THREE.RepeatWrapping;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.magFilter = THREE.LinearFilter;
  t.generateMipmaps = true;
  t.needsUpdate = true;
  return t;
}

/** A turned profile with the wood picture wrapped around it by length, not by point count. */
function turned(profile: [number, number][], seg = 144): THREE.BufferGeometry {
  const pts = profile.map(([r, y]) => new THREE.Vector2(r, y));
  const g = new THREE.LatheGeometry(pts, seg);
  const len = [0];
  for (let i = 1; i < pts.length; i++) len.push(len[i - 1] + pts[i].distanceTo(pts[i - 1]));
  const uv = g.attributes.uv as THREE.BufferAttribute;
  for (let i = 0; i < uv.count; i++) uv.setY(i, len[i % pts.length] / len[len.length - 1]);
  return g;
}

export class GlobeEngine {
  private renderer: THREE.WebGLRenderer;
  private scene = new THREE.Scene();
  private inside = new THREE.Scene();
  private camera = new THREE.PerspectiveCamera(20, 1, 0.5, 40);
  private eye = new THREE.PerspectiveCamera(20, 1, NEAR, FAR);
  private sunCam = new THREE.OrthographicCamera(-1.05, 1.05, 1.05, -1.05, 0.5, 4);
  private rig = new THREE.Group();
  private turntable = new THREE.Group();
  private rt: THREE.WebGLRenderTarget;
  private sunRT: THREE.WebGLRenderTarget;
  private cityMat: THREE.ShaderMaterial;
  private depthMat: THREE.ShaderMaterial;
  private ballMat: THREE.ShaderMaterial;
  private flakeMat: THREE.ShaderMaterial;
  private shadowMat: THREE.ShaderMaterial;
  private flakes: Flakes;
  private flakeAttr: THREE.InstancedBufferAttribute;
  private signMat: THREE.MeshPhysicalMaterial;
  private key: THREE.DirectionalLight;
  private loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  private models = new Map<string, Promise<THREE.Mesh>>();
  private city: THREE.Mesh | null = null;
  private wanted = 0;

  private look = { smog: 0.4, flakes: 0.2, air: new THREE.Color("#b9cfdb") };
  private goal = { smog: 0.4, flakes: 0.2, air: new THREE.Color("#b9cfdb") };
  private veil = 1;
  private veilGoal = 1;
  private whenFull: (() => void) | null = null;
  private yaw = -0.35;
  private spin = 0;
  private swirl = 0;
  private swirlAngle = 0;
  private stir = 0.15;
  private bob = { x: 0, y: 0, r: 0, vx: 0, vy: 0, vr: 0 };
  private dragging: { id: number; x: number; t: number; v: number } | null = null;
  private lastTouch = 0;
  private time = 0;
  private frame = 0;
  private size = { w: 0, h: 0, dpr: 0 };
  private box: Frame = { x: 0, y: 0, w: 1, h: 1 };
  private raf = 0;
  private prev = 0;
  private running = false;
  private pace = { n: -30, sum: 0, last: 0, done: false };
  private quality = 1;
  private dead = false;
  private broken = false;
  readonly ready: Promise<void>;

  constructor(private canvas: HTMLCanvasElement, private opts: { still?: boolean; maxDpr?: number; steps?: number } = {}) {
    const r = (this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: "high-performance" }));
    r.debug.onShaderError = () => { this.broken = true; };
    r.setClearColor(0x000000, 0);
    r.autoClear = false;
    r.outputColorSpace = THREE.SRGBColorSpace;
    // give three.js materials the same highlight roll-off as the ball
    THREE.ShaderChunk.tonemapping_pars_fragment = THREE.ShaderChunk.tonemapping_pars_fragment.replace(
      "vec3 CustomToneMapping( vec3 color ) { return color; }",
      "vec3 CustomToneMapping( vec3 c ) { const float k = 0.62; c *= toneMappingExposure; vec3 o = 1.0 - exp(-(max(c, k) - k) / (1.0 - k)); return mix(c, k + (1.0 - k) * o, step(k, c)); }",
    );
    r.toneMapping = THREE.CustomToneMapping;

    this.rt = new THREE.WebGLRenderTarget(16, 16, { type: THREE.HalfFloatType, samples: 4, depthTexture: new THREE.DepthTexture(16, 16) });
    this.sunRT = new THREE.WebGLRenderTarget(1024, 1024, { depthTexture: new THREE.DepthTexture(1024, 1024) });
    for (const t of [this.sunRT.depthTexture!, this.rt.depthTexture!]) { t.minFilter = t.magFilter = THREE.NearestFilter; }
    this.sunRT.depthTexture!.type = THREE.UnsignedIntType;

    this.sunCam.position.copy(SUN).multiplyScalar(2.2);
    this.sunCam.lookAt(0, 0, 0);
    this.sunCam.updateMatrixWorld();
    const lightM = new THREE.Matrix4().multiplyMatrices(this.sunCam.projectionMatrix, this.sunCam.matrixWorldInverse);

    const shared = {
      uSun: { value: SUN },
      uSunC: { value: new THREE.Color(2.5, 2.25, 1.9) },
      tLight: { value: this.sunRT.depthTexture },
      tEnv: { value: null as THREE.Texture | null },
      uLightM: { value: lightM },
      uEnvTurn: { value: ENV_TURN },
      uTime: { value: 0 },
    };
    const glsl3 = { glslVersion: THREE.GLSL3 };
    this.cityMat = new THREE.ShaderMaterial({
      ...glsl3, vertexShader: S.CITY_VERT, fragmentShader: S.CITY_FRAG, side: THREE.DoubleSide,
      uniforms: { ...shared, uSky: { value: new THREE.Color(0.6, 0.68, 0.8) }, uGround: { value: new THREE.Color(0.25, 0.21, 0.17) }, uLamp: { value: 0 } },
    });
    this.depthMat = new THREE.ShaderMaterial({ ...glsl3, vertexShader: S.DEPTH_VERT, fragmentShader: S.DEPTH_FRAG, side: THREE.DoubleSide });
    const view = {
      uEye: { value: new THREE.Vector3() }, uF: { value: new THREE.Vector3() }, uR: { value: new THREE.Vector3() }, uU: { value: new THREE.Vector3() },
      uTan: { value: 0.15 }, uNF: { value: new THREE.Vector2(NEAR, FAR) }, tDepth: { value: this.rt.depthTexture },
      uSig: { value: 0.4 }, uVeil: { value: 1 }, uAir: { value: new THREE.Color() },
    };
    this.ballMat = new THREE.ShaderMaterial({
      ...glsl3, vertexShader: S.BALL_VERT, fragmentShader: S.BALL_FRAG, defines: { STEPS: opts.steps ?? 22 },
      uniforms: {
        ...shared, ...view, tCity: { value: this.rt.texture }, tNoise: { value: makeNoise() },
        uBack: { value: new THREE.Color() }, uSwirl: { value: new THREE.Vector2(1, 0) }, uStir: { value: 0 }, uFrame: { value: 0 },
      },
    });
    const premultiplied = {
      transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation,
      blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor,
    } as const;

    // the ball
    const ball = new THREE.Mesh(new THREE.SphereGeometry(1.035, 128, 96), this.ballMat);
    ball.renderOrder = 2;
    this.rig.add(ball);

    // the flakes
    const n = opts.still ? 700 : 1500;
    this.flakes = new Flakes(n);
    const quad = new THREE.InstancedBufferGeometry();
    quad.setAttribute("position", new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3));
    quad.setIndex([0, 1, 2, 0, 2, 3]);
    this.flakeAttr = new THREE.InstancedBufferAttribute(this.flakes.pos, 4).setUsage(THREE.DynamicDrawUsage) as THREE.InstancedBufferAttribute;
    quad.setAttribute("aPos", this.flakeAttr);
    quad.instanceCount = n;
    this.flakeMat = new THREE.ShaderMaterial({
      ...glsl3, ...premultiplied, vertexShader: S.FLAKE_VERT, fragmentShader: S.FLAKE_FRAG, depthTest: false,
      uniforms: { ...view, uSun: shared.uSun, uTime: shared.uTime, uCount: { value: 0.3 }, uSize: { value: 1 } },
    });
    const dust = new THREE.Mesh(quad, this.flakeMat);
    dust.frustumCulled = false;
    dust.renderOrder = 3;
    this.rig.add(dust);

    // the base: turned wood, a brass collar and the station board
    const wood = new THREE.MeshPhysicalMaterial({ roughness: 0.42, clearcoat: 0.4, clearcoatRoughness: 0.26, envMapIntensity: 0.4 });
    const base = new THREE.Mesh(turned([[1.045, -1.05], [1.068, -1.035], [1.072, -0.995], [1.05, -0.96], [1.0, -0.93], [0.945, -0.875], [0.915, -0.8], [0.915, -0.735], [0.94, -0.695], [0.958, -0.65], [0.945, -0.61], [0.905, -0.585], [0.8, -0.585]]), wood);
    const brass = new THREE.MeshPhysicalMaterial({ color: "#d8a64c", metalness: 1, roughness: 0.2, envMapIntensity: 0.9 });
    const collar = new THREE.Mesh(turned([[0.88, -0.585], [0.9, -0.572], [0.905, -0.548], [0.892, -0.528], [0.862, -0.525], [0.835, -0.545], [0.8, -0.6]]), brass);
    base.renderOrder = collar.renderOrder = 1;
    this.signMat = new THREE.MeshPhysicalMaterial({ roughness: 0.4, clearcoat: 0.45, clearcoatRoughness: 0.14, envMapIntensity: 0.75, transparent: true, opacity: 0 });
    const W = 1.02, H = 0.2805, k = 24, v: number[] = [], uvs: number[] = [], idx: number[] = [];
    for (let j = 0; j < 2; j++)
      for (let i = 0; i <= k; i++) {
        const a = i / k - 0.5;
        v.push(Math.sin(a) * 1.045, -0.79 - H / 2 + j * H, Math.cos(a) * 1.045 - 0.02 + (1 - j) * 0.035);
        uvs.push(i / k, j);
      }
    for (let i = 0; i < k; i++) idx.push(i, i + 1, i + k + 2, i, i + k + 2, i + k + 1);
    const plate = new THREE.BufferGeometry();
    plate.setAttribute("position", new THREE.Float32BufferAttribute(v, 3));
    plate.setAttribute("uv", new THREE.Float32BufferAttribute(uvs, 2));
    plate.setIndex(idx);
    plate.computeVertexNormals();
    const sign = new THREE.Mesh(plate, this.signMat);
    sign.renderOrder = 4;
    this.rig.add(base, collar, sign);
    this.key = new THREE.DirectionalLight("#fff0da", 2.6);
    this.key.position.copy(SUN).multiplyScalar(5);
    this.scene.add(this.key, this.key.target, new THREE.HemisphereLight("#dfe8f2", "#7a6a58", 0.9));

    // the table
    this.shadowMat = new THREE.ShaderMaterial({ ...glsl3, ...premultiplied, vertexShader: S.SHADOW_VERT, fragmentShader: S.SHADOW_FRAG, uniforms: { tShadow: { value: null }, uDark: { value: 0.8 } } });
    const table = new THREE.Mesh(new THREE.PlaneGeometry(7, 7).rotateX(-Math.PI / 2), this.shadowMat);
    table.position.y = -1.05;
    table.renderOrder = 0;
    this.scene.add(table, this.rig);
    this.inside.add(this.turntable);
    this.camera.position.copy(EYE);
    this.camera.lookAt(AIM);
    this.camera.updateMatrixWorld();

    const tex = new THREE.TextureLoader();
    this.ready = Promise.all([loadRoom("/textures/room.webp"), tex.loadAsync("/textures/wood.webp"), tex.loadAsync("/textures/shadow.webp")]).then(([room, grain, shade]) => {
      if (this.dead) return;
      shared.tEnv.value = room;
      const pm = new THREE.PMREMGenerator(r);
      this.scene.environment = pm.fromEquirectangular(room).texture;
      this.scene.environmentRotation.y = -ENV_TURN * Math.PI * 2;
      pm.dispose();
      grain.colorSpace = THREE.SRGBColorSpace;
      grain.wrapS = THREE.RepeatWrapping;
      grain.anisotropy = 8;
      wood.map = grain;
      wood.needsUpdate = true;
      this.shadowMat.uniforms.tShadow.value = shade;
      this.kick();
    });

    canvas.addEventListener("pointerdown", this.onDown);
    canvas.addEventListener("pointermove", this.onMove);
    canvas.addEventListener("pointerup", this.onUp);
    canvas.addEventListener("pointercancel", this.onUp);
    canvas.addEventListener("webglcontextlost", (e) => { e.preventDefault(); this.stop(); });
    canvas.addEventListener("webglcontextrestored", () => this.start());
  }

  // ------------------------------------------------------------ what the page tells the globe

  /** Where the globe should sit, in CSS pixels inside the canvas. */
  setFrame(w: number, h: number, box: Frame) {
    this.box = box;
    this.size.w = w;
    this.size.h = h;
    this.layout();
    this.kick();
  }

  setLook(l: Look, now = false) {
    this.goal = { smog: l.smog, flakes: l.flakes, air: new THREE.Color(l.air) };
    if (now) this.look = { smog: l.smog, flakes: l.flakes, air: new THREE.Color(l.air) };
    this.kick();
  }

  /** Fill the globe with haze, change the city behind it, and let it clear. */
  async setCity(model: string, sign: HTMLCanvasElement) {
    const turn = ++this.wanted;
    const first = !this.city;
    this.veilGoal = 1;
    if (!first) this.shake(0.55);
    this.kick();
    const [mesh] = await Promise.all([this.load(model), this.ready]);
    // swap the city once the haze hides it
    if (this.running && this.veil < 0.94) await new Promise<void>((done) => { this.whenFull = done; });
    if (turn !== this.wanted || this.dead) return;
    if (this.city) this.turntable.remove(this.city);
    this.city = mesh;
    this.turntable.add(mesh);
    if (!this.dragging) { this.yaw = -0.35; this.spin = 0; }
    const t = new THREE.CanvasTexture(sign);
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 8;
    this.signMat.map?.dispose();
    this.signMat.map = t;
    this.signMat.opacity = 1;
    this.signMat.needsUpdate = true;
    this.veilGoal = 0;
    if (first) this.draw(); // the first picture shows whether this device can run the shaders
    if (this.broken) { this.stop(); throw new Error("this device can't draw the globe"); }
    this.kick();
  }

  preload(model: string) { void this.load(model); }

  shake(power = 1) {
    const s = Math.random() < 0.5 ? -1 : 1;
    this.stir = Math.min(1, this.stir + power);
    this.swirl += s * power * 2.1;
    if (!this.opts.still) {
      this.bob.vx += s * power * 2.4;
      this.bob.vy += power * 1.1;
      this.bob.vr += -s * power * 1.5;
    }
    this.lastTouch = this.time;
    this.kick();
  }

  /** Tilt or shake from the phone itself, in m/s². */
  push(ax: number, ay: number) {
    this.bob.vx += ax * 0.02;
    this.bob.vy += ay * 0.02;
    this.stir = Math.min(1, this.stir + 0.05);
    this.swirl += ax * 0.02;
    this.kick();
  }

  start() {
    if (this.running || this.dead) return;
    this.running = true;
    this.prev = performance.now();
    this.raf = requestAnimationFrame(this.tick);
  }
  stop() {
    this.running = false;
    cancelAnimationFrame(this.raf);
    this.raf = 0;
    this.whenFull?.();
    this.whenFull = null;
  }

  /** One square frame as a picture with nothing behind the globe, which stands in the given box. */
  snapshot(size: number, at: Frame = { x: size * 0.03, y: 0, w: size * 0.94, h: size * 0.965 }): HTMLCanvasElement {
    const keep = { ...this.size }, box = this.box;
    this.size = { w: size, h: size, dpr: 0 };
    this.box = at;
    this.layout(1);
    this.draw();
    const out = document.createElement("canvas");
    out.width = out.height = size;
    out.getContext("2d")!.drawImage(this.canvas, 0, 0);
    this.size = { ...keep, dpr: 0 };
    this.box = box;
    this.layout();
    this.draw();
    return out;
  }

  dispose() {
    this.dead = true;
    this.stop();
    const c = this.canvas;
    c.removeEventListener("pointerdown", this.onDown);
    c.removeEventListener("pointermove", this.onMove);
    c.removeEventListener("pointerup", this.onUp);
    c.removeEventListener("pointercancel", this.onUp);
    this.renderer.dispose();
  }

  // ------------------------------------------------------------ inside

  private load(model: string): Promise<THREE.Mesh> {
    let p = this.models.get(model);
    if (!p) {
      p = this.loader.loadAsync(`/models/${model}.glb`).then((g) => {
        let found: THREE.Mesh | null = null;
        g.scene.updateMatrixWorld(true);
        g.scene.traverse((o) => { if ((o as THREE.Mesh).isMesh) found = o as THREE.Mesh; });
        const src = found as unknown as THREE.Mesh;
        const geo = src.geometry;
        geo.setAttribute("aCol", geo.attributes.color);
        geo.setAttribute("aFlag", geo.attributes.uv);
        const m = new THREE.Mesh(geo, this.cityMat);
        m.applyMatrix4(src.matrixWorld);
        m.frustumCulled = false;
        return m;
      });
      p.catch(() => this.models.delete(model));
      this.models.set(model, p);
    }
    return p;
  }

  private layout(force?: number) {
    const { w, h } = this.size;
    if (!w || !h) return;
    const cap = this.opts.maxDpr ?? 2;
    const dpr = force ?? Math.min(window.devicePixelRatio || 1, cap) * this.quality;
    if (dpr !== this.size.dpr || this.canvas.width !== Math.floor(w * dpr) || this.canvas.height !== Math.floor(h * dpr)) {
      this.renderer.setPixelRatio(dpr);
      this.renderer.setSize(w, h, false);
      this.size.dpr = dpr;
    }
    const b = this.box, ppu = Math.min(b.w / EXTENT_W, b.h / EXTENT_H);
    const dist = EYE.distanceTo(AIM);
    this.camera.aspect = w / h;
    this.camera.fov = THREE.MathUtils.radToDeg(2 * Math.atan(h / ppu / 2 / dist));
    this.camera.setViewOffset(w, h, w / 2 - (b.x + b.w / 2), h / 2 - (b.y + b.h / 2), w, h);
    this.camera.updateProjectionMatrix();
    const px = Math.round(Math.min(1500, Math.max(320, 2.06 * ppu * dpr)) / 16) * 16;
    if (this.rt.width !== px) this.rt.setSize(px, px);
  }

  private kick() {
    if (!this.running && !this.dead && this.size.w) { if (!this.raf) this.raf = requestAnimationFrame(() => { this.raf = 0; if (!this.running) { this.advance(1 / 30); this.draw(); } }); }
  }

  private tick = (now: number) => {
    if (!this.running) return;
    this.raf = requestAnimationFrame(this.tick);
    const ms = now - this.prev;
    this.prev = now;
    this.advance(Math.min(0.05, ms / 1000));
    this.draw();
    this.keepUp(Math.min(ms, 100));
  };

  /** If the machine can't keep up, draw fewer pixels rather than fewer frames. If that doesn't
   *  help, the limit is elsewhere (a phone saving battery, say), so give the pixels back. */
  private keepUp(ms: number) {
    const p = this.pace;
    if (p.done || ++p.n <= 0) return;
    p.sum += ms;
    if (p.n < 50) return;
    const mean = p.sum / p.n;
    p.n = -10;
    p.sum = 0;
    if (p.last && mean > p.last * 0.92) {
      this.quality = Math.min(1, this.quality / 0.8);
      p.done = true;
    } else if (mean > 22 && this.quality > 0.5) {
      p.last = mean;
      this.quality *= 0.8;
    } else {
      p.last = 0;
      return;
    }
    this.layout();
  }

  private advance(dt: number) {
    const L = this.look, G = this.goal, calm = !!this.opts.still;
    this.time += dt;
    this.frame++;
    L.smog = ease(L.smog, G.smog, dt, 2.2);
    L.flakes = ease(L.flakes, G.flakes, dt, 2);
    const e = 1 - Math.exp(-dt * 2.6);
    L.air.lerp(G.air, e);
    this.veil = ease(this.veil, this.veilGoal, dt, this.veilGoal > this.veil ? 7 : 2.1);
    if (this.veil < 0.002) this.veil = 0;
    if (calm) { // no motion wanted: arrive at once
      this.veil = this.veilGoal;
      L.smog = G.smog; L.flakes = G.flakes; L.air.copy(G.air);
    }
    if (this.veil > 0.94 && this.whenFull) { this.whenFull(); this.whenFull = null; }

    // the city turns on its stand; the liquid follows a little later
    if (!this.dragging) {
      this.spin *= Math.exp(-dt * 1.6);
      if (!calm && this.time - this.lastTouch > 4) this.spin = ease(this.spin, 0.11 * Math.cos(this.time * 0.16), dt, 0.7);
      this.yaw += this.spin * dt;
    }
    this.swirl = ease(this.swirl, this.spin * 0.6, dt, 0.42);
    this.swirlAngle += (this.swirl * 0.55 + (calm ? 0 : 0.05)) * dt;
    this.stir *= Math.exp(-dt * 0.45);
    const b = this.bob;
    const step = Math.min(dt, 0.03);
    b.vx += (-190 * b.x - 11 * b.vx) * step; b.vy += (-230 * b.y - 12 * b.vy) * step; b.vr += (-170 * b.r - 9 * b.vr) * step;
    b.x += b.vx * step; b.y = Math.max(0, b.y + b.vy * step); b.r += b.vr * step;
    this.flakes.step(dt, this.swirl, this.stir, -b.vx * 0.35, -b.vy * 0.3);
    this.flakeAttr.needsUpdate = true;
  }

  private draw() {
    const r = this.renderer, L = this.look;
    if (!this.size.w || !this.scene.environment) return;
    const thick = L.smog;
    this.turntable.rotation.y = this.yaw;
    this.turntable.updateMatrixWorld(true);
    this.rig.position.set(this.bob.x, this.bob.y, 0);
    this.rig.rotation.z = this.bob.r;
    this.rig.updateMatrixWorld(true);

    // the same view, seen from inside the globe's own space
    const u = this.ballMat.uniforms, eye = u.uEye.value as THREE.Vector3;
    eye.copy(EYE);
    this.rig.worldToLocal(eye);
    const dist = eye.length();
    const tan = Math.tan(Math.asin(1 / dist));
    this.eye.position.copy(eye);
    this.eye.up.set(0, 1, 0);
    this.eye.lookAt(0, 0, 0);
    this.eye.fov = THREE.MathUtils.radToDeg(2 * Math.atan(tan));
    this.eye.updateProjectionMatrix();
    this.eye.updateMatrixWorld();
    const m = this.eye.matrixWorld.elements;
    u.uR.value.set(m[0], m[1], m[2]);
    u.uU.value.set(m[4], m[5], m[6]);
    u.uF.value.set(-m[8], -m[9], -m[10]);
    u.uTan.value = tan;

    const air = untone(L.air);
    const day = Math.exp(-thick * 0.42);
    const c = this.cityMat.uniforms;
    (c.uSunC.value as THREE.Color).setRGB(0.42 + 1.34 * day, 0.39 + 1.17 * day, 0.34 + 0.93 * day);
    (c.uSky.value as THREE.Color).setRGB(0.44, 0.51, 0.62).lerp(air, Math.min(0.6, thick * 0.3));
    c.uLamp.value = 3.2 * THREE.MathUtils.smoothstep(thick, 1.0, 2.1);
    u.uTime.value = this.time;
    u.uSig.value = thick;
    u.uVeil.value = this.veil;
    (u.uAir.value as THREE.Color).copy(air);
    (u.uBack.value as THREE.Color).copy(air);
    (u.uSwirl.value as THREE.Vector2).set(Math.cos(this.swirlAngle), Math.sin(this.swirlAngle));
    u.uStir.value = Math.min(1, this.stir);
    u.uFrame.value = this.opts.still ? 0 : this.frame % 64;
    this.flakeMat.uniforms.uCount.value = L.flakes;
    this.shadowMat.uniforms.uDark.value = (0.42 + 0.34 * day) / (1 + this.bob.y * 6);
    this.key.intensity = 0.7 + 2.1 * day;

    r.setRenderTarget(this.sunRT);
    r.clear();
    this.inside.overrideMaterial = this.depthMat;
    r.render(this.inside, this.sunCam);
    this.inside.overrideMaterial = null;
    r.setRenderTarget(this.rt);
    r.clear();
    r.render(this.inside, this.eye);
    r.setRenderTarget(null);
    r.clear();
    r.render(this.scene, this.camera);
  }

  // ------------------------------------------------------------ hands

  private over(e: PointerEvent) {
    const b = this.canvas.getBoundingClientRect(), f = this.box;
    const x = e.clientX - b.left - (f.x + f.w / 2), y = e.clientY - b.top - (f.y + f.h / 2);
    return Math.hypot(x, y) < Math.min(f.w / EXTENT_W, f.h / EXTENT_H) * 1.25;
  }
  private onDown = (e: PointerEvent) => {
    if (!this.over(e)) return;
    this.canvas.setPointerCapture(e.pointerId);
    this.dragging = { id: e.pointerId, x: e.clientX, t: performance.now(), v: 0 };
    this.lastTouch = this.time;
  };
  private onMove = (e: PointerEvent) => {
    const d = this.dragging;
    if (!d) { this.canvas.style.cursor = this.over(e) ? "grab" : ""; return; }
    if (d.id !== e.pointerId) return;
    const now = performance.now(), dt = Math.max(8, now - d.t) / 1000, dx = e.clientX - d.x;
    const v = (dx / Math.min(this.box.w, this.box.h)) * 5;
    this.yaw += v;
    const rate = v / dt;
    // a quick change of direction is a shake
    if (Math.abs(rate - d.v) > 14 && Math.sign(rate) !== Math.sign(d.v)) this.shake(0.3);
    d.v = d.v * 0.6 + rate * 0.4;
    this.spin = d.v;
    this.swirl += (d.v * 0.5 - this.swirl) * Math.min(1, dt * 2.4);
    this.stir = Math.min(1, this.stir + Math.abs(v) * 0.05);
    d.x = e.clientX;
    d.t = now;
    this.canvas.style.cursor = "grabbing";
    this.lastTouch = this.time;
    this.kick();
  };
  private onUp = (e: PointerEvent) => {
    if (this.dragging?.id !== e.pointerId) return;
    if (performance.now() - this.dragging.t > 90) this.spin = 0;
    this.spin = Math.max(-6, Math.min(6, this.spin));
    this.dragging = null;
    this.canvas.style.cursor = "grab";
    this.lastTouch = this.time;
  };
}
