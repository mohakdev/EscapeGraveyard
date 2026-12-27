// Full-screen eyelids for a UI image: black except for an eye-shaped opening. _Open 0 is shut, 1 shows the whole screen.
Shader "Graveyard/Eyelids"
{
    Properties
    {
        [PerRendererData] _MainTex ("Texture", 2D) = "white" {}
        _Color ("Lid Colour", Color) = (0.012, 0.004, 0.004, 1)
        _Open ("Open", Range(0, 1)) = 1
        _Softness ("Edge Softness", Range(0.01, 0.6)) = 0.22
    }
    SubShader
    {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Cull Off ZWrite Off ZTest Always
        Blend SrcAlpha OneMinusSrcAlpha
        Pass
        {
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "UnityCG.cginc"

            fixed4 _Color;
            float _Open, _Softness;

            struct Input { float4 vertex : POSITION; float2 uv : TEXCOORD0; };
            struct Varyings { float4 position : SV_POSITION; float2 uv : TEXCOORD0; };

            Varyings Vert(Input v)
            {
                Varyings o;
                o.position = UnityObjectToClipPos(v.vertex);
                o.uv = v.uv * 2 - 1;
                return o;
            }

            fixed4 Frag(Varyings i) : SV_Target
            {
                // Lids meet a little below the middle and curve towards the corners of the eye.
                float reach = _Open * (1.75 + _Softness) * (1 - 0.32 * i.uv.x * i.uv.x);
                float y = i.uv.y + 0.18 * (1 - _Open);
                float gap = reach - abs(y);
                fixed4 c = _Color;
                c.a = 1 - smoothstep(0, _Softness, gap);
                return c;
            }
            ENDHLSL
        }
    }
}
