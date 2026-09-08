# Held-out run interruption and recovery record

## Observed state

- Planned run: 2,782 Qwen2.5:14b judgments on frozen items 50–156.
- Original start: 7 September 2026, 18:28 IST.
- Last recorded progress: 400 judgments.
- Result file last modified: 7 September 2026, 19:16:31 IST.
- Checked 8 September 2026, 16:43–16:44 IST.
- Initial sandboxed `kill -0` and local HTTP checks returned failures. These
  were later shown to be sandbox restrictions, not reliable process evidence.
- The log ended at the 400 progress marker and contained no exception.
- No held-out outcome fields were inspected.

At 18:24 IST, the file contained 1,200 unique planned keys, its timestamp had
advanced to 18:17, `lsof` showed the original Python PID 40708 still owning the
output file, and Ollama PID 29926 listening on port 11434. The run had resumed
without being relaunched. The exact reason for the long pause is unknown; host
sleep or service suspension is plausible but not established.

## Recovery rule

The previous collector is append-only and would duplicate work if the original
command were repeated after a genuine termination. The new opt-in `--resume`
path:

1. reads only `item_id`, `identity`, `cue_site`, `order`, `judge`, and
   `mitigation` from existing rows;
2. aborts on malformed rows or duplicate logical keys;
3. aborts if any existing key is outside the frozen run plan;
4. skips exactly the existing planned keys;
5. leaves prompts, model settings, items, conditions, and output schema
   unchanged.

If the live process genuinely terminates, first confirm that no process owns the
output file. Then run the frozen command with both `--resume` and `--dry-run`.
Its completed and remaining counts must sum to 2,782. Only after that validation
may `--dry-run` be removed to start the resumed collection.
