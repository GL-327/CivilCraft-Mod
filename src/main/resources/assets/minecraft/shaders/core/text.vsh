#version 330
#extension GL_ARB_separate_shader_objects : require

#ifdef AFFECTED_BY_FOG_AND_LIGHT
#include <minecraft:fog.glsl>
#include <minecraft:sample_lightmap.glsl>
#endif

#include <minecraft:dynamictransforms.glsl>
#include <minecraft:projection.glsl>

layout(location = 0) in vec3 Position;
layout(location = 1) in vec4 Color;
layout(location = 2) in vec2 UV0;
#ifdef AFFECTED_BY_FOG_AND_LIGHT
layout(location = 3) in ivec2 UV2;
#endif

#ifdef AFFECTED_BY_FOG_AND_LIGHT
uniform sampler2D Sampler2;
layout(location = 0) out float sphericalVertexDistance;
layout(location = 1) out float cylindricalVertexDistance;
#endif

uniform sampler2D Sampler0;

layout(location = 2) out vec4 vertexColor;
layout(location = 3) out vec2 texCoord0;

// CivilCraft: the corner minimap is text too (tools/minimap.py). A tile is a glyph three texels square whose corner texels are nearly
// see-through and hold the tile's column in green and its row in blue. Their red is 204 for a tile one GUI pixel across and 205 for
// one of two. Wherever the text it came in was drawn, the tile goes to its place in the top left corner of the screen, and all four
// of its corners read the one white texel in its middle, so it is a flat square of the text colour with no edge to fall between texels.
const float CIVILCRAFT_MAP_LEFT = 6.0;
const float CIVILCRAFT_MAP_TOP = 6.0;
// Red 206 is a tile of the survey chart, the big map. It has 128 tiles a side and is centred across the screen, under the boss bars
// that carry it and its legend and above the hotbar, each tile as big as the room allows.
const float CIVILCRAFT_CHART_TILES = 128.0;
const float CIVILCRAFT_CHART_TOP = 56.0;
const float CIVILCRAFT_CHART_BOTTOM = 44.0;

bool civilcraftMapTile(inout vec3 position, inout vec2 uv) {
    ivec2 size = textureSize(Sampler0, 0);
    vec2 at = UV0 * vec2(size);
    vec2 cell = fract(at);
    ivec2 corner = clamp(ivec2(floor(at)), ivec2(0), size - 1);
    ivec4 mark = ivec4(round(texelFetch(Sampler0, corner, 0) * 255.0));
    if ((mark.r != 204 && mark.r != 205 && mark.r != 206) || mark.a != 1) {
        return false;
    }
    float tile = mark.r == 205 ? 2.0 : 1.0;
    vec2 origin = vec2(CIVILCRAFT_MAP_LEFT, CIVILCRAFT_MAP_TOP);
    if (mark.r == 206) {
        float width = abs(2.0 / ProjMat[0][0]);
        float height = abs(2.0 / ProjMat[1][1]);
        tile = max(1.0, (height - CIVILCRAFT_CHART_TOP - CIVILCRAFT_CHART_BOTTOM) / CIVILCRAFT_CHART_TILES);
        origin = vec2(floor((width - tile * CIVILCRAFT_CHART_TILES) / 2.0), CIVILCRAFT_CHART_TOP);
    }
    bool left = cell.x < 0.5;
    bool top = cell.y < 0.5;
    position = vec3(origin.x + (float(mark.g) + (left ? 0.0 : 1.0)) * tile,
        origin.y + (float(mark.b) + (top ? 0.0 : 1.0)) * tile, position.z);
    ivec2 middle = corner + ivec2(left ? 1 : -1, top ? 1 : -1);
    uv = (vec2(middle) + 0.5) / vec2(size);
    return true;
}

void main() {
    vec3 position = Position;
    vec2 civilcraftUv = UV0;
    civilcraftMapTile(position, civilcraftUv);
    gl_Position = ProjMat * ModelViewMat * vec4(position, 1.0);

#ifdef AFFECTED_BY_FOG_AND_LIGHT
    sphericalVertexDistance = fog_spherical_distance(Position);
    cylindricalVertexDistance = fog_cylindrical_distance(Position);
    vertexColor = Color * sample_lightmap(Sampler2, UV2);
#else
    vertexColor = Color;
#endif
    texCoord0 = civilcraftUv;
}
