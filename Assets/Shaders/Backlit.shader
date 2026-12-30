// Curtain cloth or frosted glass with a light behind it. Somebody standing in that light shows as a soft shadow.
Shader "Graveyard/Backlit"
{
    Properties
    {
        [MainTexture] _BaseMap ("Cloth or Glass", 2D) = "white" {}
        [MainColor] _BaseColor ("Colour", Color) = (1, 1, 1, 1)
        [HDR] _Glow ("Light Behind", Color) = (0.3, 0.2, 0.1, 1)
        _GlowPlace ("Light: middle x y, size x y", Vector) = (0.5, 0.6, 0.6, 0.6)
        [HDR] _Sweep ("Passing Light", Color) = (0, 0, 0, 1)
        _SweepPlace ("Passing Light: middle x y, size x y", Vector) = (0.5, 0.5, 0.2, 0.5)
        [NoScaleOffset] _Shape ("Shape Of The Shadow, white on black", 2D) = "black" {}
        _ShapePlace ("Shadow: middle x y, size x y", Vector) = (0.5, 0.5, 0.4, 1)
        _ShapeStrength ("Shadow Strength", Range(0, 1)) = 0
        _Frost ("Frost", Range(0, 1)) = 0
    }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "RenderType" = "Opaque" "Queue" = "Geometry" }
        Cull Off

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
        TEXTURE2D(_Shape); SAMPLER(sampler_Shape);
        CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST, _GlowPlace, _SweepPlace, _ShapePlace;
            half4 _BaseColor, _Glow, _Sweep;
            float _ShapeStrength, _Frost;
        CBUFFER_END
        ENDHLSL

        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHT_SHADOWS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            struct Attributes { float4 positionOS : POSITION; float3 normalOS : NORMAL; float2 uv : TEXCOORD0; };
            struct Varyings { float4 positionCS : SV_POSITION; float3 positionWS : TEXCOORD0; half3 normalWS : TEXCOORD1; float2 uv : TEXCOORD2; };

            Varyings vert(Attributes v)
            {
                Varyings o;
                o.positionWS = TransformObjectToWorld(v.positionOS.xyz);
                o.positionCS = TransformWorldToHClip(o.positionWS);
                o.normalWS = TransformObjectToWorldNormal(v.normalOS);
                o.uv = v.uv;
                return o;
            }

            half3 Shade(Light l, half3 n) { return l.color * (l.distanceAttenuation * l.shadowAttenuation) * saturate(dot(n, l.direction) * 0.8 + 0.2); }
            float Spot(float2 uv, float4 place) { float2 d = (uv - place.xy) / max(place.zw, 0.001); return exp(-dot(d, d)); }
            float2 Bump(float2 p) { return float2(sin(p.x * 61 + sin(p.y * 47) * 1.7), cos(p.y * 53 + sin(p.x * 71) * 1.6)); }

            half4 frag(Varyings i, bool front : SV_IsFrontFace) : SV_Target
            {
                half3 n = normalize(i.normalWS) * (front ? 1 : -1);
                half3 cloth = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv * _BaseMap_ST.xy + _BaseMap_ST.zw).rgb * _BaseColor.rgb;

                InputData inputData = (InputData)0;
                inputData.positionWS = i.positionWS;
                inputData.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.positionCS);
                half3 light = SampleSH(n) + Shade(GetMainLight(TransformWorldToShadowCoord(i.positionWS)), n);
                #if defined(_ADDITIONAL_LIGHTS) || USE_CLUSTER_LIGHT_LOOP
                uint count = GetAdditionalLightsCount();
                LIGHT_LOOP_BEGIN(count)
                    light += Shade(GetAdditionalLight(lightIndex, i.positionWS, half4(1, 1, 1, 1)), n);
                LIGHT_LOOP_END
                #endif

                // Folds that lie edge-on let less through. Frost breaks everything behind it into small lumps.
                float2 uv = i.uv + Bump(i.uv * 1.7) * 0.012 * _Frost;
                float lumps = 1 + 0.22 * _Frost * Bump(i.uv * 2.3).x;
                half3 behind = _Glow.rgb * Spot(uv, _GlowPlace) + _Sweep.rgb * Spot(uv, _SweepPlace);
                float2 at = (uv - _ShapePlace.xy) / max(_ShapePlace.zw, 0.001) + 0.5;
                float shape = SAMPLE_TEXTURE2D_LOD(_Shape, sampler_Shape, saturate(at), 0).r * step(0, at.x) * step(at.x, 1) * step(at.y, 1);
                behind *= (1 - shape * _ShapeStrength) * lumps * lerp(0.55 + 0.45 * abs(n.z), 1, _Frost);
                return half4(cloth * (light + behind), 1);
            }
            ENDHLSL
        }

        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode" = "DepthOnly" }
            ColorMask R
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            float4 vert(float4 p : POSITION) : SV_POSITION { return TransformObjectToHClip(p.xyz); }
            half4 frag() : SV_Target { return 0; }
            ENDHLSL
        }

        Pass
        {
            Name "DepthNormals"
            Tags { "LightMode" = "DepthNormals" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            struct Varyings { float4 positionCS : SV_POSITION; float3 normalWS : TEXCOORD0; };
            Varyings vert(float4 p : POSITION, float3 n : NORMAL) { Varyings o; o.positionCS = TransformObjectToHClip(p.xyz); o.normalWS = TransformObjectToWorldNormal(n); return o; }
            half4 frag(Varyings i) : SV_Target { return half4(normalize(i.normalWS), 0); }
            ENDHLSL
        }
    }
}
