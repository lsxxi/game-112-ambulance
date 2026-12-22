// white body paint under clear coat with the printed livery film (mask texture: R red, G turquoise, B handle dish)
shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
uniform vec3 col = vec3(0.47, 0.445, 0.385);
uniform vec3 flop = vec3(0.30, 0.285, 0.25);   // colour at grazing angles (flop)
uniform float metal = 0.62;
uniform float rough = 0.36;
uniform float flake = 0.10;
uniform float flake_scale = 2300.0;
uniform float ao_pow = 0.55;
uniform float ao_min = 0.0;
uniform bool film = false;
uniform sampler2D livery : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 face = vec3(0.0);          // the film sits only on surfaces looking this way
uniform vec3 red_col = vec3(0.47, 0.0085, 0.0100);
uniform vec3 teal_col = vec3(0.012, 0.36, 0.31);
uniform vec3 dish_col = vec3(0.42, 0.43, 0.44);
varying vec3 lp;
varying vec3 ln;
vec3 h3(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.xxy + p.yxx) * p.zyx); }
uniform float trim_x = 0.0;      // > 0: plastic sill trim on the cabin side of the door openings
varying vec3 tp;
void vertex() { tp = VERTEX; lp = VERTEX; ln = NORMAL; }
void fragment() {
	float ao = max(pow(clamp(COLOR.r, 0.0, 1.0), ao_pow), ao_min);
	float fw = max(length(dFdx(lp)), length(dFdy(lp)));
	vec3 fl = vec3(0.0); float spark = 0.0;
	for (int i = 0; i < 3; i++) {
		float s = flake_scale / pow(1.5, float(i)); float k = clamp(1.8 - fw * s * 1.1, 0.0, 1.0) * (i == 0 ? 1.0 : 0.5);
		if (k > 0.0) { vec3 h = h3(floor(lp * s) + float(i) * 17.0); fl += (h - 0.5) * k; spark += step(0.93, h.x) * k * 0.5; }
	}
	vec3 cn = NORMAL;
	float nv = clamp(dot(cn, VIEW), 0.0, 1.0);
	vec3 base = mix(flop, col, pow(nv, 0.75));
	base *= 1.0 + spark * 0.16;
	if (film && dot(ln, face) > 0.12) { vec3 m = texture(livery, UV).rgb; base = mix(base, red_col, m.r); base = mix(base, teal_col, m.g); base = mix(base, dish_col, m.b); }
	NORMAL = normalize(cn + (VIEW_MATRIX * MODEL_MATRIX * vec4(fl, 0.0)).xyz * flake);
	ALBEDO = base; METALLIC = metal; ROUGHNESS = rough; SPECULAR = 0.35 * mix(0.2, 1.0, ao);
	CLEARCOAT = 1.0; CLEARCOAT_ROUGHNESS = 0.02;
	AO = ao; AO_LIGHT_AFFECT = 0.2;
	float edge = smoothstep(0.22, 0.65, length(fwidth(cn))); CLEARCOAT = 0.55 - 0.45 * edge; ROUGHNESS = mix(rough, 0.8, edge); ALBEDO *= 1.0 - 0.93 * edge; SPECULAR *= 1.0 - edge; METALLIC *= 1.0 - edge;      // sub-pixel rolled edges read as a dark shut line, not as a bright one
	if (!FRONT_FACING) { ALBEDO = vec3(0.012); METALLIC = 0.0; ROUGHNESS = 0.8; CLEARCOAT = 0.0; SPECULAR = 0.1; }   // unlit back of the sheet metal
	if (abs(tp.x) < trim_x && tp.y < 0.75) { ALBEDO = vec3(0.013, 0.014, 0.016); METALLIC = 0.0; ROUGHNESS = 0.6; CLEARCOAT = 0.0; }
}
