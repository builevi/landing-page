# Stage 1 — bedroom review

Scope: a static 3D bedroom, original stylized teacher character and fixed camera. Gameplay, fairy animations, quizzes, scoring and later scenes must wait for the owner's approval.

Open this folder in Unity 6000.3.28f1 with Universal RP. Review `Assets/Scenes/BedroomReview.unity` in Game view at 16:9. The scene contains editable geometry, saved materials and real lighting; it does not use the approved concept image as a backdrop.

The character is an initial rounded 3D art prototype, without a final rig or animation. Bottles are generic placeholder props, not official Cocoon packaging. A moonlit window, 23:00 wall clock and phone reminder establish the story.

`Assets/Editor/BedroomStageBuilder.cs` constructs the scene through Unity APIs. The menu **Truong Alo → Build Stage 1 Bedroom** rebuilds the scene and its materials; save edits elsewhere before rebuilding. This command replaces the active scene with the generated review scene.

Expected review outputs are under the repository's `Docs/Design/Stage1/`. Review composition, character silhouette, face, palette and lighting before authorizing stage 2.

The included Noto Sans font is licensed under the SIL Open Font License; see `Assets/Art/Fonts/LICENSE.txt`.
