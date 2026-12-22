// asphalt for the road ribbon (UV = metres across / along) and the forecourt (mode 1, world metres)
shader_type spatial;
render_mode diffuse_burley;
uniform sampler2D noise_tex : repeat_enable, filter_linear_mipmap_anisotropic;
uniform int mode = 0;
uniform float wet = 0.0;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float line(float x, float w) { float a = fwidth(x) * 0.7 + 0.003; return smoothstep(w * 0.5 + a, w * 0.5 - a, abs(x)); }
void fragment() {
	vec2 p = wp.xz; vec4 a = texture(noise_tex, p / 0.55), b = texture(noise_tex, p / 3.7), c = texture(noise_tex, p / 29.0), g = texture(noise_tex, p / 0.17);
	float agg = g.b * 0.6 + a.b * 0.4;
	vec3 col = vec3(0.052, 0.053, 0.056) * (0.62 + 0.76 * agg) * (0.80 + 0.40 * b.r) * (0.85 + 0.3 * c.g); float r = 0.86; float paint = 0.0;
	// cracks sealed with bitumen
	float cr = abs(texture(noise_tex, p / 21.0).r - 0.5) + abs(b.g - 0.5) * 0.10; float crk = smoothstep(0.0075, 0.003, cr) * step(0.52, c.r); col = mix(col, vec3(0.014), crk * 0.85); r = mix(r, 0.55, crk);
	if (mode == 0) {
		float u = UV.x, v = UV.y; float au = abs(u);
		col *= 1.0 - 0.16 * exp(-pow((au - 1.05) / 0.42, 2.0)) - 0.16 * exp(-pow((au - 2.75) / 0.42, 2.0));
		paint = line(au - 3.55, 0.13); paint = max(paint, line(u, 0.13) * smoothstep(3.02, 2.98, mod(v, 9.0)));
		float gr = smoothstep(4.0, 4.12, au + (a.r - 0.5) * 0.35 + (b.r - 0.5) * 0.4);
		col = mix(col, mix(vec3(0.15, 0.135, 0.115), vec3(0.27, 0.25, 0.22), a.b) * (0.55 + 0.8 * g.b), gr); paint *= 1.0 - gr; r = mix(r, 0.95, gr);
	} else {
		vec2 q = p - vec2(-12.0, 0.0);
		if (q.x < -8.0 && q.x > -14.2 && abs(p.y) < 21.05) paint = line(mod(p.y + 1.4, 2.8) - 1.4, 0.10);
		if (abs(p.y) < 21.05) paint = max(paint, line(q.x + 14.2, 0.10));
		if (abs(p.x - 25.4) < 0.25 && abs(p.y) < 29.0) paint = max(paint, line(p.x - 25.4, 0.16) * step(9.0, abs(p.y)));
		vec2 j = abs(mod(p + 5.0, 10.0) - 5.0); col *= 1.0 - 0.5 * smoothstep(0.012, 0.004, 5.0 - max(j.x, j.y));
	}
	float worn = smoothstep(0.30, 0.52, agg * 0.55 + b.g * 0.5); paint *= 0.55 + 0.45 * worn; col = mix(col, vec3(0.56, 0.56, 0.54) * (0.8 + 0.3 * a.r), paint); r = mix(r, 0.62, paint);
	vec2 dn = vec2(texture(noise_tex, p / 0.17 + vec2(0.006, 0)).b - g.b, texture(noise_tex, p / 0.17 + vec2(0, 0.006)).b - g.b); float fade = smoothstep(13.0, 1.5, length(VERTEX));
	float pud = wet * smoothstep(0.47, 0.60, b.r * 0.35 + c.r * 0.65);
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz + vec3(-dn.x, 0.0, -dn.y) * 0.85 * fade * (1.0 - pud));
	if (wet > 0.0) { vec2 rq = p * 3.2; vec2 id = floor(rq); float h = fract(sin(dot(id, vec2(12.9898, 78.233))) * 43758.5453); float t = fract(TIME * 1.3 + h); vec2 o = fract(rq) - 0.5; float dd = length(o); n.xz += normalize(o + 0.0001) * sin((dd - t * 0.5) * 60.0) * smoothstep(0.08, 0.0, abs(dd - t * 0.5)) * (1.0 - t) * 0.20 * pud * step(0.4, h); n = normalize(n); }
	col *= mix(1.0, 0.45, wet); r = mix(r, mix(0.34, 0.035, pud), wet);
	ALBEDO = col; ROUGHNESS = r; SPECULAR = mix(0.30, 0.5, wet); NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
}
