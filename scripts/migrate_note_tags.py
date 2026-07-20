import json
import re
from pathlib import Path

INPUT_FILE = Path(
    "data/cleaned/notes1.jsonl"
)

OUTPUT_FILE = Path(
    "data/cleaned/notes_v2.jsonl"
)


NOTE_PATTERN = re.compile(
    r"\[NOTE\s+(\d+)\]"
)


def migrate_note_tags(text: str) -> str:

    return NOTE_PATTERN.sub(
        lambda m: f"[NOTE E{m.group(1)}]",
        text
    )


def main():

    count = 0

    with (
        INPUT_FILE.open(
            "r",
            encoding="utf-8"
        ) as infile,
        OUTPUT_FILE.open(
            "w",
            encoding="utf-8"
        ) as outfile
    ):

        for line in infile:

            try:

                record = json.loads(line)

            except json.JSONDecodeError as e:

                print(f"\nError on line {count}")

                print(e)

                error_pos = e.pos

                start = max(0, error_pos - 202)
                end = min(len(line), error_pos + 202)

                print("\n========== Around Error ==========\n")
                print(line[start:end])
                print("\n==================================\n")

                raise

            if (
                record.get("record_type")
                == "note"
            ):

                record["content"] = (
                    migrate_note_tags(
                        record["content"]
                    )
                )

                count += 1

            outfile.write(
                json.dumps(
                    record,
                    ensure_ascii=False
                )
                + "\n"
            )

    print(
        f"✓ Updated {count} note records."
    )


if __name__ == "__main__":

    main()