// premultiplied glass: reflections stay at full strength while the pane only tints what is behind it
shader_type spatial;
render_mode blend_premul_alpha, cull_disabled, depth_draw_never, specular_schlick_ggx;
uniform vec3 tint = vec3(0.012, 0.018, 0.019);
uniform float opacity = 0.32;
uniform float rough = 0.02;
uniform float spec = 0.42;
uniform float wet = 0.0;
uniform int wipers = 0;                    // 0 none, 1 windscreen, 2 rear screen
uniform vec3 wpiv[2];
uniform vec3 wref[2];
uniform vec3 wax[2];
uniform vec2 wlen[2];
uniform float wmax[2];
uniform float wphase = 0.0;                // 0..1 one full stroke (up+down)
uniform float wperiod = 1.2;
uniform float wactive = 0.0;
uniform bool film = false;                 // printed on the dark privacy glass
uniform sampler2D livery : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 face = vec3(0.0);
uniform vec3 red_col = vec3(0.47, 0.0085, 0.0100);
uniform vec3 teal_col = vec3(0.012, 0.36, 0.31);
varying vec3 lp;
varying vec3 ln;
vec3 h3(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.xxy + p.yxx) * p.zyx); }
void vertex() { lp = VERTEX; ln = NORMAL; }
float since(vec3 p) {
	float best = 1000.0;
	for (int i = 0; i < (wipers == 1 ? 2 : wipers == 2 ? 1 : 0); i++) {
		vec3 d = p - wpiv[i]; d -= wax[i] * dot(d, wax[i]); float l = length(d); if (l < wlen[i].x || l > wlen[i].y) continue;
		float a = atan(dot(cross(wref[i], d / l), wax[i]), dot(wref[i], d / l)) / wmax[i];
		if (a < -0.02 || a > 1.02) continue;
		// angle over the stroke is 0.5-0.5*cos(2*pi*phase)
		float u = acos(clamp(1.0 - 2.0 * a, -1.0, 1.0)) / 6.28318; float t1 = fract(wphase - u), t2 = fract(wphase - (1.0 - u));
		best = min(best, min(t1, t2) * wperiod);
	}
	return mix(1000.0, best, wactive) + 0.0;
}
void fragment() {
	vec3 n = NORMAL; float op = opacity; float haze = 0.0;
	if (wet > 0.0) {
		float dens = wet * (wipers > 0 ? clamp(since(lp) / 1.6, 0.0, 1.0) : 1.0);
		for (int k = 0; k < 2; k++) {
			float s = k == 0 ? 95.0 : 190.0; vec3 q = lp * s; vec3 id = floor(q); vec3 h = h3(id + float(k) * 7.0);
			float grow = fract(h.z + TIME * 0.12); vec3 o = fract(q) - 0.5 - (h - 0.5) * 0.45; float r = 0.30 * h.y * smoothstep(0.0, 0.2, grow);
			float d = length(o); if (h.x < dens * 0.55 && d < r) { n = normalize(n + (VIEW_MATRIX * MODEL_MATRIX * vec4(o / max(r, 0.01), 0.0)).xyz * 0.85); haze += 0.10; }
		}
	}
	float f = pow(1.0 - clamp(dot(n, VIEW), 0.0, 1.0), 5.0);
	ALBEDO = tint; ALPHA = clamp(op + haze + f * 0.6, 0.0, 1.0); ROUGHNESS = rough; METALLIC = 0.0; SPECULAR = spec; NORMAL = n;
	if (film && dot(ln, face) > 0.12 && dot(face, (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz - lp) > 0.0) { vec3 m = texture(livery, UV).rgb; float k = clamp(m.r + m.g, 0.0, 1.0); ALBEDO = mix(tint, mix(red_col, teal_col, m.g / max(k, 0.001)), k); ALPHA = max(ALPHA, k); ROUGHNESS = mix(rough, 0.25, k); }
}
