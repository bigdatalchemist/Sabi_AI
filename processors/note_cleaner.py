import re


class NoteCleaner:

    @staticmethod
    def remove_page_artifacts(
        text: str
    ) -> str:

        lines = text.splitlines()

        cleaned = []

        for line in lines:

            stripped = line.strip()

            if not stripped:

                cleaned.append("")
                continue

            if re.fullmatch(
                r"\d+",
                stripped
            ):
                continue

            if re.fullmatch(
                r"page\s+\d+",
                stripped,
                flags=re.IGNORECASE
            ):
                continue

            cleaned.append(line)

        return "\n".join(cleaned)

    @staticmethod
    def normalize_whitespace(
        text: str
    ) -> str:

        text = text.replace(
            "\r\n",
            "\n"
        )

        text = text.replace(
            "\r",
            "\n"
        )

        text = re.sub(
            r"[ \t]+$",
            "",
            text,
            flags=re.MULTILINE
        )

        text = re.sub(
            r"\n{4,}",
            "\n\n\n",
            text
        )

        return text.strip()
    @staticmethod
    def prepare_note_boundaries(
        text: str
    ) -> str:

        #
        # Insert newline before:
        #
        # 1969. 176 Worthington...
        #
        # becomes:
        #
        # 1969.
        # 176 Worthington...
        #

        text = re.sub(
            r'([.!?"])'
            r'\s+'
            r'(\d{1,4})'
            r'(?=\s+[A-Z])',
            r'\1\n\2',
            text
        )

        return text

        return text
    @staticmethod
    def structure_notes(
        text: str
    ) -> str:

        if not text:
            return ""

        # -----------------------------------
        # Detect note starts
        # -----------------------------------

        pattern = re.compile(
            r"""
            ^
            \s*
            (\d{1,4})
            [.)]?
            \s+
            """,
            re.MULTILINE | re.VERBOSE
        )

        matches = list(
            pattern.finditer(text)
        )

        if len(matches) < 2:

            return (
                "[SECTION: NOTES]\n\n"
                + text.strip()
            )

        candidates = []

        for match in matches:

            candidates.append(
                {
                    "number": int(
                        match.group(1)
                    ),
                    "start": match.start(),
                    "end": match.end()
                }
            )

        # -----------------------------------
        # Find sequential chains
        # -----------------------------------

        chains = []
        current_chain = []

        for candidate in candidates:

            if not current_chain:

                current_chain = [candidate]
                continue

            expected = (
                current_chain[-1]["number"]
                + 1
            )

            if (
                candidate["number"]
                == expected
            ):

                current_chain.append(
                    candidate
                )

            else:

                if len(current_chain) >= 2:

                    chains.append(
                        current_chain
                    )

                current_chain = [
                    candidate
                ]

        if len(current_chain) >= 2:

            chains.append(
                current_chain
            )

        if not chains:

            return (
                "[SECTION: NOTES]\n\n"
                + text.strip()
            )

        structured = [
            "[SECTION: NOTES]"
        ]

        # -----------------------------------
        # Build notes
        # -----------------------------------

        for chain in chains:

            for i, note in enumerate(
                chain
            ):

                start = note["start"]

                if i < len(chain) - 1:

                    end = (
                        chain[i + 1]
                        ["start"]
                    )

                else:

                    end = len(text)

                note_content = (
                    text[start:end]
                    .strip()
                )

                note_content = re.sub(
                    r'^\s*\d{1,4}[.)]?\s+',
                    '',
                    note_content
                )

                note_content = re.sub(
                    r'\s+',
                    ' ',
                    note_content
                ).strip()

                structured.append(
                    f"\n[NOTE "
                    f"{note['number']}"
                    f"]\n"
                    f"{note_content}"
                )

        return "\n".join(
            structured
        )

    @classmethod
    def clean(
        cls,
        text: str
    ) -> str:

        if not text:
            return ""

        text = cls.remove_page_artifacts(
            text
        )

        text = cls.normalize_whitespace(
            text
        )

        text = cls.prepare_note_boundaries(
            text
        )

        for n in [1, 50, 100, 150, 200, 250, 260]:
            if re.search(fr'\b{n}\b', text):
                print(f"Found {n}")

        text = cls.structure_notes(
            text
        )

        return text