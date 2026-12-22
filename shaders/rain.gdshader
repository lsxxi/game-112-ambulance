shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform mat4 car_inv;
uniform vec3 tint = vec3(0.75, 0.80, 0.86);
varying vec3 wp;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; vec3 cam = INV_VIEW_MATRIX[3].xyz; vec3 up = normalize(vec3(-0.08, 1.0, -0.03)); vec3 s = normalize(cross(up, cam - o));
	wp = o + s * VERTEX.x + up * VERTEX.y; VERTEX = (inverse(MODEL_MATRIX) * vec4(wp, 1.0)).xyz;
}
void fragment() {
	vec3 q = (car_inv * vec4(wp, 1.0)).xyz; if (abs(q.x) < 0.92 && q.y < 1.68 && q.y > 0.0 && q.z > -1.0 && q.z < 2.2) discard;
	ALBEDO = tint; ALPHA = 0.20 * smoothstep(0.7, 2.2, length(VERTEX));
}
