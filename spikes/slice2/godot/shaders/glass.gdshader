// A see-through voxel: the window's glass (plan S2-8), drawn transparent so the player sees the room behind it.
// Display only: radiation's ray on the server still stops at glass (R5). The tint is faint and the edges brighten at
// grazing angles (a Fresnel term), so the glass reads as a surface by its shading, not by colour alone.
//
// Engine choice: a separate transparent material, on the pane's mesh and the cracked cells' MultiMesh. Transparent
// surfaces must be drawn after the opaque ones and blended with what is behind them, so they can't share the opaque
// voxels' pass. depth_draw_always writes the glass's depth, so where the pane's front and back faces, or the pane and
// a cracked cube, overlap on screen the nearer one wins and the glass doesn't blend over itself.
// A cracked cell (INSTANCE_CUSTOM.g, as in voxel.gdshader) is frosted: rougher and more opaque, so a crack shows by
// shading as well as by the cell's shrunken shape. The intact pane is one mesh, not an instance per cell, so it sets
// intact_pane and has no crack. The cut-away decides per cell, as the opaque voxels do: each fragment steps half a
// cell inward along its face's normal, which lands inside the cell that owns the face, and snaps to that cell's centre
// (the voxels sit at the world origin, so world cells start at 0).
shader_type spatial;
render_mode blend_mix, depth_draw_always, cull_back;

uniform bool cut_on = false;
uniform vec3 cut_focus = vec3(0.0);
uniform vec2 cut_toward = vec2(0.0, 1.0);
uniform float cut_height = 1.6;
uniform float cut_margin = 0.5;
uniform bool intact_pane = false;
uniform float cell_m = 0.2;

varying vec3 v_world;
varying vec3 v_outward;
varying float v_crack;

void vertex() {
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_outward = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	v_crack = intact_pane ? 0.0 : INSTANCE_CUSTOM.g;
}

void fragment() {
	vec3 centre = (floor((v_world - 0.5 * cell_m * v_outward) / cell_m) + 0.5) * cell_m;
	if (cut_on && centre.y > cut_height && dot(centre.xz - cut_focus.xz, cut_toward) > cut_margin) {
		discard;
	}
	float fresnel = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	ALBEDO = COLOR.rgb;
	ROUGHNESS = mix(0.05, 0.8, v_crack);
	SPECULAR = 0.8;
	ALPHA = mix(0.12 + 0.5 * fresnel, 0.75, v_crack);
}
