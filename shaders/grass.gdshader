// tufts live on a lattice that is wrapped around the camera
shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled, world_vertex_coords;
uniform sampler2D height_tex : filter_linear, repeat_disable;
uniform sampler2D mask_tex : filter_linear, repeat_disable;
uniform sampler2D noise_tex : repeat_enable, filter_linear;
uniform float area = 64.0;
uniform mat4 car_inv;
varying vec3 vcol;
void vertex() {
	vec2 cell = MODEL_MATRIX[3].xz; vec2 c = CAMERA_POSITION_WORLD.xz; vec2 q = mod(cell - c + area * 0.5, area) - area * 0.5 + c; vec3 local = VERTEX - MODEL_MATRIX[3].xyz;
	vec2 uv = (q + 513.0) / 1026.0; float h = textureLod(height_tex, uv, 0.0).r; vec3 m = textureLod(mask_tex, uv, 0.0).rgb; vec4 n = textureLod(noise_tex, q / 9.0, 0.0);
	float d = length(q - c); float s = smoothstep(0.35, 0.8, m.r) * smoothstep(0.55, 0.25, m.g) * (0.45 + 1.0 * n.r) * smoothstep(area * 0.5, area * 0.34, d);
	vec3 cl = (car_inv * vec4(q.x, h, q.y, 1.0)).xyz; float under = step(abs(cl.x), 1.0) * step(abs(cl.z), 2.35) * step(abs(cl.y), 1.6); s *= 1.0 - 0.86 * under;
	float w = textureLod(noise_tex, q / 60.0 + vec2(TIME * 0.035, TIME * 0.02), 0.0).g - 0.5; float bend = UV.y * UV.y;
	local *= s; local.xz += vec2(w, w * 0.6) * bend * 0.30 * s; VERTEX = vec3(q.x, h - 0.02, q.y) + local; NORMAL = normalize(vec3(local.x * 0.6, 1.0, local.z * 0.6));
	if (s < 0.06) VERTEX = vec3(q.x, h - 5.0, q.y);
	vec3 base = mix(vec3(0.060, 0.092, 0.022), vec3(0.150, 0.158, 0.050), textureLod(noise_tex, q / 47.0, 0.0).r); base = mix(base, vec3(0.24, 0.205, 0.095), smoothstep(0.55, 0.8, n.g) * 0.7);
	vcol = base * mix(0.45, 1.30, UV.y);
}
void fragment() { ALBEDO = vcol; ROUGHNESS = 0.9; BACKLIGHT = vcol * 0.55; if (!FRONT_FACING) NORMAL = -NORMAL; }
