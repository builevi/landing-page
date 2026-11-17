# Trường Alo: Sáng mai có tiết dạy

## Approved direction

- Unity 3D stylized casual spa game, targeting WebGL for classroom projection.
- Fixed camera, one cozy bedroom, an original teacher character and a butterfly fairy.
- Cream, forest green and warm light; large Vietnamese UI over a 3D scene.
- `approved-ui-concept.png` captures the approved layout and palette. It is a reference image, not a playable screen or an official product packshot.
- No advertising, purchases, accounts or online multiplayer in the first prototype. Teams play locally under a host.
- Use the existing builevi/landing-page repository, preserving its original landing-page archives.

## Play loop

1. Intro at 23:00: teacher returns from club and remembers tomorrow's lesson.
2. Choose one makeup remover: rose oil, winter melon micellar or lotus micellar.
3. Gently wash with Hung Yen turmeric cleanser.
4. Check the weekly mask schedule; tonight is scheduled.
5. Simulate 20 minutes of mask time in 20 seconds, then rinse.
6. Choose one toner: winter melon or Hau Giang lotus.
7. Morning classroom, final scoreboard and replay.

Teams start at 50 integer tenths (display 5,0 stars). Each incorrect answer deducts one tenth; retry without eliminating teams. One optional hint per team. Discussion timer is pacing, not a product efficacy measurement. No penalty for timeout specified: allow the host to continue discussion. Highest remaining score wins; ties share the win.

Wrong-answer line: “Ủa alo, cái spa làm ăn gì kỳ vậy? Trừ 0,1 sao!”

## Presentation

Fairy carries the selected prop; short care animation follows correct choices. Wrong answers trigger expressive comic reactions and score feedback, without damaged-skin effects. Keep questions readable from a projector. Questions in the source brief are examples; author revised wording around the actual interactions.

Use original character art and generic labeled placeholder props until official Cocoon images and usage directions are verified. Do not claim overnight skin changes or real email/product fulfillment. This is an educational classroom game.

## Implementation and verification targets

Prefer Universal 3D URP template, Unity LTS, and WebGL module. Keep source and assets under a dedicated Unity project subfolder. Do not commit Library, Temp, build outputs or credentials.

Required verification: C# compilation, progressing Play mode, all seven stages, wrong-answer retry and exact scoring, one hint per team, mask timing, both accepted toner branches, ties, replay reset, and a WebGL build loaded in a browser. A mockup or Editor installation alone is not a playable game.

## Current status

Design direction approved. Unity CLI 1.0.0, Unity Editor 6000.3.28f1 and WebGL are installed outside the repository. Account sign-in and Unity Personal activation succeeded. The Universal 3D project is in `TruongAlo/`; its first headless import completed successfully. No playable game or validated WebGL build exists yet.

### Cloud runtime workaround

The CLI project-creation command rejects the managed container's temporary-directory ownership. The Editor itself can create/import the official bundled URP template with an explicit log file. Use writable, private directories for `TMPDIR`, `XDG_CONFIG_HOME`, `XDG_DATA_HOME`, `XDG_RUNTIME_DIR`, `XDG_CACHE_HOME`, and especially `UPM_CACHE_ROOT`. The latter prevents Package Manager from writing to the restricted default home directory.

On this machine the Editor is `/workspace/unity-editors/6000.3.28f1/Editor/Unity`. Import was verified with `-batchmode -nographics -quit -projectPath /workspace/landing-page/TruongAlo -logFile /workspace/unity-tmp/import-project.log`, using the configured writable directories. Account credentials remain outside the repository. Live editor interaction, gameplay, rendering and WebGL build verification remain outstanding.
