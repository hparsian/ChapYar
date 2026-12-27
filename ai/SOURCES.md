# Local inference assets

* corners.onnx is the unmodified DocAligner LCNet100 heatmap model from [DocsaidLab](https://github.com/DocsaidLab/DocAligner) under Apache-2.0. Retrieved via the published model ID in [ml-web-scanner](https://github.com/andor83/ml-web-scanner/blob/7425834/scripts/download-models.mjs) and matched against its checksums.json. ChapYar hosts this file locally.
* ori.onnx is the unmodified [PP-LCNet_x1_0_doc_ori_onnx](https://huggingface.co/PaddlePaddle/PP-LCNet_x1_0_doc_ori_onnx) inference.onnx from PaddlePaddle under Apache-2.0. See LICENSE-Apache for both models.
* geometry/quad.js and worker/postprocess.js are type-stripped JavaScript from andor83/ml-web-scanner commit 7425834. See LICENSE-scanner and NOTICE-scanner.
* ONNX Runtime Web 1.22.0 WASM files from Microsoft via jsDelivr npm distribution. See ORT-LICENSE and ORT-ThirdPartyNotices.txt.
* The app loads only the requested model on demand. No user image is sent to any model provider.
