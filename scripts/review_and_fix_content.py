import json

INPUT_FILE = "data/cleaned/pdf_dataset_final.jsonl"
OUTPUT_FILE = "data/cleaned/pdf_dataset_reviewed.jsonl"


def preview_text(text, max_chars=500):
    preview = text[:max_chars]

    if len(text) > max_chars:
        preview += "\n...\n[Preview truncated]"

    return preview


def main():
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        records = [json.loads(line) for line in f]

    print(f"Loaded {len(records)} records.\n")

    for i, rec in enumerate(records):
        print("=" * 80)
        print(f"[{i+1}/{len(records)}]")
        print(f"Title: {rec.get('title', '')}")
        print(f"Author: {rec.get('author', '')}")
        print("\n--- CONTENT PREVIEW ---\n")
        print(preview_text(rec["content"]))
        print("\n------------------------\n")

        action = input("Options: [k] keep, [t] trim, [e] edit, [v] view full, [s] skip: ").strip().lower()

        if action == "t":
            print("\nEnter the exact text you want to REMOVE from the beginning.")
            print("Tip: Copy a unique portion from the preview (e.g. '2276 - 9013)' or 'UCHE SAM')")
            
            to_remove = input("Text to remove: ").strip()

            if to_remove:
                if to_remove in rec["content"]:
                    # Remove everything BEFORE and INCLUDING that text
                    split_index = rec["content"].find(to_remove)
                    rec["content"] = rec["content"][split_index + len(to_remove):].lstrip()
                    print("✔ Text-based trim applied.")
                else:
                    print("⚠️ Text not found. No changes made.")

        elif action == "e":
            print("\nEnter new content (type 'END' on a new line to finish):\n")
            new_lines = []
            while True:
                line = input()
                if line.strip() == "END":
                    break
                new_lines.append(line)
            rec["content"] = "\n".join(new_lines)
            print("✔ Content replaced.")

        elif action == "v":
            print("\n--- FULL CONTENT ---\n")
            print(rec["content"][:2000])  # limit to avoid overload
            print("\n--- END ---\n")
            input("Press Enter to continue...")
            action = input("Now choose option: ").strip().lower()

        elif action == "k":
            print("✔ Keeping as is.")

        else:
            print("→ Skipped.")

        # Save immediately (VERY important)
        with open(OUTPUT_FILE, "a", encoding="utf-8") as out:
            out.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("\n✅ Done. Reviewed dataset saved.")


if __name__ == "__main__":
    main()