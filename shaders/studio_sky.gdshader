// photo studio: the camera sees plain white, the paint sees soft boxes
shader_type sky;
float box(vec3 d, vec3 c, vec3 u, vec3 v, vec2 s, float soft) {
	float t = dot(d, c); if (t <= 0.0) return 0.0; vec3 p = d / t; vec2 q = abs(vec2(dot(p, u), dot(p, v))) - s;
	return smoothstep(soft, 0.0, max(q.x, q.y));
}
void sky() {
	if (AT_CUBEMAP_PASS) {
		float h = EYEDIR.y;
		float v = mix(0.55, 0.42, smoothstep(-0.2, 0.1, h)); v = mix(v, 0.62, smoothstep(0.05, 0.55, h));
		v += 1.7 * box(EYEDIR, vec3(0, 1, 0), vec3(1, 0, 0), vec3(0, 0, 1), vec2(0.45, 1.1), 0.25);
		v += 0.8 * box(EYEDIR, normalize(vec3(-1, 0.55, 0)), vec3(0, 0, 1), normalize(vec3(0.55, 1, 0)), vec2(1.2, 0.28), 0.18);
		v += 0.8 * box(EYEDIR, normalize(vec3(1, 0.55, 0)), vec3(0, 0, 1), normalize(vec3(-0.55, 1, 0)), vec2(1.2, 0.28), 0.18);
		v += 0.6 * box(EYEDIR, normalize(vec3(0, 0.45, -1)), vec3(1, 0, 0), vec3(0, 1, 0), vec2(0.9, 0.22), 0.2);
		v += 0.6 * box(EYEDIR, normalize(vec3(0, 0.45, 1)), vec3(1, 0, 0), vec3(0, 1, 0), vec2(0.9, 0.22), 0.2);
		v *= mix(1.0, 0.55, smoothstep(0.12, 0.0, abs(h - 0.02)));
		COLOR = vec3(v) * 0.80;
	} else COLOR = vec3(1.0);
}
