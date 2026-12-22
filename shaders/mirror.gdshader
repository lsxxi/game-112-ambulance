// planar mirror: picture from an off-axis camera placed at the mirrored eye point (scripts/mirrors.gd)
shader_type spatial;
render_mode cull_disabled;
uniform sampler2D tex : filter_linear;
uniform float live = 0.0;
uniform vec3 c; uniform vec3 ax; uniform vec3 ay;       // rectangle in mesh space, axes already divided by width / height
varying vec3 lp;
void vertex() { lp = VERTEX; }
void fragment() {
	vec2 uv = vec2(dot(lp - c, ax) + 0.5, 0.5 - dot(lp - c, ay));
	ALBEDO = mix(vec3(0.86, 0.88, 0.90), vec3(0.0), live); METALLIC = 1.0 - live; ROUGHNESS = mix(0.02, 0.4, live); SPECULAR = 0.2;
	EMISSION = texture(tex, clamp(uv, 0.002, 0.998)).rgb * vec3(0.80, 0.83, 0.84) * live;
}
