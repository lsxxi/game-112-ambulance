// every opaque non-paint part: baked occlusion, procedural grain, optional weave, switchable emission
shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
uniform vec3 col = vec3(0.5);
uniform float metal = 0.0;
uniform float rough = 0.5;
uniform float coat = 0.0;
uniform float grain = 0.0;
uniform float grain_scale = 900.0;
uniform float speck = 0.0;      // "Starkle" recycled plastic flecks
uniform float weave = 0.0;
uniform float pattern = 0.0;    // seat cloth: small interlocked chevrons (UV in 1/8 m)
uniform float ribs = 0.0;       // vertical optical ribs of lamp modules
uniform vec3 emis_col = vec3(1.0);
uniform float emis = 0.0;
uniform float ao_pow = 0.55;
uniform float ao_min = 0.0;
uniform float spec = 0.5;
uniform float amb = 1.0;          // share of the sky light that reaches a closed room
uniform float lip = -1.0;       // front skid: dark lower lip below this height
uniform float flex[12];          // wiper: offset along the spindle axis at 12 radii (keeps the rubber on the curved screen)
uniform vec2 flex_r = vec2(0.0);
uniform vec3 flex_ax = vec3(0.0);
varying vec3 lp;
varying vec3 ln;
float h1(vec3 p) { p = fract(p * 0.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
vec3 h3(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.xxy + p.yxx) * p.zyx); }
vec3 n3(vec3 p) {
	vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y),
		mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z);
}
void vertex() {
	lp = VERTEX; ln = NORMAL;
	if (flex_r.y > 0.0) {
		float r = length(VERTEX - flex_ax * dot(VERTEX, flex_ax)); float t = clamp((r - flex_r.x) / (flex_r.y - flex_r.x), 0.0, 1.0) * 11.0; int i = min(int(t), 10);
		VERTEX += flex_ax * mix(flex[i], flex[i + 1], t - float(i)) * clamp(r / flex_r.x, 0.0, 1.0);
	}
}
void fragment() {
	float ao = max(pow(clamp(COLOR.r, 0.0, 1.0), ao_pow), ao_min);
	vec3 c = col; vec3 n = NORMAL; float r = rough;
	float fw = max(length(dFdx(lp)), length(dFdy(lp)));
	if (grain > 0.0) {
		float k = clamp(1.6 - fw * grain_scale * 1.4, 0.0, 1.0);
		if (k > 0.0) { vec3 g = n3(lp * grain_scale) - 0.5; n = normalize(n + (VIEW_MATRIX * MODEL_MATRIX * vec4(g, 0.0)).xyz * grain * k); }
	}
	if (weave > 0.0) {
		vec3 an = abs(ln); vec2 q = an.y > max(an.x, an.z) ? lp.xz : (an.x > an.z ? lp.zy : lp.xy);
		q *= 420.0; float k = clamp(1.5 - fw * 420.0 * 1.2, 0.0, 1.0);
		float w = sin(q.x * 6.283) * sin(q.y * 6.283 + step(0.5, fract(q.x * 0.5)) * 3.14159);
		c *= 1.0 + w * 0.45 * weave * k;
	}
	if (pattern > 0.0) {
		vec2 q = UV * 10.5; float pw = max(length(dFdx(q)), length(dFdy(q))); float k = clamp(1.5 - pw * 1.3, 0.0, 1.0); float row = floor(q.x); float z = abs(fract(q.y + 0.5 * mod(row, 2.0)) - 0.5) * 2.0;
		float s = smoothstep(0.30, 0.42, abs(fract(q.x + z * 0.55) - 0.5)); float s2 = smoothstep(0.10, 0.02, abs(fract(q.y * 0.5) - 0.5)); c *= mix(1.0, mix(0.50, 1.75, s) * (1.0 - 0.35 * s2), k * pattern);
	}
	if (speck > 0.0) {
		vec3 q = lp * 330.0; vec3 id = floor(q); float s = h1(id); float d = length(fract(q) - 0.5 - (h3(id) - 0.5) * 0.4);
		float k = clamp(1.7 - fw * 330.0 * 0.9, 0.0, 1.0);
		c += vec3(0.16, 0.165, 0.17) * step(0.978, s) * smoothstep(0.42, 0.22, d) * speck * k;
	}
	if (ribs > 0.0) { float s = sin(lp.x * 900.0); n = normalize(n + (VIEW_MATRIX * MODEL_MATRIX * vec4(s * ribs, 0.0, 0.0, 0.0)).xyz); }
	if (lip > 0.0 && lp.z < -0.4) c *= mix(0.16, 1.0, smoothstep(lip - 0.002, lip + 0.002, lp.y + 0.05 * smoothstep(0.52, 0.60, abs(lp.x))));
	ALBEDO = c; METALLIC = metal; ROUGHNESS = r; NORMAL = n; SPECULAR = spec * mix(0.2, 1.0, ao);
	float edge = smoothstep(0.3, 1.0, length(fwidth(NORMAL)) * step(grain, 0.0)); ROUGHNESS = mix(r, 0.8, edge * 0.8);
	CLEARCOAT = coat * (1.0 - edge); CLEARCOAT_ROUGHNESS = 0.04;
	AO = ao * amb; AO_LIGHT_AFFECT = 0.0; ALBEDO *= mix(0.55, 1.0, ao);
	EMISSION = emis_col * emis;
}
