#ifndef GRAVEYARD_FOG_FREE_INCLUDED
#define GRAVEYARD_FOG_FREE_INCLUDED

// The insides of buildings as boxes in world space, set by GraveyardFog.
#define MAX_FOG_FREE_BOXES 16
float4 _FogFreeMin[MAX_FOG_FREE_BOXES];
float4 _FogFreeMax[MAX_FOG_FREE_BOXES];
int _FogFreeCount;

// Metres from the nearest building, 0 inside one.
float DistanceToIndoors(float3 positionWS)
{
    float nearest = 1000000;
    for (int i = 0; i < _FogFreeCount; i++)
    {
        float3 gap = max(max(_FogFreeMin[i].xyz - positionWS, positionWS - _FogFreeMax[i].xyz), 0);
        nearest = min(nearest, dot(gap, gap));
    }
    return sqrt(nearest);
}

// How much of the straight line from a to b is in the open air, 0 to 1. The boxes must not overlap.
float OutdoorShare(float3 a, float3 b)
{
    float3 along = b - a;
    float3 perMetre = 1 / (abs(along) < 1e-5 ? 1e-5 : along);
    float indoors = 0;
    for (int i = 0; i < _FogFreeCount; i++)
    {
        float3 t0 = (_FogFreeMin[i].xyz - a) * perMetre, t1 = (_FogFreeMax[i].xyz - a) * perMetre;
        float3 enter = min(t0, t1), leave = max(t0, t1);
        float start = max(max(enter.x, enter.y), max(enter.z, 0));
        float end = min(min(leave.x, leave.y), min(leave.z, 1));
        indoors += max(end - start, 0);
    }
    return saturate(1 - indoors);
}
#endif
