// Every shader in the globe. All of them work in the globe's own space:
// the glass ball is centred on the origin and the liquid inside it has radius 1.

/** Highlights roll off softly; everything below the knee keeps its exact colour,
 *  so the smog can match the colour of the page behind the globe. */
export const TONE = /* glsl */ `
vec3 tone(vec3 c) {
  const float k = 0.62;
  vec3 over = 1.0 - exp(-(max(c, k) - k) / (1.0 - k));
  return mix(c, k + (1.0 - k) * over, step(k, c));
}
vec3 toSRGB(vec3 c) {
  c = clamp(c, 0.0, 1.0);
  return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c));
}`;

/** Interleaved gradient noise: hides the steps of the ray march. */
const IGN = /* glsl */ `
float ign(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715)))); }`;

const ENV = /* glsl */ `
vec3 room(sampler2D env, vec3 d, float turn, float lod) {
  vec2 uv = vec2(atan(d.x, d.z) * 0.15915494 + 0.5 + turn, asin(clamp(d.y, -1.0, 1.0)) * 0.31830989 + 0.5);
  return textureLod(env, uv, lod).rgb;
}`;

// ---------------------------------------------------------------- the city

export const CITY_VERT = /* glsl */ `
in vec4 aCol;
in vec2 aFlag;
out vec3 vPos;
out vec3 vNor;
out vec4 vCol;
out vec2 vFlag;
void main() {
  vec4 p = modelMatrix * vec4(position, 1.0);
  vPos = p.xyz;
  vNor = normalize(mat3(modelMatrix) * normal);
  vCol = vec4(pow(aCol.rgb, vec3(2.2)), aCol.a);
  vFlag = aFlag;
  gl_Position = projectionMatrix * viewMatrix * p;
}`;

export const CITY_FRAG = /* glsl */ `
precision highp float;
in vec3 vPos;
in vec3 vNor;
in vec4 vCol;
in vec2 vFlag;
out vec4 outColor;
uniform vec3 uSun, uSunC, uSky, uGround;
uniform sampler2D tLight, tEnv;
uniform mat4 uLightM;
uniform float uTime, uLamp, uEnvTurn;
${IGN}
${ENV}
float shadow(vec3 p, vec3 n) {
  vec4 q = uLightM * vec4(p + n * 0.006, 1.0);
  vec3 s = q.xyz * 0.5 + 0.5;
  float a = ign(gl_FragCoord.xy) * 6.2831853, lit = 0.0;
  for (int i = 0; i < 12; i++) {
    float r = sqrt((float(i) + 0.5) / 12.0) * 0.0042, t = a + float(i) * 2.3999632;
    lit += step(s.z - 0.0016, texture(tLight, s.xy + r * vec2(cos(t), sin(t))).r);
  }
  return lit / 12.0;
}
void main() {
  vec3 n = normalize(vNor), v = normalize(cameraPosition - vPos);
  if (dot(n, v) < 0.0) n = -n;
  vec3 base = vCol.rgb;
  float ao = vCol.a, metal = vFlag.x, wet = step(0.3, vFlag.y) * step(vFlag.y, 0.7), glow = step(0.7, vFlag.y);
  if (wet > 0.5) {
    vec2 w = vPos.xz * 26.0;
    n = normalize(vec3(
      0.055 * (sin(w.x + uTime * 0.9) + sin(w.x * 0.6 + w.y * 1.3 - uTime * 1.2) + 0.6 * sin(w.y * 2.3 + w.x * 1.1 + uTime * 1.7)),
      1.0,
      0.055 * (sin(w.y * 1.1 - uTime * 0.8) + sin(w.y * 0.7 - w.x * 1.2 + uTime * 1.1) + 0.6 * sin(w.x * 2.1 - w.y * 0.9 - uTime * 1.5))));
  }
  float nl = max(dot(n, uSun), 0.0), sh = nl > 0.0 ? shadow(vPos, normalize(vNor)) : 0.0;
  float occ = mix(ao, 1.0, 0.12);
  vec3 bounce = mix(vec3(occ), vec3(1.0), base * 0.35);                 // coloured light in the corners
  vec3 ambient = mix(uGround, uSky, n.y * 0.5 + 0.5) * occ * bounce;
  vec3 h = normalize(uSun + v);
  float nh = max(dot(n, h), 0.0), nv = max(dot(n, v), 0.0);
  float fres = pow(1.0 - nv, 5.0);
  vec3 diffuse = base * (uSunC * nl * sh + ambient);
  float gloss = mix(38.0, 300.0, wet);
  vec3 spec = uSunC * sh * nl * pow(nh, gloss) * mix(0.16, 1.6, wet);
  vec3 refl = room(tEnv, reflect(-v, n), uEnvTurn, 3.0) * (0.03 + 0.4 * fres) * occ * mix(0.35, 1.0, wet);
  vec3 col = diffuse + spec + refl;
  if (metal > 0.05) {
    vec3 e = room(tEnv, reflect(-v, n), uEnvTurn, 2.0);
    vec3 m = base * (e * 0.8 * occ + uSunC * sh * pow(nh, 90.0) * 2.4 + uSky * 0.35 * occ + uSunC * nl * sh * 0.35);
    col = mix(col, m, metal);
  }
  col += glow * vec3(1.0, 0.62, 0.24) * uLamp;
  outColor = vec4(col, 1.0);
  //DBG
}`;

export const DEPTH_VERT = /* glsl */ `
void main() { gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(position, 1.0); }`;
export const DEPTH_FRAG = /* glsl */ `
precision mediump float;
out vec4 outColor;
void main() { outColor = vec4(1.0); }`;

// ---------------------------------------------------------------- the ball: liquid, smog and glass

export const BALL_VERT = /* glsl */ `
out vec3 vPos;
void main() {
  vPos = position;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}`;

/** How the liquid bends the view: things inside look a little larger and swim near the edge. */
export const LENS = /* glsl */ `
float lens(float r) { return r * (0.905 + 0.02 * r * r); }`;

export const BALL_FRAG = /* glsl */ `
precision highp float;
precision highp sampler3D;
in vec3 vPos;
out vec4 outColor;
uniform vec3 uEye, uF, uR, uU;       // eye position and view axes
uniform float uTan;                  // tangent of the angle the liquid covers
uniform sampler2D tCity, tDepth, tLight, tEnv;
uniform sampler3D tNoise;
uniform mat4 uLightM;
uniform vec2 uNF;
uniform vec3 uAir, uBack, uSun, uSunC;
uniform vec2 uSwirl;                 // cosine and sine of how far the liquid has turned
uniform float uSig, uVeil, uTime, uStir, uEnvTurn, uFrame;
${TONE}
${IGN}
${ENV}
${LENS}

vec3 turned(vec3 p) { return vec3(uSwirl.x * p.x - uSwirl.y * p.z, p.y, uSwirl.y * p.x + uSwirl.x * p.z); }
/** the big shapes in the smog, as they drift */
float puff(vec3 q) { return textureLod(tNoise, q * 0.42 + vec3(0.0, -uTime * 0.006, uTime * 0.004), 0.0).r; }
/** how thick the smog is, given its big shape here: thickest near the ground, until it is stirred up */
float smog(vec3 q, float big) {
  float small = textureLod(tNoise, q * vec3(1.15, 1.6, 1.15) + vec3(big * 0.35, uTime * 0.012, -uTime * 0.01), 0.0).r;
  float wisp = smoothstep(0.24, 0.78, big * 0.6 + small * 0.4);
  float layer = exp(-max(q.y + 0.44, 0.0) * mix(1.55, 0.35, uStir));
  return layer * mix(0.16, 2.3, wisp);
}

void main() {
  vec3 n = normalize(vPos);
  vec3 ray = normalize(vPos - uEye);
  float nv = max(dot(n, -ray), 0.0);

  // where this pixel looks, before and after the liquid bends it
  vec2 p = vec2(dot(ray, uR), dot(ray, uU)) / (dot(ray, uF) * uTan);
  float r = length(p);
  float r2 = lens(min(r, 1.0));
  vec2 q = r > 1e-4 ? p * (r2 / r) : p;
  vec3 d = normalize(uF + (uR * q.x + uU * q.y) * uTan);
  vec2 uv = q * 0.5 + 0.5;

  // the city, or the page seen through the ball
  float z = texture(tDepth, uv).r;
  vec4 city = texture(tCity, uv);
  float zv = uNF.x * uNF.y / (uNF.y - (uNF.y - uNF.x) * z);
  float hit = z < 0.99999 ? zv / dot(d, uF) : 1e6;

  float b = dot(uEye, d), disc = b * b - dot(uEye, uEye) + 1.0;
  float half_ = sqrt(max(disc, 0.0));
  float t0 = -b - half_, t1 = min(-b + half_, hit);
  vec3 far = uEye + d * (-b + half_);
  vec3 back = uBack * mix(0.90, 1.05, smoothstep(-0.9, 0.9, far.y));
  vec3 col = mix(back, city.rgb, city.a);

  // march through the smog
  float dt = max(t1 - t0, 0.0) / float(STEPS);
  float jit = ign(gl_FragCoord.xy + uFrame * 5.588238);
  vec3 T = vec3(1.0), S = vec3(0.0);
  float mu = dot(d, uSun);
  float phase = 0.72 + 0.55 * pow(0.5 + 0.5 * mu, 3.0), sided = smoothstep(0.35, 1.5, uSig);
  vec3 toSun = turned(uSun) * 0.16;
  for (int i = 0; i < STEPS; i++) {
    vec3 x = uEye + d * (t0 + (float(i) + jit) * dt);
    vec3 q3 = turned(x);
    float big = puff(q3), den = uSig * smog(q3, big) + uVeil * 9.0;
    vec4 l4 = uLightM * vec4(x, 1.0);
    vec3 ls = l4.xyz * 0.5 + 0.5;
    float lit = step(ls.z - 0.002, textureLod(tLight, ls.xy, 0.0).r);
    float bl = dot(x, uSun), out_ = -bl + sqrt(max(bl * bl - dot(x, x) + 1.0, 0.0));
    float tl = uSig * exp(-max(x.y + 0.44, 0.0) * 1.3) * out_ * 0.55;
    float sun = lit * (0.72 * exp(-tl) + 0.28 * exp(-tl * 0.25)) * phase;
    // each wisp has a bright side, towards the sun, and a dark one
    float side = clamp((big - puff(q3 + toSun)) * 2.6, -0.42, 0.62) * sided;
    float sky = 0.56 + 0.20 * smoothstep(-0.44, 0.9, x.y) + side;
    vec3 light = uSunC * sun * 0.42 + sky;
    vec3 a = exp(-den * dt * vec3(0.86, 1.0, 1.22));
    S += T * (1.0 - a) * uAir * light;
    T *= a;
    if (T.g < 0.015) break;
  }
  col = col * T + S;

  // glass: a thick wall at the rim, the room in the front, its window upside down in the back
  col *= 1.0 - 0.30 * smoothstep(0.80, 1.0, r);
  vec3 in_ = refract(ray, n, 0.75);
  vec3 behind = vPos - in_ * 2.0 * dot(vPos, in_);
  vec3 second = room(tEnv, reflect(in_, -normalize(behind)), uEnvTurn, 1.5);
  col += min(second, vec3(9.0)) * 0.016 * (0.35 + 0.65 * T);
  vec3 edge = uBack * 0.72 + room(tEnv, refract(ray, n, 0.66), uEnvTurn, 3.0) * 0.16;
  col = mix(col, edge, smoothstep(0.985, 1.012, r) * 0.8);
  float F = 0.04 + 0.96 * pow(1.0 - nv, 5.0);
  vec3 first = min(room(tEnv, reflect(ray, n), uEnvTurn, mix(0.3, 5.0, smoothstep(0.42, 0.08, nv))), vec3(4.0));
  col = col * (1.0 - F) + first * F * mix(0.95, 0.42, smoothstep(0.1, 0.6, F));

  col += (ign(gl_FragCoord.yx + 17.0) - 0.5) / 255.0;
  outColor = vec4(toSRGB(tone(col)), 1.0);
}`;

// ---------------------------------------------------------------- flakes of soot and dust

export const FLAKE_VERT = /* glsl */ `
in vec4 aPos;                         // position and its own random number
uniform vec3 uEye, uF, uR, uU, uSun;
uniform float uTan, uCount, uSig, uVeil, uTime, uSize;
uniform vec2 uNF;
uniform sampler2D tDepth;
out vec2 vUv;
out vec4 vTint;                       // brightness, tint, opacity, shape
${LENS}
void main() {
  float seed = aPos.w;
  vUv = position.xy;
  vec3 d = aPos.xyz - uEye;
  float z = dot(d, uF);
  vec2 q = vec2(dot(d, uR), dot(d, uU)) / (z * uTan);
  float r = length(q);
  // undo the lens: find where on the glass this flake appears
  float g = r;
  for (int i = 0; i < 4; i++) g -= (lens(g) - r) / (0.905 + 0.06 * g * g);
  vec2 p = r > 1e-4 ? q * (g / r) : q;
  float zb = texture(tDepth, q * 0.5 + 0.5).r;
  float zc = uNF.x * uNF.y / (uNF.y - (uNF.y - uNF.x) * zb);
  float show = step(fract(seed * 7.31), uCount) * step(z, zc + 0.004) * step(g, 0.985);
  float size = mix(0.0032, 0.0115, pow(fract(seed * 13.7), 2.4)) * uSize * show;
  float spin = uTime * mix(-1.6, 1.6, fract(seed * 3.7)) + seed * 40.0;
  float flat_ = abs(cos(spin * 0.7 + seed * 9.0));
  vec2 c = position.xy * vec2(1.0, mix(0.25, 1.0, flat_));
  float a = seed * 6.28318 + spin * 0.35;
  c = mat2(cos(a), sin(a), -sin(a), cos(a)) * c * size * z / 4.6;
  float depth = max(0.0, length(d) - (length(uEye) - sqrt(max(1.0 - g * g * 0.8, 0.0))));
  float fade = exp(-(uSig * 0.34 + uVeil * 9.0) * depth);
  float glint = pow(max(0.0, sin(spin * 1.3 + seed * 21.0)), 12.0);
  vTint = vec4(0.5 + 0.5 * flat_ + glint * 1.8, fract(seed * 5.13), fade, fract(seed * 11.3));
  vec3 w = uEye + z * (uF + uR * p.x * uTan + uU * p.y * uTan) + uR * c.x + uU * c.y;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(w, 1.0);
}`;

export const FLAKE_FRAG = /* glsl */ `
precision highp float;
in vec2 vUv;
in vec4 vTint;
out vec4 outColor;
uniform vec3 uAir;
${TONE}
void main() {
  float a = atan(vUv.y, vUv.x), k = vTint.w * 6.28;
  float edge = 0.80 + 0.07 * sin(a * 2.0 + k) + 0.06 * sin(a * 5.0 - k * 2.0) + 0.05 * sin(a * 7.0 + k * 3.0);
  float m = smoothstep(edge, edge - 0.34, length(vUv)) * vTint.z * 0.92;
  if (m < 0.01) discard;
  vec3 soot = mix(vec3(0.045, 0.036, 0.028), vec3(0.30, 0.22, 0.13), vTint.y * vTint.y);
  vec3 col = mix(soot, uAir * 1.25, step(0.72, vTint.y) * 0.8) * vTint.x;
  outColor = vec4(toSRGB(tone(col)) * m, m);
}`;

// ---------------------------------------------------------------- the shadow on the table

export const SHADOW_VERT = /* glsl */ `
out vec2 vUv;
void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
export const SHADOW_FRAG = /* glsl */ `
precision highp float;
in vec2 vUv;
out vec4 outColor;
uniform sampler2D tShadow;
uniform float uDark;
void main() {
  float s = pow(texture(tShadow, vUv).r, 1.25);
  outColor = vec4(vec3(0.07, 0.05, 0.03) * s * uDark, s * uDark);
}`;
