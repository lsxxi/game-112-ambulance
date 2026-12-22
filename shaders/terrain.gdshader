shader_type spatial;
render_mode diffuse_burley;
uniform sampler2D height_tex : filter_linear, repeat_disable;
uniform sampler2D mask_tex : filter_linear_mipmap, repeat_disable;
uniform sampler2D noise_tex : repeat_enable, filter_linear_mipmap_anisotropic;
uniform float wet = 0.0;
varying vec3 wp;
const float HALF = 512.0;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float ht(vec2 p) { return textureLod(height_tex, (p + HALF + 1.0) / 1026.0, 0.0).r; }
void fragment() {
	vec2 p = wp.xz; const float e = 2.0;
	vec3 n = normalize(vec3(ht(p - vec2(e, 0)) - ht(p + vec2(e, 0)), 2.0 * e, ht(p - vec2(0, e)) - ht(p + vec2(0, e))));
	vec3 m = texture(mask_tex, (p + HALF + 1.0) / 1026.0).rgb;
	vec4 a = texture(noise_tex, p / 47.0), b = texture(noise_tex, p / 6.3), c = texture(noise_tex, p / 1.35), f = texture(noise_tex, p / 173.0);
	vec3 g = mix(vec3(0.050, 0.078, 0.020), vec3(0.120, 0.128, 0.040), smoothstep(0.30, 0.72, a.r * 0.55 + f.g * 0.45));
	g = mix(g, vec3(0.175, 0.150, 0.065), smoothstep(0.56, 0.80, f.r * 0.6 + b.r * 0.4) * 0.6); g *= 0.55 + 0.9 * (b.g * 0.45 + c.b * 0.55);
	g = mix(g, g * vec3(0.55, 0.60, 0.50), m.b * 0.7);
	vec3 d = mix(vec3(0.150, 0.105, 0.066), vec3(0.235, 0.180, 0.120), b.r) * (0.60 + 0.8 * c.g);
	float dk = smoothstep(0.30, 0.62, m.g + (c.r - 0.5) * 0.55 + (b.g - 0.5) * 0.35);
	vec3 rock = mix(vec3(0.16, 0.155, 0.145), vec3(0.30, 0.285, 0.26), c.r) * (0.6 + 0.7 * b.b); float rk = smoothstep(0.80, 0.70, n.y + (b.r - 0.5) * 0.12);
	vec3 col = mix(mix(g, d, dk), rock, rk);
	vec3 t = vec3(texture(noise_tex, p / 1.35 + vec2(0.004, 0)).g - c.g, 0.0, texture(noise_tex, p / 1.35 + vec2(0, 0.004)).g - c.g) * mix(2.2, 4.0, dk);
	float fade = smoothstep(90.0, 10.0, length(VERTEX)); n = normalize(n - t * fade);
	col *= mix(1.0, 0.55, wet); 
	ALBEDO = col; NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz); ROUGHNESS = mix(0.95, 0.55, wet * dk); SPECULAR = 0.18;
}
