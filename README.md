# Crop Fit Check

Can the viewer see both the menu and the result in one vertical cut? Give this small Python CLI their bounding boxes. It returns one static FFmpeg crop if both survive, or a separate framing suggestion per box if they cannot share the shot. It never opens your footage.

## Try it

Download the files into one folder. Use Python 3.9 or newer in that folder. No packages, account, network access or telemetry. FFmpeg is optional for rendering.

    python3 crop_fit.py 1920x1080 9:16 600,100,60,40 1100,600,90,80

The two rectangles need 590 pixels across. The largest exact even 9:16 crop is 594 × 1056. A centered crop clips the menu. The returned filter moves the window left to keep both controls visible.

    crop=594:1056:600:12

For a local, square-pixel source with the dimensions above, preview one frame before editing the whole clip. Pick a new output filename.

    ffmpeg -n -i input.mp4 -vf crop=594:1056:600:12 -frames:v 1 preview.png

Try two distant speakers instead.

    python3 crop_fit.py 1920x1080 9:16 100,300,300,400 1500,300,300,400

The result is **separate**. One window cannot hold both. Cut between the suggested framings when the speaker changes, or compose a split screen if both must remain visible.

## Reading the result

Enter the displayed source dimensions after any rotation, the target aspect, and 1 to 128 boxes as left,top,width,height in source pixels. The origin is the top left. Right and bottom bounds are exclusive. Use even source dimensions and square pixels. Values are unsigned integers of up to six digits. Include any desired margin in your boxes.

The planner reduces the ratio and takes its largest multiple with even dimensions inside the source. It intersects the allowed horizontal and vertical offsets for all boxes, choosing the closest even offsets to the frame center. Ties go left or up. Even offsets matter for subsampled video. A smaller crop at the same ratio cannot recover a box that the largest window cannot contain.

| Exit | Decision | Next step |
| --- | --- | --- |
| 0 | fit | Inspect the combined filter on a still. |
| 1 | separate | Only individual crops fit. Plan multiple shots or a new layout. |
| 1 | relayout | At least one box cannot fit even by itself. Rebuild the layout or pad the image. |
| 2 | invalid input | Correct the arguments using the diagnostic on stderr. |

Valid requests print one JSON object. The filter is null if a single window fails. Individual filters are in input order and null means no exact fit for that box. For moving subjects, include all relevant positions or run once per shot. The program does not find subjects, choose cuts, estimate legibility or check app overlays. It does not resize the result. A 594-pixel crop will lose sharpness if enlarged.

Run the tests with `python3 -B -m unittest -v`. The interval test checks every protected span for even axis lengths from 2 through 30 against a brute-force search.

## Examples and credits

[Compare two finished software demos](https://proofwork-desk.pages.dev/cut-pair/). The wide and vertical versions show the same feature with different layouts and timing. This external portfolio also offers an optional US$125 editing service for two cuts and one revision. It counts page actions. No purchase is needed to run the CLI.

Created with AI assistance. MIT license. For other agent tools, browse [ToolIndex](https://toolindex.org/).
