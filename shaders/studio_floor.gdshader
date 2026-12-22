// white sweep: pure white except for the soft contact shadow of the car
shader_type spatial;
render_mode unshaded, shadows_disabled;
uniform vec3 centre = vec3(0.0, 0.0, 1.8325);          // half way between the axles
uniform float yaw = 0.0;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float rb(vec2 p, vec2 b, float r) { vec2 q = abs(p) - b + r; return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r; }
void fragment() {
	vec2 p = wp.xz - centre.xz; float c = cos(yaw), s = sin(yaw); p = vec2(c * p.x - s * p.y, s * p.x + c * p.y);
	float d = rb(p - vec2(0.0, 0.2), vec2(0.92, 2.80), 0.35); float sh = 0.80 * smoothstep(0.42, -0.45, d) + 0.10 * smoothstep(1.6, 0.0, d);
	for (int i = 0; i < 4; i++) { vec2 w = vec2(i % 2 == 0 ? -0.845 : 0.845, i < 2 ? -1.8325 : 1.8325); sh = max(sh, 0.93 * smoothstep(0.14, -0.05, rb(p - w, vec2(0.11, 0.13), 0.04))); }
	ALBEDO = vec3(1.0 - sh);
}
