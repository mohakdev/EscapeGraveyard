Shader "Graveyard/Wind Grass"
{
    Properties
    {
        _RootColor ("Root Colour", Color) = (0.035, 0.055, 0.04, 1)
        _TipColor ("Tip Colour", Color) = (0.24, 0.31, 0.19, 1)
        _DryColor ("Dry Tip Colour", Color) = (0.36, 0.34, 0.22, 1)
        _Bend ("Bend Amount", Range(0, 2)) = 1
    }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "RenderType" = "Opaque" "Queue" = "Geometry" }
        Cull Off

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
            half4 _RootColor, _TipColor, _DryColor;
            float _Bend;
        CBUFFER_END
        // Set globally by WindController: xz = direction, w = current gust strength.
        float4 _GraveyardWind;
        float _GraveyardWindTime;

        struct Attributes { float4 positionOS : POSITION; float3 normalOS : NORMAL; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };

        float3 WindPosition(Attributes v)   // uv.y is 0 at the root and 1 at the tip
        {
            float3 p = TransformObjectToWorld(v.positionOS.xyz);
            float3 root = TransformObjectToWorld(float3(0, 0, 0));
            float2 dir = _GraveyardWind.xz;
            float along = dot(root.xz, dir);
            float t = _GraveyardWindTime;
            float wave = sin(along * 0.45 - t * 2.2) * 0.5 + 0.5;                             // broad gust front rolling across the field
            float flutter = sin(t * 7.0 + root.x * 3.1 + root.z * 4.7 + v.uv.x * 6.0) * 0.18; // small per-blade shiver
            float bend = (0.15 + wave * 0.85 + flutter) * _GraveyardWind.w * _Bend * v.uv.y * v.uv.y;
            float h = max(p.y - root.y, 0.0);
            p.xz += dir * bend * h;
            p.y -= bend * bend * h * 0.35;
            return p;
        }
        ENDHLSL

        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma multi_compile_fog
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHT_SHADOWS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            struct Varyings { float4 positionCS : SV_POSITION; float3 positionWS : TEXCOORD0; half3 normalWS : TEXCOORD1; half4 uvDryFog : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };

            Varyings vert(Attributes v)
            {
                Varyings o = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float3 root = TransformObjectToWorld(float3(0, 0, 0));
                o.positionWS = WindPosition(v);
                o.positionCS = TransformWorldToHClip(o.positionWS);
                o.normalWS = normalize(TransformObjectToWorldNormal(v.normalOS) * 0.5 + float3(0, 1, 0));
                o.uvDryFog = half4(v.uv, frac(sin(dot(floor(root.xz * 3), float2(12.9898, 78.233))) * 43758.5453), ComputeFogFactor(o.positionCS.z));
                return o;
            }

            half3 Shade(Light l, half3 n) { return l.color * (l.distanceAttenuation * l.shadowAttenuation) * (dot(n, l.direction) * 0.5 + 0.5); }

            half4 frag(Varyings i) : SV_Target
            {
                half h = i.uvDryFog.y;
                half3 albedo = lerp(_RootColor.rgb, lerp(_TipColor.rgb, _DryColor.rgb, i.uvDryFog.z * i.uvDryFog.z), h);
                InputData inputData = (InputData)0;
                inputData.positionWS = i.positionWS;
                inputData.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.positionCS);
                half3 n = normalize(i.normalWS);
                half3 light = SampleSH(n) + Shade(GetMainLight(TransformWorldToShadowCoord(i.positionWS)), n);
                #if defined(_ADDITIONAL_LIGHTS) || USE_CLUSTER_LIGHT_LOOP
                uint count = GetAdditionalLightsCount();
                LIGHT_LOOP_BEGIN(count)
                    light += Shade(GetAdditionalLight(lightIndex, i.positionWS, half4(1, 1, 1, 1)), n);
                LIGHT_LOOP_END
                #endif
                return half4(MixFog(albedo * light, i.uvDryFog.w), 1);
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
            #pragma multi_compile_instancing
            float4 vert(Attributes v) : SV_POSITION { UNITY_SETUP_INSTANCE_ID(v); return TransformWorldToHClip(WindPosition(v)); }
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
            #pragma multi_compile_instancing
            float4 vert(Attributes v) : SV_POSITION { UNITY_SETUP_INSTANCE_ID(v); return TransformWorldToHClip(WindPosition(v)); }
            half4 frag() : SV_Target { return half4(0, 1, 0, 0); }
            ENDHLSL
        }
    }
}
