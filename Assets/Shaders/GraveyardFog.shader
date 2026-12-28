// Fog that stays out of the buildings. Drawn over the finished picture, before post-processing, by the Full Screen Pass "Graveyard Fog"
// on PC_Renderer. Outdoors it matches Unity's own exponential squared fog.
Shader "Graveyard/Fog"
{
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" }
        Pass
        {
            Name "Fog"
            Blend SrcAlpha OneMinusSrcAlpha, Zero One
            ZWrite Off
            ZTest Always
            Cull Off
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #include "FogFree.hlsl"
            float4 _GraveyardFogColor;  // linear; set by GraveyardFog
            float _GraveyardFogDensity; // 0 where there is no GraveyardFog in the scene

            half4 frag(Varyings i) : SV_Target
            {
                float depth = SampleSceneDepth(i.texcoord);
                #if UNITY_REVERSED_Z
                bool sky = depth <= 0;
                #else
                bool sky = depth >= 1;
                depth = lerp(UNITY_NEAR_CLIP_VALUE, 1, depth);
                #endif
                if (sky || _GraveyardFogDensity <= 0)
                    return 0;
                float3 positionWS = ComputeWorldSpacePosition(i.texcoord, depth, UNITY_MATRIX_I_VP);
                float away = -mul(UNITY_MATRIX_V, float4(positionWS, 1)).z - _ProjectionParams.y;
                float thick = max(away, 0) * OutdoorShare(_WorldSpaceCameraPos, positionWS) * _GraveyardFogDensity;
                return half4(_GraveyardFogColor.rgb, 1 - exp(-thick * thick));
            }
            ENDHLSL
        }
    }
}
