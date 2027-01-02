// The graveyard's sky: Unity's six-sided skybox, with a moon behind its clouds that can turn to blood.
// Where the moon stands, how big it is and how much of it is red come from the BloodMoon script. Without that script there is no moon.
Shader "Graveyard/Night Sky"
{
    Properties
    {
        [Header(Clouds)]
        _Tint ("Colour", Color) = (0.1, 0.115, 0.14, 0.5)
        [Gamma] _Exposure ("Exposure", Range(0, 8)) = 0.85
        _Rotation ("Rotation", Range(0, 360)) = 0
        [NoScaleOffset] _FrontTex ("Front [+Z]", 2D) = "grey" {}
        [NoScaleOffset] _BackTex ("Back [-Z]", 2D) = "grey" {}
        [NoScaleOffset] _LeftTex ("Left [+X]", 2D) = "grey" {}
        [NoScaleOffset] _RightTex ("Right [-X]", 2D) = "grey" {}
        [NoScaleOffset] _UpTex ("Up [+Y]", 2D) = "grey" {}
        [NoScaleOffset] _DownTex ("Down [-Y]", 2D) = "grey" {}

        [Header(Moon)]
        [NoScaleOffset] _MoonTex ("Its face (alpha is the disc)", 2D) = "black" {}
        [HDR] _MoonColor ("Colour", Color) = (0.62, 0.68, 0.74, 1)
        [HDR] _GlowColor ("Glow in the clouds", Color) = (0.05, 0.062, 0.08, 1)
        _Veil ("Clouds drifting over it", Range(0, 1)) = 0.6

        [Header(Blood)]
        [HDR] _BloodMoonColor ("Colour", Color) = (1.25, 0.035, 0.014, 1)
        [HDR] _BloodGlowColor ("Glow in the clouds", Color) = (0.2, 0.007, 0.004, 1)
        _BloodSky ("Clouds, multiplied", Color) = (1, 0.2, 0.17, 1)
    }

    CGINCLUDE
    #include "UnityCG.cginc"

    half4 _Tint, _MoonColor, _GlowColor, _BloodMoonColor, _BloodGlowColor, _BloodSky;
    half _Exposure, _Veil;
    float _Rotation;
    sampler2D _MoonTex;
    float4 _GraveyardMoon;  // xyz: the way to it. w: sine of half its width; 0 is no moon
    float _GraveyardBlood;  // 0 pale, 1 red

    struct A { float4 vertex : POSITION; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
    struct V { float4 vertex : SV_POSITION; float2 uv : TEXCOORD0; float3 way : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };

    V vert(A v)
    {
        V o;
        UNITY_SETUP_INSTANCE_ID(v);
        UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
        float s, c;
        sincos(_Rotation * UNITY_PI / 180, s, c);
        float3 turned = float3(c * v.vertex.x - s * v.vertex.z, v.vertex.y, s * v.vertex.x + c * v.vertex.z);
        o.vertex = UnityObjectToClipPos(turned);
        o.uv = v.uv;
        o.way = turned;
        return o;
    }

    float Hash(float2 p)
    {
        float3 q = frac(p.xyx * 0.1031);
        q += dot(q, q.yzx + 33.33);
        return frac((q.x + q.y) * q.z);
    }

    float Noise(float2 p)
    {
        float2 i = floor(p), f = frac(p);
        f = f * f * (3 - 2 * f);
        return lerp(lerp(Hash(i), Hash(i + float2(1, 0)), f.x), lerp(Hash(i + float2(0, 1)), Hash(i + 1), f.x), f.y);
    }

    half4 Sky(V i, sampler2D side)
    {
        half3 cloud = tex2D(side, i.uv).rgb;
        half3 sky = cloud * _Tint.rgb * unity_ColorSpaceDouble.rgb * _Exposure;
        sky *= lerp(1, _BloodSky.rgb, _GraveyardBlood);
        if (_GraveyardMoon.w <= 0)
            return half4(sky, 1);

        // Flat coordinates across the moon's face: 1 is its edge.
        float3 way = normalize(i.way), moon = _GraveyardMoon.xyz;
        float3 right = normalize(cross(float3(0, 1, 0), moon)), up = cross(moon, right);
        float2 p = float2(dot(way, right), dot(way, up)) / _GraveyardMoon.w;
        float ahead = dot(way, moon);
        float r = ahead > 0 ? length(p) : 1000;

        // Thin cloud that crosses it slowly.
        float2 drift = float2(p.x * 0.55 - _Time.y * 0.035, p.y * 1.3);
        float wisps = r < 12 ? Noise(drift) * 0.55 + Noise(drift * 2.3 + 7.1) * 0.3 + Noise(drift * 5.1 + 3.7) * 0.15 : 0.5;
        float clear = 1 - _Veil * smoothstep(0.35, 0.75, wisps);

        // Blood runs over it from the upper left, along its seas and craters first.
        half4 face = tex2D(_MoonTex, saturate(p * 0.5 + 0.5));
        float order = dot(p, float2(0.62, -0.78)) * 0.5 + (face.r - 0.5) * 0.45 + (Noise(p * 4 + 11) - 0.5) * 0.35;
        float front = lerp(-1.1, 1.1, _GraveyardBlood);
        float red = smoothstep(0.1, -0.1, order - front);
        float edge = red * (1 - red) * 4;
        half3 lit = lerp(_MoonColor.rgb * face.r, _BloodMoonColor.rgb * (0.2 + 0.95 * face.r), red) * (1 - 0.55 * edge);
        float disc = r < 1 ? face.a : 0;

        // Its light in the clouds: close round it, and far out.
        float glow = (exp(-max(r - 0.9, 0) * 0.9) + 0.35 * exp(-max(r - 1, 0) * 0.22)) * (ahead > 0 ? 1 : 0);
        half3 haze = lerp(_GlowColor.rgb, _BloodGlowColor.rgb, smoothstep(0, 1, _GraveyardBlood)) * glow * (0.55 + 0.9 * wisps);

        // Less of it in front of a red moon, or the dark seas drown in it.
        sky = lerp(sky, lit, disc * clear) + haze * (1 - 0.75 * disc * red);
        return half4(sky, 1);
    }
    ENDCG

    SubShader
    {
        Tags { "Queue" = "Background" "RenderType" = "Background" "PreviewType" = "Skybox" }
        Cull Off
        ZWrite Off
        // One pass a side, in the order in which Unity draws them.
        Pass { CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            sampler2D _FrontTex;
            half4 frag(V i) : SV_Target { return Sky(i, _FrontTex); }
        ENDCG }
        Pass { CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            sampler2D _BackTex;
            half4 frag(V i) : SV_Target { return Sky(i, _BackTex); }
        ENDCG }
        Pass { CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            sampler2D _LeftTex;
            half4 frag(V i) : SV_Target { return Sky(i, _LeftTex); }
        ENDCG }
        Pass { CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            sampler2D _RightTex;
            half4 frag(V i) : SV_Target { return Sky(i, _RightTex); }
        ENDCG }
        Pass { CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            sampler2D _UpTex;
            half4 frag(V i) : SV_Target { return Sky(i, _UpTex); }
        ENDCG }
        Pass { CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            sampler2D _DownTex;
            half4 frag(V i) : SV_Target { return Sky(i, _DownTex); }
        ENDCG }
    }
}
