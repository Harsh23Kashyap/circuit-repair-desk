# Sources and credits

- VeriThoughts, arXiv:2505.20302v3, and the authors' `wilyub/VeriThoughts` artifact informed the selected verification pipeline. The paper was read in full, including its nine numbered figures. The author repository was inspected at f44c2af999de62bd27e90e73ce9cbd4f97fbe55c. It had no discoverable license file; its source is not vendored here. Our command wrapper is independently written. An isolated reference identifier-renaming function was compared locally against our transformation.
- `wilyub/VeriThoughtsBenchmark`, Hugging Face revision 83179e5d881234f47fd783d03af22510cd9c6c35, declares MIT in its dataset card. The original JSONL is fetched separately, checked by checksum, and excluded from this repository. Per-row input hashes, actual result records and compressed verification receipts are retained for audit.
- Yosys and YoWASP-Yosys provide formal checks. Their licenses and dependencies apply to their respective distributions; they are installed from pinned packages, not embedded in the website.
- Design guidance includes the owner's UI skill and Damir Sokolovsky's Unslop, revision 620163eedb3529d9cd23a3994ed8d287d06f760d, CC BY 4.0: https://github.com/heydamir/unslop. The page's hardware-bench layout and figures are original implementation work.
- The source/edit/text-size utility was adapted from this portfolio's earlier sites. The private audit harness uses axe-core 4.10; that testing dependency is excluded from the public site.

No paper figures, model outputs from unrun generations, or third-party research-site layouts are presented as our own. Development assistance is acknowledged on the page.
