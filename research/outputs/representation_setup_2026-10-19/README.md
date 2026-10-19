# Four-way development comparison

Download and unzip venture-model-comparison.zip. Run bash "$HOME/Downloads/venture-model-comparison/run-comparison.sh". The launcher locates an existing Python environment and uses the original local MiniLM checkpoint. It downloads nothing and makes no package changes. If unzip creates a different folder name, adjust the path.

The runner verifies dataset/fold hashes and original checkpoint file hashes. It fits four fixed classifiers using identical saved D7 folds. It does not score H8, fine-tune MiniLM, search hyperparameters, select thresholds or deploy changes. Private reviewer notes are absent. Upload the results ZIP printed at completion.

The two TF-IDF methods ran in this workspace: mean F1 65.3% original versus 63.6% structured. P@5 was 64% for both. Original metrics reproduce the earlier D7 comparison to numerical tolerance. These are development results, not H8 test results. Embeddings remain pending because the checkpoint is absent here. No improvement is established by structuring descriptions alone.

Config frozen in GitHub commit d7ed70c6cf28417f951281541c548a7917fd2ded before execution. The complete run re-executes both TF-IDF methods on the Mac alongside embeddings for a consistent runtime. Results are stored in a new timestamped directory and ZIP; previous outputs are not overwritten.
