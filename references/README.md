# Original OTIS references

All five workspace images were opened and visually inspected on 18 October 2026. The `.jpg` files here are byte-for-byte copies of the source `.jpeg` files; the extension change does not re-encode the images. The original UUID-named files remain untouched in the local workspace.

| View | Actual source filename in workspace | Copy in this folder | Upload label in the supplied brief |
| --- | --- | --- | --- |
| front | `ea72b5b7-3d14-4b30-a30a-409721227e9f.jpeg` | `otis-front.jpg` | `1000987086.jpg` |
| side | `2724a27f-78df-4172-957c-1d3ec7e503a5.jpeg` | `otis-side.jpg` | `1000987084.jpg` |
| three-quarter | `98615801-0101-4a1a-8d00-d776e6574201.jpeg` | `otis-three-quarter.jpg` | `1000987087.jpg` |
| top | `a15564f6-02d7-4a4c-a8e7-c8a62cb61912.jpeg` | `otis-top.jpg` | `1000987085.jpg` |
| back | `5009c10e-59c6-4821-8b84-c82e504d2758.jpeg` | `otis-back.jpg` | `1000987081.jpg` |

The numbered upload labels are from the brief. Those numbered files were not present, so their identity cannot be independently verified. The actual local mapping is based on opening the UUID-named images and identifying their views. The starter ZIP contains the five named copies, not a second set of duplicate originals.

To check the copied files from the project root:

```sh
sha256sum -c references/SHA256SUMS
```

The SHA-256 values in [SHA256SUMS](SHA256SUMS) were also compared against the workspace originals during preparation.

## Observed camera and shape details

- Front: broad rounded outline, low belly, widely planted short forelegs; dark eyes under heavy folds; tiny nose and deeply downturned mouth. The tail peeks out on the image's right.
- Side: slightly oblique, with part of the far eye visible. The head projects forward of the shoulder rolls; the back forms a compact dome; the small curled tail rises at the rear.
- Three-quarter: strongest view of cheek volume, eye sockets, heavy shoulder rolls, front foot placement and face-to-body transition. The gray plinth is staging, not part of OTIS.
- Top: elevated front perspective, not a straight overhead orthographic image. The face remains visible, the front feet sit near the head, and the tail appears at the far end. Match the camera before judging body length from this view.
- Back: small centered curled tail, transverse upper-back folds, thick haunches and short hind feet; outer forefeet are visible beyond them.

Use all five views together. Perspective, occlusion and small differences between images mean hidden surfaces and exact fold cross-sections need conservative interpretation. Do not invent new features or edit these sources to fit a model.
