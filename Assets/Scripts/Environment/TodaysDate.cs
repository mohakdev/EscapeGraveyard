using System;
using System.Globalization;
using UnityEngine;

/// <summary>Writes today's real date on a TextMesh. Used on the missing poster that has no face yet.</summary>
[RequireComponent(typeof(TextMesh))]
public class TodaysDate : MonoBehaviour
{
    [Tooltip("How the date is written. d is the day, MMMM the month's name, yyyy the year.")]
    [SerializeField] string format = "d MMMM yyyy";

    TextMesh label;
    DateTime shown;

    void Awake() => label = GetComponent<TextMesh>();

    // Checked all the time, because the date changes under a player who is still here at midnight.
    void Update()
    {
        if (shown == DateTime.Today)
            return;
        shown = DateTime.Today;
        label.text = shown.ToString(format, CultureInfo.InvariantCulture);
    }
}
