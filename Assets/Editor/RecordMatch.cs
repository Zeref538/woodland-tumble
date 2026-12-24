using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;

// Plays one scripted match with fake key presses and saves every 2nd frame (30 a second).
// The pictures become docs/media/match.mp4 and gameplay.gif through Tools/make_page_media.py 120 398.
// Unity.exe -batchmode -silent-test -projectPath . -executeMethod RecordMatch.Run -logFile Build/record.log
[InitializeOnLoad]
static class RecordMatch
{
    const string On = "Woodland.Record", Folder = "Build/recording";
    static Keyboard keyboard;
    static int frame, lastFrame, shot, endFrame;

    static RecordMatch() { EditorApplication.update += Tick; }

    public static void Run()
    {
        EditorSceneManager.OpenScene("Assets/Scenes/WoodlandTumble.unity");
        SessionState.SetBool(On, true);
        EditorApplication.isPlaying = true;
    }

    static void Tick()
    {
        if (!SessionState.GetBool(On, false) || !EditorApplication.isPlaying) return;
        var game = WoodlandGame.Instance;
        if (game == null || Time.frameCount == lastFrame) return;
        lastFrame = Time.frameCount;
        frame++;
        if (keyboard == null) { Prepare(game); return; }
        // The title animation needs a moment before the menus accept a choice.
        if (frame == 240) StartMatch(game);
        if (frame <= 240) return;

        Scout ember = game.players[0], marin = game.players[1];
        InputSystem.QueueStateEvent(keyboard, new KeyboardState(Keys(game, ember, marin).ToArray()));
        if (frame % 2 == 0) GameValidation.Capture($"{Folder}/{shot++:0000}.png");
        if (frame % 60 == 0) Debug.Log($"RECORD shot {shot} hits {ember.HitsRemaining}/{marin.HitsRemaining} x {ember.Body.position.x:0.0}/{marin.Body.position.x:0.0} {(marin.Downed ? "down " : "")}{(marin.RingOutFalling ? "falling" : "")}");
        if (endFrame == 0 && marin.RingOutFalling) endFrame = frame + 210;
        if (frame == endFrame || frame > 3000) {
            bool fell = endFrame > 0;
            Debug.Log($"RECORD_{(fell ? "DONE" : "TIMEOUT")}: {shot} pictures");
            SessionState.SetBool(On, false);
            EditorApplication.Exit(fell ? 0 : 1);
        }
    }

    static void Prepare(WoodlandGame game)
    {
        Directory.CreateDirectory(Folder);
        var input = Object.Instantiate(InputSystem.settings);
        input.editorInputBehaviorInPlayMode = InputSettings.EditorInputBehaviorInPlayMode.AllDeviceInputAlwaysGoesToGameView;
        input.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus;
        InputSystem.settings = input;
        // Without controllers the action icons show keyboard letters.
        foreach (var pad in Gamepad.all) InputSystem.DisableDevice(pad);
        game.RefreshGamepads();
        keyboard = InputSystem.AddDevice<Keyboard>();
        keyboard.MakeCurrent();
        Time.captureDeltaTime = 1f / 60;
    }

    static void StartMatch(WoodlandGame game)
    {
        game.ChooseMode(false);
        game.PreviewCharacter(System.Array.IndexOf(game.CharacterNames, "Ember"));
        game.ConfirmCharacter();
        game.PreviewCharacter(System.Array.IndexOf(game.CharacterNames, "Marin"));
        game.ConfirmCharacter();
        game.PreviewArena(1);
        game.StartSelectedMatch();
    }

    // Marin takes four of Ember's five squares, Ember answers with the ultimate, then pushes Marin into the hole.
    static List<Key> Keys(WoodlandGame game, Scout ember, Scout marin)
    {
        var keys = new List<Key>();
        if (!game.playing || marin.RingOutFalling) return keys;
        bool tap = frame % 16 < 4;
        float gap = marin.Body.position.x - ember.Body.position.x;
        if (marin.Downed || ember.UltimateUsed) {
            if (ember.UltimateActive) return keys;
            // Stop short of the hole and kick the last stretch, or Ember falls in too.
            bool nearHole = marin.Downed && ember.Body.position.x > 4.2f;
            if (gap > 1.1f && !nearHole) keys.Add(Key.D);
            else if (tap && !ember.ActionBusy) keys.Add(marin.Downed ? Key.Y : Key.T);
        } else if (ember.HitsRemaining > 1) {
            if (gap > 1.2f) keys.Add(Key.LeftArrow);
            // A press during a swing queues a second punch, and Ember needs one square left.
            else if (tap && !marin.ActionBusy) keys.Add(Key.I);
        } else if (tap) keys.Add(Key.H);
        return keys;
    }
}
