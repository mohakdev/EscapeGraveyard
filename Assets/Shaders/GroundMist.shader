Shader "Graveyard/Ground Mist"
{
    Properties { _Color ("Colour", Color) = (0.2, 0.23, 0.28, 1) }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "RenderType" = "Transparent" "Queue" = "Transparent" }
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
            CBUFFER_END
            struct A { float4 positionOS : POSITION; half4 color : COLOR; float2 uv : TEXCOORD0; };
            struct V { float4 positionCS : SV_POSITION; half4 color : COLOR; float2 uv : TEXCOORD0; float dist : TEXCOORD1; };
            V vert(A v)
            {
                V o; float3 w = TransformObjectToWorld(v.positionOS.xyz);
                o.positionCS = TransformWorldToHClip(w); o.color = v.color; o.uv = v.uv; o.dist = distance(w, _WorldSpaceCameraPos);
                return o;
            }
            half4 frag(V i) : SV_Target
            {
                float2 c = i.uv * 2 - 1;
                float a = saturate(1 - dot(c, c));                      // soft round puff, no texture needed
                a *= a * saturate((i.dist - 1.0) / 4.0);                // never pops in the player's face
                return half4(_Color.rgb * i.color.rgb, a * i.color.a);
            }
            ENDHLSL
        }
    }
}
