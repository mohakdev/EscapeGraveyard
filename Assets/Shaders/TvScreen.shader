// The picture on an old tube television: snow, rolling, torn lines, a caption and a moving line of text along the bottom.
Shader "Graveyard/TV Screen"
{
    Properties
    {
        [MainTexture] _MainTex ("Picture", 2D) = "black" {}
        [NoScaleOffset] _Caption ("Caption, over the lower part", 2D) = "black" {}
        [NoScaleOffset] _Ticker ("Moving line of text", 2D) = "black" {}
        _TickerSpeed ("Text Speed", Float) = 0.035
        _Power ("Power", Range(0, 1)) = 0
        _Snow ("Snow", Range(0, 1)) = 0
        _Roll ("Roll", Float) = 0
        _Tear ("Torn Lines", Range(0, 1)) = 0
        _Bright ("Brightness", Float) = 1.6
        _Glass ("Glass When Off", Color) = (0.012, 0.015, 0.014, 1)
    }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "RenderType" = "Opaque" "Queue" = "Geometry" }

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        TEXTURE2D(_Caption); SAMPLER(sampler_Caption);
        TEXTURE2D(_Ticker); SAMPLER(sampler_Ticker);
        CBUFFER_START(UnityPerMaterial)
            float4 _MainTex_ST;
            half4 _Glass;
            float _TickerSpeed, _Power, _Snow, _Roll, _Tear, _Bright;
        CBUFFER_END
        ENDHLSL

        Pass
        {
            Name "Picture"
            Tags { "LightMode" = "UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag

            struct Attributes { float4 positionOS : POSITION; float2 uv : TEXCOORD0; };
            struct Varyings { float4 positionCS : SV_POSITION; float2 uv : TEXCOORD0; };

            Varyings vert(Attributes v)
            {
                Varyings o;
                o.positionCS = TransformObjectToHClip(v.positionOS.xyz);
                o.uv = v.uv;
                return o;
            }

            float Hash(float2 p) { p = frac(p * float2(443.897, 441.423)); p += dot(p, p.yx + 19.19); return frac((p.x + p.y) * p.x); }

            // The station's picture with its lettering, before the aerial spoils it.
            half3 Station(float2 uv)
            {
                half3 c = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, uv).rgb;
                float2 at = float2(uv.x, (uv.y - 0.135) / 0.18);
                half4 caption = SAMPLE_TEXTURE2D_LOD(_Caption, sampler_Caption, at, 0);
                c = lerp(c, caption.rgb, caption.a * step(0, at.y) * step(at.y, 1));
                at = float2(uv.x * 0.25 + _Time.y * _TickerSpeed, (uv.y - 0.055) / 0.08);
                half4 ticker = SAMPLE_TEXTURE2D_LOD(_Ticker, sampler_Ticker, at, 0);
                return lerp(c, ticker.rgb, ticker.a * step(0, at.y) * step(at.y, 1));
            }

            half4 frag(Varyings i) : SV_Target
            {
                float t = _Time.y;
                float tick = floor(t * 25);
                float2 uv = i.uv;
                float2 middle = uv - 0.5;

                // Warming up, the picture opens from a bright line across the middle.
                float open = smoothstep(0, 0.75, _Power);
                float inside = step(abs(middle.y), 0.5 * max(open, 0.006)) * step(abs(middle.x), 0.5 * saturate(_Power * 6)) * step(0.001, _Power);
                uv.y = 0.5 + middle.y / max(open, 0.006);

                uv.y = frac(uv.y + _Roll);
                float seam = smoothstep(0.03, 0.0, min(uv.y, 1 - uv.y)) * saturate(abs(_Roll) * 50);
                float band = Hash(float2(floor(uv.y * 9 + tick * 0.7), tick * 0.013));
                float slip = (Hash(float2(floor(uv.y * 70), tick * 0.017)) - 0.5) * step(1 - _Tear * 0.75, band) * 0.35 * _Tear;
                slip += sin(uv.y * 90 + t * 40) * 0.0012 * (0.3 + _Tear * 6);
                uv.x += slip;

                float fringe = 0.0016 + 0.012 * _Tear + abs(slip) * 0.12;
                half3 c = half3(Station(uv + float2(fringe, 0)).r, Station(uv).g, Station(uv - float2(fringe, 0)).b);
                c *= step(0, uv.x) * step(uv.x, 1);

                float grain = Hash(floor(i.uv * float2(300, 225)) * 0.0137 + tick * 0.0371);
                float streak = Hash(float2(floor(i.uv.y * 110) * 0.0191, tick * 0.0531));
                float snow = saturate(_Snow + 0.05 + 0.5 * _Tear * step(0.93, streak));
                c = lerp(c, half3(0.78, 0.84, 0.95) * grain * (0.65 + 0.35 * streak), snow * snow * (3 - 2 * snow));
                c = lerp(c, 0.02, seam);

                // The lines are left out where they would be finer than the pixels.
                float lines = i.uv.y * 240;
                c *= 1 - 0.28 * (0.5 + 0.5 * cos(lines * 6.2832)) * saturate(1.2 - fwidth(lines) * 1.6);
                c *= 1 + 0.07 * sin(i.uv.y * 7 - t * 2.3);
                c *= saturate(1.15 - dot(middle, middle) * 1.5);
                c += (1 - open) * inside * half3(0.9, 1.0, 1.2) * 2;
                return half4(_Glass.rgb * (1 + 2 * saturate(0.5 - middle.y)) + c * inside * _Bright, 1);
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
