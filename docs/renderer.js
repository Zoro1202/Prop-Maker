// Orthographic, +Y up, −Z front. Only the authored polygon boundaries get ink.
const vertexShader = `#version 300 es
layout(location=0) in vec3 position;
layout(location=1) in vec3 normal;
layout(location=2) in vec3 color;
layout(location=3) in vec3 edges;
uniform mat3 view;
uniform vec3 scale;
uniform vec3 offset;
out vec3 n;
out vec3 base;
out vec3 barycentric;
flat out vec3 boundary;

void main() {
    gl_Position = vec4((view * position) * scale + offset, 1.);
    n = view * normal;
    base = color;
    barycentric = vec3(0.);
    barycentric[gl_VertexID % 3] = 1.;
    boundary = edges;
}`;

const fragmentShader = `#version 300 es
precision highp float;
in vec3 n;
in vec3 base;
in vec3 barycentric;
flat in vec3 boundary;
uniform int mode;
uniform float density;
out vec4 pixel;

void main() {
    vec3 N = normalize(n);
    vec3 key = normalize(vec3(-.52, .74, .61));
    vec3 fill = normalize(vec3(.86, .28, .36));
    vec3 light = vec3(.48, .51, .56) + .13 * N.y
        + vec3(.60, .56, .50) * max(0., dot(N, key))
        + vec3(.25, .27, .29) * max(0., dot(N, fill));
    float specular = pow(max(0., dot(N, normalize(key + vec3(0.,0.,1.)))), 36.);
    float rim = pow(1. - clamp(N.z, 0., 1.), 3.) * max(0., N.y + .35);
    vec3 paint = mode == 0 ? base : mode == 1 ? vec3(.79,.85,.87) : vec3(.59,.68,.73);
    vec3 shaded = paint * light + (mode == 0 ? .22 : .07) * specular
        + vec3(.20,.24,.28) * rim;

    if (mode != 0) {
        // Perpendicular edge distance in pixels keeps stroke widths stable at any zoom.
        vec3 dx = dFdx(barycentric), dy = dFdy(barycentric);
        vec3 distance = barycentric / max(sqrt(dx * dx + dy * dy), vec3(1e-8));
        vec3 width = vec3(.47);
        if (mode == 2) width = mix(vec3(.36), vec3(1.05), step(1.5, boundary));
        vec3 ink = step(.5, boundary) *
            (1. - smoothstep(vec3(-.55), vec3(.55), distance - width * density));
        shaded = mix(shaded, vec3(.075,.12,.15), max(ink.x, max(ink.y,ink.z)));
        if (mode == 2) {
            vec3 seam = ink * step(1.5, boundary);
            shaded = mix(shaded, vec3(255.,139.,76.) / 255., max(seam.x, max(seam.y,seam.z)));
        }
    }
    pixel = vec4(shaded, 1.);
}`;

function createProgram(gl) {
    const program = gl.createProgram();
    for (const [type, source] of [[gl.VERTEX_SHADER, vertexShader], [gl.FRAGMENT_SHADER, fragmentShader]]) {
        const shader = gl.createShader(type);
        gl.shaderSource(shader, source);
        gl.compileShader(shader);
        if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
            const error = gl.getShaderInfoLog(shader);
            gl.deleteShader(shader);
            gl.deleteProgram(program);
            throw new Error(error);
        }
        gl.attachShader(program, shader);
        gl.deleteShader(shader);
    }
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
        const error = gl.getProgramInfoLog(program);
        gl.deleteProgram(program);
        throw new Error(error);
    }
    return program;
}

function unit(x, y, z) {
    const length = Math.hypot(x, y, z) || 1;
    return [x / length, y / length, z / length];
}

function faceNormal(points, face) {
    // Newell's method also handles n-gons with collinear vertices.
    let x = 0, y = 0, z = 0, a = face.at(-1) * 3;
    for (const index of face) {
        const b = index * 3;
        x += (points[a+1] - points[b+1]) * (points[a+2] + points[b+2]);
        y += (points[a+2] - points[b+2]) * (points[a] + points[b]);
        z += (points[a] - points[b]) * (points[a+1] + points[b+1]);
        a = b;
    }
    return unit(x, y, z);
}

function dot(a, b) {
    return a[0]*b[0] + a[1]*b[1] + a[2]*b[2];
}

function cornerNormal(normal, adjacent) {
    let x = 0, y = 0, z = 0;
    for (const other of adjacent) {
        // Match the sharp-edge threshold used by the Blender exporter.
        if (dot(normal, other) < .66) continue;
        x += other[0];
        y += other[1];
        z += other[2];
    }
    return unit(x, y, z);
}

function triangles(data) {
    const {positions, faces, vertices, colors, materials, smooth} = data;
    const normals = faces.map(face => faceNormal(positions, face));
    const adjacent = Array.from({length: vertices}, () => []);
    faces.forEach((face, i) => {
        if (smooth[i]) for (const v of face) adjacent[v].push(normals[i]);
    });
    const seams = new Set(data.seams.map(([a, b]) => a * vertices + b));
    const edge = (a, b) => seams.has(Math.min(a,b) * vertices + Math.max(a,b)) ? 2 : 1;
    const result = new Float32Array(data.triangles * 3 * 12);
    let cursor = 0;
    faces.forEach((face, i) => {
        const normal = normals[i];
        const color = colors[materials[i]].map(c => c / 255);
        // All larger caps are convex. For a concave quad, fan from the reflex corner.
        if (face.length === 4 && (dot(faceNormal(positions, [face[0],face[1],face[2]]), normal) < 0 ||
                                  dot(faceNormal(positions, [face[0],face[2],face[3]]), normal) < 0)) {
            face = [face[1],face[2],face[3],face[0]];
        }
        const corners = smooth[i] && face.map(v => cornerNormal(normal, adjacent[v]));
        for (let j = 2; j < face.length; j++) {
            const a = face[0], b = face[j-1], c = face[j];
            // Each entry identifies the edge opposite that triangle corner.
            const edges = [edge(b,c), j === face.length-1 ? edge(c,a) : 0, j === 2 ? edge(a,b) : 0];
            for (const k of [0, j-1, j]) {
                const p = 3 * face[k];
                result[cursor++] = positions[p];
                result[cursor++] = positions[p+1];
                result[cursor++] = positions[p+2];
                result.set(corners ? corners[k] : normal, cursor);
                result.set(color, cursor + 3);
                result.set(edges, cursor + 6);
                cursor += 9;
            }
        }
    });
    return result;
}

export class MeshView {
    constructor(canvas) {
        const gl = canvas.getContext("webgl2", {antialias: true, alpha: false});
        if (!gl) throw new Error("WebGL 2 is unavailable");
        this.gl = gl;
        this.program = createProgram(gl);
        this.uniforms = {};
        for (const name of ["view", "scale", "offset", "mode", "density"]) {
            this.uniforms[name] = gl.getUniformLocation(this.program, name);
        }
        gl.clearColor(41/255, 48/255, 55/255, 1);
        gl.enable(gl.DEPTH_TEST);
        gl.enable(gl.CULL_FACE);
        gl.frontFace(gl.CW);
    }

    setMesh(data) {
        const gl = this.gl;
        const buffer = triangles(data);
        if (this.buffer) gl.deleteBuffer(this.buffer);
        this.buffer = gl.createBuffer();
        gl.bindBuffer(gl.ARRAY_BUFFER, this.buffer);
        gl.bufferData(gl.ARRAY_BUFFER, buffer, gl.STATIC_DRAW);
        for (let i = 0; i < 4; i++) {
            gl.enableVertexAttribArray(i);
            gl.vertexAttribPointer(i, 3, gl.FLOAT, false, 48, 12 * i);
        }
        this.count = buffer.length / 12;
        this.positions = data.positions;
    }

    draw({yaw = 0, tilt = 0, zoom = 1, panX = 0, panY = 0, mode = "solid"} = {}) {
        const {gl, positions, uniforms} = this;
        const canvas = gl.canvas;
        const density = Math.min(2, Math.max(1, window.devicePixelRatio || 1));
        const w = Math.round(canvas.clientWidth * density);
        const h = Math.round(canvas.clientHeight * density);
        if (!w || !h || !positions) return;
        if (canvas.width !== w || canvas.height !== h) {
            canvas.width = w;
            canvas.height = h;
        }

        const a = yaw * Math.PI / 180, b = tilt * Math.PI / 180;
        const ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b);
        // Fit actual projected vertices, including when a part extends past another.
        let left = Infinity, bottom = Infinity, far = Infinity;
        let right = -Infinity, top = -Infinity, near = -Infinity;
        for (let i = 0; i < positions.length; i += 3) {
            const x = positions[i], y = positions[i+1], z = positions[i+2];
            const depth = x * sa - z * ca;
            const u = x * ca + z * sa, v = y * cb - depth * sb, d = depth * cb + y * sb;
            left = Math.min(left, u);
            right = Math.max(right, u);
            bottom = Math.min(bottom, v);
            top = Math.max(top, v);
            far = Math.min(far, d);
            near = Math.max(near, d);
        }
        const fit = zoom * Math.min(.86 * w / (right - left), .81 * h / (top - bottom));
        const sx = 2 * fit / w, sy = 2 * fit / h, sz = -1.9 / (near - far);

        gl.viewport(0, 0, w, h);
        gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
        gl.useProgram(this.program);
        gl.uniformMatrix3fv(uniforms.view, false, [ca,-sa*sb,sa*cb, 0,cb,sb, sa,ca*sb,-ca*cb]);
        gl.uniform3f(uniforms.scale, sx, sy, sz);
        gl.uniform3f(uniforms.offset, 2 * panX - (left + right) * sx / 2,
                     -2 * panY - (bottom + top) * sy / 2, -(near + far) * sz / 2);
        gl.uniform1i(uniforms.mode, mode === "wire" ? 1 : mode === "seams" ? 2 : 0);
        gl.uniform1f(uniforms.density, density);
        gl.drawArrays(gl.TRIANGLES, 0, this.count);
    }
}
