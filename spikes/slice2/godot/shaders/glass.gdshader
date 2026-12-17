// A see-through voxel: the window's glass (plan S2-8), drawn transparent so the player sees the room behind it.
// Display only: radiation's ray on the server still stops at glass (R5). The tint is faint and the edges brighten at
// grazing angles (a Fresnel term), so the glass reads as a surface by its shading, not by colour alone.
//
// Engine choice: a separate transparent material and MultiMesh. Transparent surfaces must be drawn after the opaque
// ones and blended with what is behind them, so they can't share the opaque voxels' pass. depth_draw_always keeps the
// slab's own back faces from blending twice over its front ones, whatever order the instances are drawn in.
shader_type spatial;
render_mode blend_mix, depth_draw_always, cull_back;

uniform bool cut_on = false;
uniform vec3 cut_focus = vec3(0.0);
uniform vec2 cut_toward = vec2(0.0, 1.0);
uniform float cut_height = 1.6;
uniform float cut_margin = 0.5;

varying vec3 v_centre;

void vertex() {
	v_centre = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
}

void fragment() {
	if (cut_on && v_centre.y > cut_height && dot(v_centre.xz - cut_focus.xz, cut_toward) > cut_margin) {
		discard;
	}
	float fresnel = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.05;
	SPECULAR = 0.8;
	ALPHA = 0.12 + 0.5 * fresnel;
}
