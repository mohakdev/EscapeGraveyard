Shader "Graveyard/Ground Mist"
{
    Properties { _Color ("Colour", Color) = (0.2, 0.23, 0.28, 1) }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "RenderType" = "Transparent" "Queue" = "Transparent" }
        Pass
        {
            // Not one of URP's own passes, so nothing draws it except the Render Objects feature "Ground Mist" on
            // PC_Renderer. That runs after the fog, which would otherwise darken the mist.
            Tags { "LightMode" = "GroundMist" }
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "FogFree.hlsl"
            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
            CBUFFER_END
            float _GraveyardBlood; // set by BloodMoon: 1 is a red night
            struct A { float4 positionOS : POSITION; half4 color : COLOR; float2 uv : TEXCOORD0; };
            struct V { float4 positionCS : SV_POSITION; half4 color : COLOR; float2 uv : TEXCOORD0; float dist : TEXCOORD1; float4 positionWS : TEXCOORD2; };
            V vert(A v)
            {
                V o; float3 w = TransformObjectToWorld(v.positionOS.xyz);
                o.positionCS = TransformWorldToHClip(w); o.color = v.color; o.uv = v.uv; o.dist = distance(w, _WorldSpaceCameraPos); o.positionWS = float4(w, DistanceToIndoors(w));
                return o;
            }
            half4 frag(V i) : SV_Target
            {
                float2 c = i.uv * 2 - 1;
                float a = saturate(1 - dot(c, c));                      // soft round puff, no texture needed
                a *= a * saturate((i.dist - 1.0) / 4.0);                // never pops in the player's face
                // Thins out against walls, none inside. A puff is up to 10 m wide, so one whose
                // corners are further away than this can't reach a building.
                if (i.positionWS.w < 15)
                    a *= saturate(DistanceToIndoors(i.positionWS.xyz) / 0.6);
                return half4(_Color.rgb * i.color.rgb * lerp(1, half3(1.15, 0.14, 0.09), _GraveyardBlood), a * i.color.a);
            }
            ENDHLSL
        }
    }
}
