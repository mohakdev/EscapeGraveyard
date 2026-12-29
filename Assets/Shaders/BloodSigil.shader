// Blood that draws itself, for a flat quad laid a centimetre above a floor or in front of a wall. Move _Drawn from 0 to 1 and it crawls into place.
// _OrderMap says how: red = the shape, green = when that spot is reached (0 first, 1 last), blue = how thick it lies. It needs 16 bits a channel,
// linear and uncompressed: how fast the blood runs is read from the slope of the green channel, and 8 bits are too coarse for that.
// No fog in here: Graveyard Fog is drawn over the finished picture, after this, and takes its distance from the ground just underneath.
Shader "Graveyard/Blood Sigil"
{
    Properties
    {
        [NoScaleOffset] _OrderMap ("Order Map (shape, order, thickness)", 2D) = "black" {}
        _Color ("Blood Colour", Color) = (0.20, 0.004, 0.004, 1)
        _Drawn ("Drawn", Range(0, 1)) = 0
        _Wet ("Wet", Range(0, 1)) = 1
        _Glow ("Glow", Float) = 0
        [HDR] _GlowColor ("Glow Colour", Color) = (3.2, 0.2, 0.03, 1)

        [Header(Tuning)]
        _Thin ("Brighter Where It Is Thin", Range(1, 6)) = 3.6
        _Depth ("Depth In Metres", Range(0, 0.03)) = 0.009
        _Front ("Width Of The Front In Metres", Range(0.005, 0.2)) = 0.04
        _Swell ("How Much Thicker The Front Is", Range(0, 2)) = 0.7
        _Shine ("Shine", Range(0, 4)) = 0.8
        _Pulse ("Glow Pulse", Range(0, 1)) = 0.3
    }
    SubShader
    {
        // Before the other see-through things, so that dust and mist are drawn over it.
        Tags { "RenderPipeline" = "UniversalPipeline" "RenderType" = "Transparent" "Queue" = "Transparent-10" "IgnoreProjector" = "True" }

        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }
            Blend One OneMinusSrcAlpha      // premultiplied: the wet highlight stays bright where the blood is thin
            ZWrite Off
            Cull Off
            Offset -1, -1
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHT_SHADOWS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #define _SURFACE_TYPE_TRANSPARENT 1     // URP: take shadows from the shadow map, not from the screen
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            TEXTURE2D(_OrderMap);
            SAMPLER(sampler_OrderMap);
            CBUFFER_START(UnityPerMaterial)
                float4 _OrderMap_TexelSize;
                half4 _Color, _GlowColor;
                float _Drawn, _Wet, _Glow, _Thin, _Depth, _Front, _Swell, _Shine, _Pulse;
            CBUFFER_END

            struct Attributes { float4 positionOS : POSITION; float2 uv : TEXCOORD0; };
            struct Varyings { float4 positionCS : SV_POSITION; float3 positionWS : TEXCOORD0; float2 uv : TEXCOORD1; };

            Varyings vert(Attributes v)
            {
                Varyings o;
                o.positionWS = TransformObjectToWorld(v.positionOS.xyz);
                o.positionCS = TransformWorldToHClip(o.positionWS);
                o.uv = v.uv;
                return o;
            }

            // What lies at one spot by now. x: how much of it is covered. y: how thick it lies. z: how fresh it is.
            // speed is how much of the drawing passes in one metre, so the front is equally wide in a slow pool and a fast stroke.
            float3 Lying(float4 map, float reach, float speed)
            {
                float since = max(reach - map.g, 0);
                float settled = saturate(since / 0.03);     // after that, no trace of the front is left, not even where two strokes cross
                float behind = since / speed;               // metres behind the leading edge
                float here = max(smoothstep(0, 0.008, behind), settled);
                float bead = (behind - _Front) / (_Front * 0.7);
                float fresh = max(exp(-bead * bead), 0.6 * exp(-since / 0.008) * here) * (1 - settled);
                float rise = lerp(1 - exp(-behind / (_Front * 0.5)), 1, settled);
                return float3(map.r * here, map.b * here * rise * (1 + _Swell * fresh), fresh);
            }

            // How much a wet surface mirrors: little when seen straight on, more at a shallow angle.
            float Mirror(float facing) { float f = 1 - facing; return 0.04 + 0.6 * f * f * f * f * f; }

            // Adds one lamp to the light that falls on the blood, and to what its wet surface mirrors. a2: roughness to the fourth power.
            void AddLight(Light l, float3 n, float3 v, float a2, inout float3 falling, inout float3 mirrored)
            {
                float3 towards = l.direction;
                float3 light = l.color * (l.distanceAttenuation * l.shadowAttenuation) * saturate(dot(n, towards));
                float3 h = SafeNormalize(towards + v);
                float nh = saturate(dot(n, h)), lh = saturate(dot(towards, h));
                float d = nh * nh * (a2 - 1) + 1.00001;                                     // the same highlight as URP's Lit shader
                float highlight = a2 / (d * d * max(0.1, lh * lh) * (sqrt(a2) * 4 + 2));
                falling += light;
                mirrored += light * min(highlight, 200) * Mirror(lh);
            }

            half4 frag(Varyings i) : SV_Target
            {
                // How the picture lies in the world: metres and direction of one step along u and along v.
                float3 px = ddx(i.positionWS), py = ddy(i.positionWS);
                float2 ux = ddx(i.uv), uy = ddy(i.uv);
                float turn = ux.x * uy.y - ux.y * uy.x;
                turn = abs(turn) < 1e-14 ? 1e-14 : turn;
                float3 alongU = (px * uy.y - py * ux.y) / turn, alongV = (py * ux.x - px * uy.x) / turn;
                float2 size = max(float2(length(alongU), length(alongV)), 1e-4);

                // The spot itself and its four neighbours, further apart when the picture is far away.
                float2 gap = max(_OrderMap_TexelSize.xy * 1.5, (abs(ux) + abs(uy)) * 0.75);
                float4 map = SAMPLE_TEXTURE2D(_OrderMap, sampler_OrderMap, i.uv);
                float4 left = SAMPLE_TEXTURE2D(_OrderMap, sampler_OrderMap, i.uv - float2(gap.x, 0));
                float4 right = SAMPLE_TEXTURE2D(_OrderMap, sampler_OrderMap, i.uv + float2(gap.x, 0));
                float4 below = SAMPLE_TEXTURE2D(_OrderMap, sampler_OrderMap, i.uv - float2(0, gap.y));
                float4 above = SAMPLE_TEXTURE2D(_OrderMap, sampler_OrderMap, i.uv + float2(0, gap.y));
                float2 metres = 2 * gap * size;
                // The smaller step of the two to either side: where one stroke crosses an older one, the other step is a jump and no speed.
                float2 pace = min(abs(float2(right.g, above.g) - map.g), abs(float2(left.g, below.g) - map.g)) / (gap * size);
                float speed = clamp(length(pace), 0.01, 1);

                float reach = saturate(_Drawn) * 1.04;      // a little past the end, so that at 1 the last drop has settled too
                float3 blood = Lying(map, reach, speed);
                clip(blood.x - 0.004);

                // Its surface, from how the thickness changes, with a faint unevenness so that no highlight is a clean line.
                float2 slope = float2(Lying(right, reach, speed).y - Lying(left, reach, speed).y, Lying(above, reach, speed).y - Lying(below, reach, speed).y) / metres;
                slope *= _Depth * lerp(0.4, 1, _Wet);
                float2 p = i.uv * size;
                slope += 0.02 * float2(sin(p.x * 71 + 2.7 * sin(p.y * 43)), sin(p.y * 67 + 2.9 * sin(p.x * 39)));
                slope /= max(1, length(slope) / 1.2);
                float3 v = GetWorldSpaceNormalizeViewDir(i.positionWS);
                float3 up = SafeNormalize(cross(px, py));
                up *= dot(up, v) < 0 ? -1.0 : 1.0;
                float3 n = normalize(up - alongU / size.x * slope.x - alongV / size.y * slope.y);

                // Red where it is thin, nearly black where it is deep. Drying turns it brown and dull.
                float deep = saturate(blood.y * 1.1);
                float3 colour = _Color.rgb * lerp(_Thin, 0.55, sqrt(deep)) * (1 + 0.5 * blood.z);
                colour = lerp(float3(colour.r * 0.55, colour.r * 0.16 + colour.g, colour.r * 0.09 + colour.b), colour, _Wet);
                float alpha = blood.x * lerp(0.80, 0.97, saturate(blood.y * 2.5));

                // Rougher where the surface bends a lot within one pixel, or far-off blood would glitter.
                float3 bendX = ddx(n), bendY = ddy(n);
                float rough = lerp(0.75, 0.20, _Wet);
                float a2 = rough * rough * rough * rough;
                a2 = saturate(a2 + min(0.5 * (dot(bendX, bendX) + dot(bendY, bendY)), 0.18));

                InputData inputData = (InputData)0;         // LIGHT_LOOP_BEGIN reads these two
                inputData.positionWS = i.positionWS;
                inputData.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.positionCS);
                float3 falling = max((float3)SampleSH(n), 0.0);
                float3 mirrored = max((float3)SampleSH(reflect(-v, n)), 0.0) * (Mirror(saturate(dot(n, v))) * _Wet);
                AddLight(GetMainLight(TransformWorldToShadowCoord(i.positionWS)), n, v, a2, falling, mirrored);
                #if defined(_ADDITIONAL_LIGHTS) || USE_CLUSTER_LIGHT_LOOP
                uint count = GetAdditionalLightsCount();
                LIGHT_LOOP_BEGIN(count)
                    AddLight(GetAdditionalLight(lightIndex, i.positionWS, half4(1, 1, 1, 1)), n, v, a2, falling, mirrored);
                LIGHT_LOOP_END
                #endif

                // Light from within, strongest in the heart of each line, with a slow beat that runs along it the way it was drawn.
                float heart = saturate(blood.y * 1.7);
                float beat = 1 - _Pulse * (0.5 + 0.5 * sin(map.g * 45 - _Time.y * 2.6));
                float3 glow = _GlowColor.rgb * (max(_Glow, 0) * lerp(0.12, 1, heart * heart) * beat * (1 + blood.z));

                return half4(colour * falling * alpha + (mirrored * _Shine + glow) * blood.x, alpha);
            }
            ENDHLSL
        }
    }
}
