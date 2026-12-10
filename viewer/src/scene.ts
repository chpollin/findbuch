// The landscape: every holder a plate on the floor, every source a plot of columns on it, every row of a source one
// column. Loaded only when the browser has WebGL 2; otherwise the page keeps the table. Rendering happens on demand.
//
// All marks and plates are one instanced mesh with one shader for the survey forms and the status textures, so the
// scene stays one draw call. Wireframes, slots and the floor edges are line segments, the producer glyphs one point
// cloud. The camera is orthographic, so equal heights look equal wherever a column stands. The hatching is laid in
// screen space, so its density stays the same at every zoom and a hatched mark never closes into a solid one.
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import type { Holder, ProducerKind, Source, Status } from './contract.ts';
import { layout, type Plate, type Plot } from './layout.ts';
import { CAP_LAYERS, type Column, marksOf, PER_LAYER, type SurveyKey, type Texture, textureOf } from './marks.ts';

const SIDE = Math.sqrt(PER_LAYER);
const FILL = 0.84;
const STYLE = { solid: 0, hollow: 1, dotted: 2, plate: 3 } as const;
const TEXTURE: Record<Texture, number> = { solid: 0, hatched: 1, light: 2, outline: 3 };
const TEXTURE_NAMES: Texture[] = ['solid', 'hatched', 'light', 'outline'];
const GLYPH: Record<ProducerKind, number> = { person: 0, ruleProgram: 1, llmAgent: 2 };

const VERTEX = `
attribute float aStyle;
attribute float aTex;
attribute float aFade;
attribute float aDim;
varying vec2 vUv;
varying vec3 vNormal;
varying float vStyle;
varying float vTex;
varying float vFade;
varying float vDim;
void main() {
  vUv = uv;
  vStyle = aStyle;
  vTex = aTex;
  vFade = aFade;
  vDim = aDim;
  vNormal = normal;
  gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.0);
}`;

const FRAGMENT = `
uniform vec3 uInk;
uniform vec3 uGround;
uniform vec3 uMid;
uniform float uDim;
varying vec2 vUv;
varying vec3 vNormal;
varying float vStyle;
varying float vTex;
varying float vFade;
varying float vDim;
void main() {
  if (vDim > 1.5) discard;
  vec2 perPx = max(fwidth(vUv), vec2(1e-6));
  vec2 toEdge = min(vUv, 1.0 - vUv) / perPx;
  float edge = min(toEdge.x, toEdge.y);
  float facePx = 1.0 / max(perPx.x, perPx.y);
  vec3 col = uInk;
  if (vStyle > 0.5 && vStyle < 1.5) {
    // Hollow: an empty box, its faces the ground, its edges ink.
    col = edge < 1.3 ? uInk : uGround;
  } else if (vStyle > 1.5 && vStyle < 2.5) {
    // Dotted cap: three dots a side that shrink upward; one dot where a face is too small for three.
    float n = facePx >= 12.0 ? 3.0 : 1.0;
    float cellPx = facePx / n;
    vec2 g = (fract(vUv * n) - 0.5) * cellPx;
    float r = n > 2.0 ? max(0.2 * cellPx, 0.9) : max(0.12 * facePx, 0.6);
    if (length(g) > r * vFade) discard;
  } else {
    // Solid marks and plates carry the status: solid, hatched, light hatched, or a dashed outline.
    float s = gl_FragCoord.x + gl_FragCoord.y;
    float shade = vNormal.y > 0.5 ? 0.36 : (abs(vNormal.x) > 0.5 ? 0.16 : 0.0);
    if (vTex < 0.5) {
      col = mix(uInk, uGround, edge < 1.0 && facePx > 10.0 ? 0.9 : shade);
    } else if (vTex < 1.5) {
      col = (edge < 1.2 || fract(s / 5.0) < 0.42) ? uInk : uGround;
    } else if (vTex < 2.5) {
      col = edge < 1.2 ? uMid : (fract(s / 8.0) < 0.22 ? uMid : uGround);
    } else {
      float dash = fract((gl_FragCoord.x - gl_FragCoord.y) / 8.0);
      if (edge > 1.4 || dash > 0.55) discard;
      col = uInk;
    }
  }
  gl_FragColor = vec4(mix(col, uGround, vDim * uDim), 1.0);
}`;

const GLYPH_VERTEX = `
attribute float aKind;
attribute float aDim;
uniform float uSize;
varying float vKind;
varying float vDim;
void main() {
  vKind = aKind;
  vDim = aDim;
  gl_PointSize = uSize;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}`;

// Glyph atlas: six cells, circle, square, triangle, then the same three with a question mark for doubted.
const GLYPH_FRAGMENT = `
uniform sampler2D uAtlas;
uniform vec3 uGround;
uniform float uDim;
varying float vKind;
varying float vDim;
void main() {
  if (vDim > 1.5) discard;
  vec2 uv = vec2((gl_PointCoord.x + vKind) / 6.0, 1.0 - gl_PointCoord.y);
  vec4 t = texture2D(uAtlas, uv);
  if (t.a < 0.5) discard;
  gl_FragColor = vec4(mix(t.rgb, uGround, vDim * uDim), 1.0);
}`;

// The tokens are oklch(), which THREE.Color does not parse, so the browser resolves each to sRGB through one pixel.
const probe = document
  .createElement('canvas')
  .getContext('2d', { willReadFrequently: true }) as CanvasRenderingContext2D;
function cssColor(node: Element, name: string): THREE.Color {
  probe.clearRect(0, 0, 1, 1);
  probe.fillStyle = getComputedStyle(node).getPropertyValue(name).trim();
  probe.fillRect(0, 0, 1, 1);
  const [r = 0, g = 0, b = 0] = probe.getImageData(0, 0, 1, 1).data;
  return new THREE.Color(r / 255, g / 255, b / 255);
}

function glyphAtlas(ink: THREE.Color, ground: THREE.Color): THREE.CanvasTexture {
  const cell = 64;
  const canvas = document.createElement('canvas');
  canvas.width = cell * 6;
  canvas.height = cell;
  const g = canvas.getContext('2d') as CanvasRenderingContext2D;
  const draw = (i: number, doubted: boolean) => {
    const x0 = i * cell;
    const kind = i % 3;
    const cx = x0 + (doubted ? cell * 0.34 : cell / 2);
    const cy = cell / 2;
    const r = cell * (doubted ? 0.24 : 0.32);
    g.fillStyle = `#${ink.getHexString()}`;
    g.strokeStyle = `#${ground.getHexString()}`;
    g.lineWidth = cell * 0.06;
    g.beginPath();
    if (kind === 0) g.arc(cx, cy, r, 0, Math.PI * 2);
    else if (kind === 1) g.rect(cx - r * 0.9, cy - r * 0.9, r * 1.8, r * 1.8);
    else {
      g.moveTo(cx, cy - r * 1.05);
      g.lineTo(cx + r * 1.05, cy + r * 0.8);
      g.lineTo(cx - r * 1.05, cy + r * 0.8);
      g.closePath();
    }
    g.stroke();
    g.fill();
    if (doubted) {
      g.font = `bold ${cell * 0.62}px system-ui, sans-serif`;
      g.textAlign = 'center';
      g.textBaseline = 'middle';
      g.lineWidth = cell * 0.08;
      g.strokeText('?', x0 + cell * 0.76, cy + cell * 0.02);
      g.fillText('?', x0 + cell * 0.76, cy + cell * 0.02);
    }
  };
  for (let i = 0; i < 6; i += 1) draw(i, i >= 3);
  const texture = new THREE.CanvasTexture(canvas);
  texture.minFilter = THREE.LinearFilter;
  texture.generateMipmaps = false;
  return texture;
}

function boxEdges(out: number[], x0: number, y0: number, z0: number, x1: number, y1: number, z1: number): void {
  const c = [
    [x0, y0, z0],
    [x1, y0, z0],
    [x1, y0, z1],
    [x0, y0, z1],
    [x0, y1, z0],
    [x1, y1, z0],
    [x1, y1, z1],
    [x0, y1, z1],
  ];
  const pairs = [
    [0, 1],
    [1, 2],
    [2, 3],
    [3, 0],
    [4, 5],
    [5, 6],
    [6, 7],
    [7, 4],
    [0, 4],
    [1, 5],
    [2, 6],
    [3, 7],
  ];
  for (const [a, b] of pairs) out.push(...(c[a as number] as number[]), ...(c[b as number] as number[]));
}

function rect(out: number[], x0: number, z0: number, x1: number, z1: number, y: number): void {
  out.push(x0, y, z0, x1, y, z0, x1, y, z0, x1, y, z1, x1, y, z1, x0, y, z1, x0, y, z1, x0, y, z0);
}

export interface Hit {
  key: string | null;
  holder: string | null;
}

export interface SceneFilter {
  state: SurveyKey | null;
  status: Status | null;
  producer: ProducerKind | null;
  holder: string | null;
  sources: Set<string> | null;
}

/** What the scene draws, read from its buffers, for the acceptance script. */
export interface SceneSummary {
  marks: number;
  columns: Record<
    string,
    {
      source: string;
      holder: string;
      solid: number;
      hollow: number;
      capLayers: number;
      frame: boolean;
      slot: 'x' | 'dash' | null;
      step: number;
      texture: Texture;
      plateTexture: Texture | null;
      glyph: number | null;
      hidden: boolean;
      dimmed: boolean;
    }
  >;
  plates: Record<string, { placed: boolean; plots: number; floor: boolean }>;
}

interface Instance {
  x: number;
  y: number;
  z: number;
  sx: number;
  sy: number;
  sz: number;
  style: number;
  tex: number;
  fade: number;
  weight: number;
  col: Column;
  plot: Plot;
}

export interface SceneApi {
  setFilter(filter: SceneFilter): void;
  highlight(keys: string[]): void;
  orbit(dTheta: number, dPhi: number): void;
  zoom(factor: number): void;
  reset(): void;
  screenPoint(key: string): { x: number; y: number } | null;
  summary(): SceneSummary;
  dispose(): void;
}

export interface SceneOptions {
  holders: Holder[];
  sources: Source[];
  columns: Map<string, Column[]>;
  labelHost: HTMLElement;
  holderLabel: (holder: Holder) => string;
  onHover: (hit: Hit) => void;
  onPick: (hit: Hit) => void;
}

export function createScene(host: HTMLElement, options: SceneOptions): SceneApi {
  const { holders, sources, columns, onHover, onPick } = options;
  THREE.ColorManagement.enabled = false;
  const colors = {
    ink: cssColor(host, '--ink'),
    ground: cssColor(host, '--ground'),
    mid: cssColor(host, '--mid'),
    plate: cssColor(host, '--plate'),
    plateLine: cssColor(host, '--plate-line'),
    quiet: cssColor(host, '--line-quiet'),
    accent: cssColor(host, '--accent'),
  };
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.setClearColor(colors.ground);
  renderer.domElement.setAttribute('aria-hidden', 'true');
  host.prepend(renderer.domElement);

  const scene = new THREE.Scene();
  const portrait = host.clientWidth < host.clientHeight * 0.8;
  const [polar, azimuth] = portrait ? [50, -20] : [58, -32];
  const aspect = Math.max(host.clientWidth, 1) / Math.max(host.clientHeight, 1);
  const plates: Plate[] = layout(holders, sources, columns, aspect);
  const plots = plates.flatMap((p) => p.plots).sort((a, b) => a.index - b.index);

  // Marks and plates, one instance each. A rejected row keeps its place and draws only its outlined plate, and only
  // while the reader filters for rejected rows; hidden instances are discarded in the shader.
  const inst: Instance[] = [];
  const lineSegs: { p: number[]; col: Column; plot: Plot }[] = [];
  const glyphs: { x: number; y: number; z: number; kind: number; col: Column; plot: Plot }[] = [];
  for (const plot of plots) {
    for (const c of plot.cols) {
      const { col, pitch } = c;
      const x0 = plot.x + c.x;
      const z0 = plot.z + c.z;
      const rejected = col.status === 'rejected';
      const tex = TEXTURE[textureOf(col.status)];
      const add = (it: Omit<Instance, 'col' | 'plot'>) => inst.push({ ...it, col, plot });
      // The plate under every column carries the status, so that a column of hollow or dotted marks shows it too.
      add({
        x: x0 + c.w / 2,
        y: 0.03,
        z: z0 + c.d / 2,
        sx: c.w,
        sy: 0.06,
        sz: c.d,
        style: STYLE.plate,
        tex,
        fade: 1,
        weight: 0,
      });
      if (!rejected) {
        const marks = marksOf(col);
        const place = (i: number, weight: number, style: number, fade: number) => {
          const layer = Math.floor(i / PER_LAYER);
          const r = i % PER_LAYER;
          const size = FILL * pitch * Math.cbrt(weight / col.step);
          add({
            x: x0 + ((r % SIDE) + 0.5) * pitch,
            y: 0.06 + layer * pitch + size / 2,
            z: z0 + (Math.floor(r / SIDE) + 0.5) * pitch,
            sx: size,
            sy: size,
            sz: size,
            style,
            tex: style === STYLE.solid ? tex : 0,
            fade,
            weight,
          });
        };
        marks.forEach((m, i) => {
          place(i, m.weight, m.style === 'solid' ? STYLE.solid : STYLE.hollow, 1);
        });
        if (col.cap) {
          const first = Math.ceil(marks.length / PER_LAYER) * PER_LAYER;
          for (let i = first; i < first + CAP_LAYERS * PER_LAYER; i += 1) {
            const layer = Math.floor((i - first) / PER_LAYER);
            place(i, col.step, STYLE.dotted, 0.85 * (1 - (layer + 0.5) / CAP_LAYERS));
          }
        }
        const seg: number[] = [];
        const [x1, z1] = [x0 + c.w, z0 + c.d];
        if (col.frame) boxEdges(seg, x0, 0.06, z0, x1, c.height, z1);
        else if (col.slot === 'x') seg.push(x0, 0.08, z0, x1, 0.08, z1, x1, 0.08, z0, x0, 0.08, z1);
        else if (col.slot === 'dash') seg.push(x0 + 0.5, 0.08, (z0 + z1) / 2, x1 - 0.5, 0.08, (z0 + z1) / 2);
        for (let i = 0; i < seg.length; i += 6) lineSegs.push({ p: seg.slice(i, i + 6), col, plot });
      }
      if (col.producer) {
        const doubted = col.status === 'doubted' ? 3 : 0;
        glyphs.push({
          x: x0 + c.w / 2,
          y: c.height + 0.9,
          z: z0 + c.d / 2,
          kind: GLYPH[col.producer] + doubted,
          col,
          plot,
        });
      }
    }
  }

  const box = new THREE.BoxGeometry(1, 1, 1);
  const n = Math.max(inst.length, 1);
  const marksMesh = new THREE.InstancedMesh(
    box,
    new THREE.ShaderMaterial({
      uniforms: {
        uInk: { value: colors.ink },
        uGround: { value: colors.ground },
        uMid: { value: colors.mid },
        uDim: { value: 0.85 },
      },
      vertexShader: VERTEX,
      fragmentShader: FRAGMENT,
    }),
    n,
  );
  const attr = (name: string) => {
    const a = new THREE.InstancedBufferAttribute(new Float32Array(n), 1);
    box.setAttribute(name, a);
    return a;
  };
  const styleA = attr('aStyle');
  const texA = attr('aTex');
  const fadeA = attr('aFade');
  const dimA = attr('aDim');
  const m = new THREE.Matrix4();
  inst.forEach((it, i) => {
    m.makeScale(it.sx, it.sy, it.sz).setPosition(it.x, it.y, it.z);
    marksMesh.setMatrixAt(i, m);
    styleA.setX(i, it.style);
    texA.setX(i, it.tex);
    fadeA.setX(i, it.fade);
  });
  marksMesh.count = inst.length;
  marksMesh.frustumCulled = false;
  scene.add(marksMesh);

  const linePos = new Float32Array(lineSegs.length * 6);
  const lineCol = new Float32Array(lineSegs.length * 6);
  lineSegs.forEach((s, i) => {
    linePos.set(s.p, i * 6);
  });
  const lineGeo = new THREE.BufferGeometry();
  lineGeo.setAttribute('position', new THREE.BufferAttribute(linePos, 3));
  lineGeo.setAttribute('color', new THREE.BufferAttribute(lineCol, 3));
  scene.add(new THREE.LineSegments(lineGeo, new THREE.LineBasicMaterial({ vertexColors: true })));

  const glyphGeo = new THREE.BufferGeometry();
  glyphGeo.setAttribute(
    'position',
    new THREE.Float32BufferAttribute(
      glyphs.flatMap((g) => [g.x, g.y, g.z]),
      3,
    ),
  );
  glyphGeo.setAttribute(
    'aKind',
    new THREE.Float32BufferAttribute(
      glyphs.map((g) => g.kind),
      1,
    ),
  );
  const glyphDim = new THREE.Float32BufferAttribute(new Float32Array(glyphs.length), 1);
  glyphGeo.setAttribute('aDim', glyphDim);
  const glyphMaterial = new THREE.ShaderMaterial({
    uniforms: {
      uAtlas: { value: glyphAtlas(colors.ink, colors.ground) },
      uGround: { value: colors.ground },
      uDim: { value: 0.85 },
      uSize: { value: 17 * renderer.getPixelRatio() },
    },
    vertexShader: GLYPH_VERTEX,
    fragmentShader: GLYPH_FRAGMENT,
    depthTest: false,
  });
  const glyphPoints = new THREE.Points(glyphGeo, glyphMaterial);
  glyphPoints.renderOrder = 2;
  glyphPoints.frustumCulled = false;
  scene.add(glyphPoints);

  // Floor: a filled plate per holder; the group without a holder has no ground, only a dashed edge.
  const pickPlates: THREE.Mesh[] = [];
  for (const plate of plates) {
    const loose = plate.holder.kind === 'none';
    if (!loose) {
      const fill = new THREE.Mesh(
        new THREE.PlaneGeometry(plate.w, plate.d),
        new THREE.MeshBasicMaterial({ color: colors.plate }),
      );
      fill.rotation.x = -Math.PI / 2;
      fill.position.set(plate.x + plate.w / 2, -0.02, plate.z + plate.d / 2);
      scene.add(fill);
    }
    const edge: number[] = [];
    rect(edge, plate.x, plate.z, plate.x + plate.w, plate.z + plate.d, 0);
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(edge, 3));
    const outline = new THREE.LineSegments(
      geo,
      loose
        ? new THREE.LineDashedMaterial({ color: colors.quiet, dashSize: 0.8, gapSize: 0.6 })
        : new THREE.LineBasicMaterial({ color: colors.plateLine }),
    );
    if (loose) outline.computeLineDistances();
    scene.add(outline);
    const hit = new THREE.Mesh(new THREE.PlaneGeometry(plate.w, plate.d));
    hit.rotation.x = -Math.PI / 2;
    hit.position.set(plate.x + plate.w / 2, 0, plate.z + plate.d / 2);
    hit.updateMatrixWorld();
    hit.userData.holder = plate.holder.key;
    pickPlates.push(hit);
  }

  const pickPlots = plots.map((plot) => {
    const hit = new THREE.Mesh(new THREE.BoxGeometry(plot.w + 0.6, plot.top, plot.d + 0.6));
    hit.position.set(plot.x + plot.w / 2, plot.top / 2, plot.z + plot.d / 2);
    hit.updateMatrixWorld();
    hit.userData.key = plot.src.key;
    return hit;
  });
  const plotByKey = new Map(plots.map((p) => [p.src.key, p]));

  const overlay = new THREE.LineSegments(
    new THREE.BufferGeometry(),
    new THREE.LineBasicMaterial({ color: colors.accent }),
  );
  const patch = new THREE.Mesh(
    new THREE.BufferGeometry(),
    new THREE.MeshBasicMaterial({ color: colors.accent, transparent: true, opacity: 0.16 }),
  );
  scene.add(overlay, patch);

  // Holder labels: one line per plate at its front left corner, placed in screen space after every render.
  const labels = plates.map((plate) => {
    const node = document.createElement('p');
    node.className = 'plate-label';
    node.textContent = options.holderLabel(plate.holder);
    options.labelHost.append(node);
    return { node, at: new THREE.Vector3(plate.x, 0, plate.z + plate.d) };
  });

  const outlinePts = [
    ...plates.flatMap((p) => [
      [p.x, 0, p.z],
      [p.x + p.w, 0, p.z],
      [p.x, 0, p.z + p.d],
      [p.x + p.w, 0, p.z + p.d],
    ]),
    ...plots.flatMap((p) => [
      [p.x, p.top + 1, p.z],
      [p.x + p.w, p.top + 1, p.z],
      [p.x, p.top + 1, p.z + p.d],
      [p.x + p.w, p.top + 1, p.z + p.d],
    ]),
  ].map(([x, y, z]) => new THREE.Vector3(x, y, z));
  if (!outlinePts.length) outlinePts.push(new THREE.Vector3(0, 0, 0), new THREE.Vector3(20, 0, 20));
  const sphere = new THREE.Box3().setFromPoints(outlinePts).getBoundingSphere(new THREE.Sphere());
  const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, sphere.radius * 20 + 10);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.copy(sphere.center);
  camera.position
    .copy(sphere.center)
    .add(
      new THREE.Vector3().setFromSphericalCoords(
        sphere.radius * 6 + 5,
        THREE.MathUtils.degToRad(polar),
        THREE.MathUtils.degToRad(azimuth),
      ),
    );
  controls.screenSpacePanning = true;
  controls.maxPolarAngle = THREE.MathUtils.degToRad(86);
  controls.minZoom = 0.4;
  controls.maxZoom = 16;
  const motion = () => {
    controls.enableDamping = !reduced.matches;
  };
  motion();
  reduced.addEventListener('change', motion);

  const v = new THREE.Vector3();
  const placeLabels = () => {
    const r = renderer.domElement.getBoundingClientRect();
    const h = options.labelHost.getBoundingClientRect();
    // Each label at the front left corner of its plate: below it, else above it, else further down or up, whichever
    // first overlaps no label placed before and stays inside the figure, so neighbouring names never print over each
    // other or vanish at the edge.
    const placed: { x0: number; x1: number; y0: number; y1: number }[] = [];
    const spots = labels.map((l) => {
      v.copy(l.at).project(camera);
      return { l, x: r.left - h.left + ((v.x + 1) / 2) * r.width, y: r.top - h.top + ((1 - v.y) / 2) * r.height };
    });
    spots.sort((a, b) => a.y - b.y || a.x - b.x);
    for (const { l, x: x0, y: corner } of spots) {
      const w = l.node.offsetWidth;
      const lh = l.node.offsetHeight || 16;
      const x = Math.min(Math.max(x0, 4), Math.max(h.width - w - 4, 4));
      const free = (y: number) =>
        y >= 0 && y + lh <= h.height && !placed.some((p) => x < p.x1 && x + w > p.x0 && y < p.y1 && y + lh > p.y0);
      const tries = [0, 1, 2, 3].flatMap((k) => [corner + 4 + k * lh, corner - 4 - (k + 1) * lh]);
      const y = tries.find(free) ?? corner + 4;
      placed.push({ x0: x, x1: x + w, y0: y, y1: y + lh });
      l.node.style.translate = `${Math.round(x)}px ${Math.round(y)}px`;
    }
  };

  let raf = 0;
  let interacting = false;
  const frame = () => {
    raf = 0;
    const moved = controls.update();
    renderer.render(scene, camera);
    placeLabels();
    if (moved || interacting) request();
  };
  const request = () => {
    if (!raf) raf = requestAnimationFrame(frame);
  };
  controls.addEventListener('change', request);
  controls.addEventListener('start', () => {
    interacting = true;
    request();
  });
  controls.addEventListener('end', () => {
    interacting = false;
    request();
  });

  // Fit the outline as the camera sees it; the top inset leaves room for the legend that floats over the scene.
  const fit = () => {
    const { clientWidth: w, clientHeight: h } = host;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    const inset = Number.parseFloat(getComputedStyle(host).getPropertyValue('--scene-inset-top')) || 0;
    camera.lookAt(controls.target);
    camera.updateMatrixWorld();
    const view = new THREE.Box3().setFromPoints(
      outlinePts.map((p) => p.clone().applyMatrix4(camera.matrixWorldInverse)),
    );
    const mid = view.getCenter(new THREE.Vector3());
    let hw = (view.max.x - view.min.x) / 2;
    let hh = (view.max.y - view.min.y) / 2;
    // Below the picture one row stays free for the names of the front plates, above it the inset for the legend.
    const below = 28;
    const usable = Math.max(h - inset - below, h * 0.5);
    const a = w / usable;
    if (hw / hh > a) hh = hw / a;
    else hw = hh * a;
    hw *= 1.06;
    hh *= 1.06;
    // The frustum reaches past the picture by inset and label row, so only the centring moves the camera, which keeps
    // fit() idempotent under repeated resizes.
    const perPx = (hh * 2) / usable;
    const shift = new THREE.Vector3(mid.x, mid.y, 0).applyQuaternion(camera.quaternion);
    camera.position.add(shift);
    controls.target.add(shift);
    camera.left = -hw;
    camera.right = hw;
    camera.top = hh + inset * perPx;
    camera.bottom = -hh - below * perPx;
    camera.updateProjectionMatrix();
    request();
  };
  fit();
  controls.update();
  controls.saveState();
  const observer = new ResizeObserver(fit);
  observer.observe(host);

  const ray = new THREE.Raycaster();
  const ndc = new THREE.Vector2();
  const hitAt = (event: PointerEvent): Hit => {
    const r = renderer.domElement.getBoundingClientRect();
    ndc.set(((event.clientX - r.left) / r.width) * 2 - 1, -((event.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ndc, camera);
    const plot = ray.intersectObjects(pickPlots, false)[0];
    if (plot) return { key: plot.object.userData.key as string, holder: null };
    const plate = ray.intersectObjects(pickPlates, false)[0];
    return { key: null, holder: plate ? (plate.object.userData.holder as string) : null };
  };
  let down: { x: number; y: number } | null = null;
  renderer.domElement.addEventListener('pointerdown', (e) => {
    down = { x: e.clientX, y: e.clientY };
  });
  renderer.domElement.addEventListener('pointerup', (e) => {
    if (down && Math.hypot(e.clientX - down.x, e.clientY - down.y) < 5) onPick(hitAt(e));
    down = null;
  });
  renderer.domElement.addEventListener('pointermove', (e) => {
    if (e.buttons) return;
    onHover(hitAt(e));
  });
  renderer.domElement.addEventListener('pointerleave', () => onHover({ key: null, holder: null }));

  const dimmedCols = new Set<string>();
  const hiddenCols = new Set<string>();
  const spherical = new THREE.Spherical();
  const offset = new THREE.Vector3();
  return {
    setFilter(f) {
      const off = (col: Column, plot: Plot) =>
        (f.holder !== null && plot.src.holder !== f.holder) ||
        (f.sources !== null && !f.sources.has(plot.src.key)) ||
        (f.state !== null && !col.survey.has(f.state)) ||
        (f.status !== null && col.status !== f.status) ||
        (f.producer !== null && col.producer !== f.producer);
      const hidden = (col: Column) => col.status === 'rejected' && f.status !== 'rejected';
      dimmedCols.clear();
      hiddenCols.clear();
      for (const plot of plots) {
        for (const c of plot.cols) {
          if (hidden(c.col)) hiddenCols.add(c.col.key);
          else if (off(c.col, plot)) dimmedCols.add(c.col.key);
        }
      }
      const level = (col: Column) => (hiddenCols.has(col.key) ? 2 : dimmedCols.has(col.key) ? 1 : 0);
      inst.forEach((it, i) => {
        dimA.setX(i, level(it.col));
      });
      dimA.needsUpdate = true;
      lineSegs.forEach((s, i) => {
        const c = level(s.col) === 1 ? colors.ink.clone().lerp(colors.ground, 0.85) : colors.ink;
        for (let k = 0; k < 2; k += 1) lineCol.set([c.r, c.g, c.b], i * 6 + k * 3);
      });
      (lineGeo.getAttribute('color') as THREE.BufferAttribute).needsUpdate = true;
      glyphs.forEach((g, i) => {
        glyphDim.setX(i, level(g.col));
      });
      glyphDim.needsUpdate = true;
      request();
    },
    highlight(keys) {
      const seg: number[] = [];
      const tri: number[] = [];
      for (const key of keys) {
        const p = plotByKey.get(key);
        if (!p) continue;
        const [x0, z0, x1, z1] = [p.x - 0.4, p.z - 0.4, p.x + p.w + 0.4, p.z + p.d + 0.4];
        boxEdges(seg, x0, 0, z0, x1, p.top + 0.3, z1);
        tri.push(x0, 0.005, z0, x1, 0.005, z1, x1, 0.005, z0, x0, 0.005, z0, x0, 0.005, z1, x1, 0.005, z1);
      }
      overlay.geometry.setAttribute('position', new THREE.Float32BufferAttribute(seg, 3));
      patch.geometry.setAttribute('position', new THREE.Float32BufferAttribute(tri, 3));
      request();
    },
    orbit(dTheta, dPhi) {
      offset.copy(camera.position).sub(controls.target);
      spherical.setFromVector3(offset);
      spherical.theta += dTheta;
      spherical.phi = THREE.MathUtils.clamp(spherical.phi + dPhi, 0.05, controls.maxPolarAngle);
      camera.position.copy(controls.target).add(offset.setFromSpherical(spherical));
      camera.lookAt(controls.target);
      controls.update();
      request();
    },
    zoom(factor) {
      camera.zoom = THREE.MathUtils.clamp(camera.zoom * factor, controls.minZoom, controls.maxZoom);
      camera.updateProjectionMatrix();
      request();
    },
    reset() {
      controls.reset();
      fit();
    },
    screenPoint(key) {
      const p = plotByKey.get(key);
      if (!p) return null;
      const pt = new THREE.Vector3(p.x + p.w / 2, p.top / 3, p.z + p.d / 2).project(camera);
      const r = renderer.domElement.getBoundingClientRect();
      return { x: r.left + ((pt.x + 1) / 2) * r.width, y: r.top + ((1 - pt.y) / 2) * r.height };
    },
    summary() {
      const cols: SceneSummary['columns'] = {};
      for (const plot of plots) {
        for (const c of plot.cols) {
          cols[c.col.key] = {
            source: plot.src.key,
            holder: plot.src.holder,
            solid: 0,
            hollow: 0,
            capLayers: 0,
            frame: false,
            slot: null,
            step: c.col.step,
            texture: textureOf(c.col.status),
            plateTexture: null,
            glyph: null,
            hidden: hiddenCols.has(c.col.key),
            dimmed: dimmedCols.has(c.col.key),
          };
        }
      }
      let marks = 0;
      const dotted = new Map<string, number>();
      for (const it of inst) {
        const c = cols[it.col.key];
        if (!c) continue;
        if (it.style === STYLE.plate) c.plateTexture = TEXTURE_NAMES[it.tex] ?? null;
        else if (it.style === STYLE.dotted) dotted.set(it.col.key, (dotted.get(it.col.key) ?? 0) + 1);
        else {
          marks += 1;
          if (it.style === STYLE.solid) c.solid += it.weight;
          else c.hollow += it.weight;
        }
      }
      for (const [key, count] of dotted) {
        const c = cols[key];
        if (c) c.capLayers = count / PER_LAYER;
      }
      for (const s of lineSegs) {
        const c = cols[s.col.key];
        if (!c) continue;
        if (s.col.frame) c.frame = true;
        if (s.col.slot) c.slot = s.col.slot;
      }
      for (const g of glyphs) {
        const c = cols[g.col.key];
        if (c) c.glyph = g.kind;
      }
      const platesOut: SceneSummary['plates'] = {};
      for (const p of plates) {
        platesOut[p.holder.key] = { placed: p.placed, plots: p.plots.length, floor: p.holder.kind !== 'none' };
      }
      return { marks, columns: cols, plates: platesOut };
    },
    dispose() {
      observer.disconnect();
      controls.dispose();
      renderer.dispose();
      renderer.domElement.remove();
      for (const l of labels) l.node.remove();
    },
  };
}
