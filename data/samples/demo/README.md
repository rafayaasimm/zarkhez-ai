# Demo photos (public dataset samples)

22 photos for the demo, picked from the eval set because the fine-tuned model gets them right
(or correctly says "retake" / "not sure"). Model outputs were re-run on 2026-11-27 and are in
`demo_manifest.csv`.

**In the demo, call these "public dataset samples (CC BY 4.0)", not our own field photos.**
They are test photos: none was used to train the model. Rows with
`source_never_used_in_training = yes` come from photo sources the model never saw at all
(the strongest proof). The wheat and rice-blast photos come from the same datasets as some training photos.

Credit (CC BY 4.0): John Innes Centre wheat images (zenodo.org/records/7573133), RiceLeaf-06-2777
(data.mendeley.com/datasets/4sdw6gstgs), RiceLeafBD (kx9rx8p2mz), RiceLeafDisease-BD5 (sjkptpgv79),
IARI wheat leaf rust (th422bg4yd), Soil Moisture dataset (skcc44yvvg), CoSEV cotton (y7544ghy3y).

| Folder | Shows |
|---|---|
| wheat_yellow_rust, wheat_brown_rust, wheat_healthy | confident wheat answers (scores 0.94 to 0.99) |
| rice_brown_spot, rice_healthy, rice_leaf_blast | confident rice answers (0.81 to 0.99) |
| retake_not_a_leaf | soil photo -> "Invalid" -> ask for a retake |
| retake_other_crop | cotton leaf -> "Invalid" -> ask for a retake |
| not_sure | wheat leaf on black cloth -> model's top guess is a rice label (0.21) -> "not sure, ask your officer" |
