# FDE Cohort 3 (2026-04): Module 4 labs

Module 4 is RAG and LLM deployment. These four notebooks go with the GPU session (Tech Friday): how an LLM runs, how it fits on a GPU, the speed metrics, serving with vLLM, and quantization. Labs are practice: nothing to hand in and nothing graded. We may not get through all of them in the session, so finish the rest at home.

**On Colab:** pick a GPU runtime (Runtime → Change runtime type → T4 GPU). The saved outputs were run on an L4, so your timings on a T4 will differ.

Run them in this order: 00, 04, 01, 02 (the session's order: the fundamentals, fitting on a GPU, the metrics, serving many people).

| Notebook | What you do |
|---|---|
| [00 · LLM fundamentals](00_llm_fundamentals.ipynb) · [Open in Colab](https://colab.research.google.com/github/hamzafarooq/multi-agent-course/blob/main/FDE-04-labs/00_llm_fundamentals.ipynb) | Watch a small model turn text into tokens and tokens into a reply, one pass at a time, with and without the KV cache |
| [04 · Quantization from scratch](04_quantization_from_scratch.ipynb) · [Open in Colab](https://colab.research.google.com/github/hamzafarooq/multi-agent-course/blob/main/FDE-04-labs/04_quantization_from_scratch.ipynb) | Quantize weights to 8 and 4 bits by hand, then with LLM Compressor, and compare size, speed and accuracy in vLLM |
| [01 · Inference metrics from scratch](01_inference_metrics_from_scratch.ipynb) · [Open in Colab](https://colab.research.google.com/github/hamzafarooq/multi-agent-course/blob/main/FDE-04-labs/01_inference_metrics_from_scratch.ipynb) | Measure TTFT, ITL, TPOT and end-to-end time on a streamed reply, and see how they change with prompt length |
| [02 · vLLM serving basics](02_vllm_serving_basics.ipynb) · [Open in Colab](https://colab.research.google.com/github/hamzafarooq/multi-agent-course/blob/main/FDE-04-labs/02_vllm_serving_basics.ipynb) | Serve a model with vLLM, call it like the OpenAI API, and load-test it from 1 to 64 users at once |

Notebooks by Ali Shafique and Hamza Farooq.
