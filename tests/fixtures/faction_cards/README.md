These are lossless crops of the user's 2560 x 1440 WARDOGS screenshots.
The crop is `(960, 540, 1600, 900)`, giving 640 x 360 images that retain the
dialog, all three complete cards, borders, hover fills, and player counts.
No colors or card states were changed.

`b`, `r`, and `g` mean blue, red, and green; `1` means available.

| Fixture | Blue | Red | Green |
| --- | --- | --- | --- |
| b0r1g0.png | unavailable | available | unavailable |
| b1r0g0.png | available | unavailable | unavailable |
| b1r0g1.png | available | unavailable | available |
| b1r1g1.png | available | available | available |

The available green cards include the green hover background that previously
caused the detector to mistake the background for part of the emblem.

Run the real-capture tests with:

```powershell
dotnet test --filter "FullyQualifiedName~DetectionTests|FullyQualifiedName~MonitorTests"
```

Expected states and approximate emblem coordinates are annotated in the tests;
they do not come from the detector's output. Tests use simulated mouse input and
never send clicks to Windows or the game.
