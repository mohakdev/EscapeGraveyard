// Lettering over a picture, for a UI Text or image. It soaks in in uneven patches, like ink into paper, and dries out the same way.
Shader "Graveyard/Ink"
{
    Properties
    {
        [PerRendererData] _MainTex ("Font", 2D) = "white" {}
        _Color ("Tint", Color) = (1, 1, 1, 1)
        _Soak ("Soaked In", Range(0, 1)) = 1
        _Dry ("Dried Out", Range(0, 1)) = 0
        _Patch ("Patch Size", Float) = 34
        _Grain ("Uneven Ink", Range(0, 1)) = 0.3
        _Edge ("Fade At Top And Bottom", Range(0, 0.5)) = 0
    }
    SubShader
    {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" "IgnoreProjector" = "True" "CanUseSpriteAtlas" = "True" }
        Cull Off ZWrite Off ZTest Always
        Blend SrcAlpha OneMinusSrcAlpha
        Pass
        {
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "UnityCG.cginc"

            sampler2D _MainTex;
            float4 _MainTex_TexelSize;
            fixed4 _Color;
            float _Soak, _Dry, _Patch, _Grain, _Edge;

            struct Input { float4 vertex : POSITION; float4 color : COLOR; float2 uv : TEXCOORD0; };
            struct Varyings { float4 position : SV_POSITION; fixed4 color : COLOR; float2 uv : TEXCOORD0; float2 paper : TEXCOORD1; float4 screen : TEXCOORD2; };

            Varyings Vert(Input v)
            {
                Varyings o;
                o.position = UnityObjectToClipPos(v.vertex);
                o.color = v.color * _Color;
                o.uv = v.uv;
                o.paper = v.vertex.xy;
                o.screen = ComputeScreenPos(o.position);
                return o;
            }

            float Hash(float2 p)
            {
                p = frac(p * float2(123.34, 345.45));
                p += dot(p, p + 34.345);
                return frac(p.x * p.y);
            }

            float Noise(float2 p)
            {
                float2 i = floor(p), f = frac(p);
                f = f * f * (3 - 2 * f);
                return lerp(lerp(Hash(i), Hash(i + float2(1, 0)), f.x), lerp(Hash(i + float2(0, 1)), Hash(i + 1), f.x), f.y);
            }

            fixed4 Frag(Varyings i) : SV_Target
            {
                float ink = tex2D(_MainTex, i.uv).a;
                // The heart of a stroke soaks in first. Its edges follow.
                float2 o = _MainTex_TexelSize.xy;
                float heart = min(min(tex2D(_MainTex, i.uv + float2(o.x, 0)).a, tex2D(_MainTex, i.uv - float2(o.x, 0)).a),
                                  min(tex2D(_MainTex, i.uv + float2(0, o.y)).a, tex2D(_MainTex, i.uv - float2(0, o.y)).a));
                heart = min(heart, ink);

                float2 p = i.paper / _Patch;
                float patches = Noise(p) * 0.5 + Noise(p * 2.3 + 7.1) * 0.3 + Noise(p * 6.1 + 3.7) * 0.2;
                float fibres = Noise(i.paper * float2(0.42, 0.30));
                // Each spot has its own moment. The range is stretched, because noise rarely comes near 0 or 1.
                float moment = saturate((patches * 0.8 + fibres * 0.2 - 0.22) / 0.56);
                float wet = smoothstep(moment, moment + 0.45, _Soak * 1.45);
                float dry = smoothstep(1 - moment, 1.45 - moment, _Dry * 1.45);

                float shape = lerp(heart, ink, smoothstep(0.35, 0.95, wet)) * wet * (1 - dry);
                shape = lerp(shape, min(shape, heart), dry);
                shape *= 1 - _Grain * smoothstep(0.55, 0.9, fibres * 0.6 + patches * 0.4);

                float y = i.screen.y / i.screen.w;
                shape *= _Edge > 0 ? smoothstep(0, _Edge, y) * smoothstep(0, _Edge, 1 - y) : 1;
                return fixed4(i.color.rgb, i.color.a * shape);
            }
            ENDHLSL
        }
    }
}
