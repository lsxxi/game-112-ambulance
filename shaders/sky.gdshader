shader_type sky;
uniform vec3 zenith = vec3(0.10, 0.24, 0.52);
uniform vec3 horizon = vec3(0.58, 0.70, 0.82);
uniform vec3 ground = vec3(0.16, 0.17, 0.13);
uniform vec3 sun_col = vec3(1.0, 0.93, 0.80);
uniform vec3 sun_dir = vec3(0.4, 0.6, 0.5);
uniform vec3 cloud_lit = vec3(1.0, 0.98, 0.95);
uniform vec3 cloud_dark = vec3(0.50, 0.56, 0.64);
uniform float cover = 0.48;
uniform float energy = 1.0;
uniform float stars = 0.0;
uniform float disk = 40.0;
uniform sampler2D noise_tex : repeat_enable, filter_linear_mipmap;
float fbm(vec2 p) { return textureLod(noise_tex, p, 0.0).r * 0.60 + textureLod(noise_tex, p * 2.7 + 0.31, 0.0).g * 0.27 + textureLod(noise_tex, p * 7.1, 0.0).b * 0.13; }
float h1(vec3 p) { p = fract(p * 0.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
void sky() {
	vec3 d = EYEDIR; float up = max(d.y, 0.0); float s = max(dot(d, normalize(sun_dir)), 0.0);
	vec3 c = mix(horizon, zenith, 1.0 - exp(-up * 3.6));
	c += sun_col * (pow(s, 6.0) * 0.10 + pow(s, 90.0) * 0.35) ;
	if (d.y > 0.012) {
		vec2 uv = d.xz / (d.y + 0.16) * 0.105 + vec2(TIME * 0.00035, 0.0);
		float n = fbm(uv); float k = smoothstep(1.0 - cover, 1.0 - cover + 0.16, n);
		float l = fbm(uv + normalize(sun_dir).xz * 0.014); float sh = clamp(0.62 + (n - l) * 3.2 - (n - (1.0 - cover)) * 0.9, 0.0, 1.0);
		vec3 cl = mix(cloud_dark, cloud_lit, sh) + sun_col * pow(s, 8.0) * 0.35;
		c = mix(c, cl, k * smoothstep(0.012, 0.16, d.y) * 0.92);
		if (stars > 0.0) { vec3 q = d * 330.0; float r = h1(floor(q)); c += vec3(stars) * step(0.9972, r) * smoothstep(0.50, 0.05, length(fract(q) - 0.5)) * (1.0 - k) * (0.4 + 0.6 * fract(r * 991.0)); }
	}
	if (d.y < 0.0) c = mix(horizon * 0.85, ground, smoothstep(0.0, -0.10, d.y));
	if (!AT_CUBEMAP_PASS) c += sun_col * disk * smoothstep(0.99988, 0.99996, s);
	COLOR = c * energy;
}
