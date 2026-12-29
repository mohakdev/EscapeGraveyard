using UnityEngine;

/// <summary>Steam, rain and drifting fog in the credits. They run by themselves in the game; this shows them at any moment in the editor.</summary>
[RequireComponent(typeof(ParticleSystem))]
public class ShotParticles : ShotPart
{
    [Tooltip("Seconds it has already been going when the picture begins.")]
    [SerializeField] float before = 6f;

    ParticleSystem system;
    float shown = -1f;

    public override void Show(float time)
    {
        if (system == null)
            system = GetComponent<ParticleSystem>();
        if (Application.isPlaying)
        {
            // Started once per picture, and already under way.
            if (time < shown || shown < 0f)
            {
                system.Simulate(before + time, true, true);
                system.Play();
            }
            shown = time;
            return;
        }
        system.Simulate(before + time, true, true);
    }

    void OnDisable() => shown = -1f;
}
