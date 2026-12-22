shader_type spatial;
render_mode cull_disabled, diffuse_burley, alpha_to_coverage;
uniform sampler2D tex : source_color, filter_linear_mipmap;
uniform bool impostor = false;
varying float bark;
varying vec3 tint;
void vertex() {
	bark = UV.x < -0.5 ? 1.0 : 0.0; vec3 w = MODEL_MATRIX[3].xyz; float h = fract(sin(dot(w.xz, vec2(12.98, 78.23))) * 43758.5);
	tint = mix(vec3(0.82, 0.92, 0.80), vec3(1.22, 1.08, 0.85), h) * mix(0.88, 1.12, COLOR.b) * COLOR.g;
	float t = TIME * 1.1 + h * 6.28; VERTEX += vec3(sin(t + VERTEX.y * 0.4), 0.0, cos(t * 0.8 + VERTEX.x)) * COLOR.r * 0.045;
}
void fragment() {
	if (bark > 0.5) { ALBEDO = vec3(0.085, 0.068, 0.052) * tint; ROUGHNESS = 0.95; SPECULAR = 0.1; ALPHA = 1.0; }
	else { vec4 c = texture(tex, UV); ALBEDO = c.rgb * tint; ALPHA = c.a; ROUGHNESS = 0.75; SPECULAR = 0.15; BACKLIGHT = c.rgb * tint * 0.45; }
	ALPHA_SCISSOR_THRESHOLD = 0.38; ALPHA_ANTIALIASING_EDGE = 0.25; ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(tex, 0));
}
