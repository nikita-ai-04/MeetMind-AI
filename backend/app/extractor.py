
import re


SPEAKER_PATTERN = re.compile(
    r"^\s*(?P<speaker>[A-Z][A-Za-z .'-]{0,35}):\s*(?P<text>.*)$",
    re.IGNORECASE
)

VAGUE_PATTERN = re.compile(
    r"^(?:I'll|I will|I'm going to|I am going to)\s+"
    r"(?:take care of it|handle it|do that|own it|"
    r"take care of this|handle this|do this|handle that|"
    r"take care of that)[.!?]?$",
    re.IGNORECASE
)

EXPLICIT_PATTERN = re.compile(
    r"^(?:Yes,\s*)?(?:I will|I'll|I can|"
    r"I am going to|I'm going to)\s+.+",
    re.IGNORECASE
)

IMPLICIT_PATTERN = re.compile(
    r"^(?:"
    r"(?:Please\s+)?(?:leave|assign|give)\s+.+?\s+to me"
    r"|count on me to\s+.+"
    r"|(?:I'm|I am) taking responsibility for\s+.+"
    r"|I'll handle\s+.+"
    r"|I will handle\s+.+"
    r"|I'll take on\s+.+"
    r"|I will take on\s+.+"
    r"|I can own\s+.+"
    r")[.!?]?$",
    re.IGNORECASE
)

DEADLINE_PATTERN = re.compile(
    r"\b(?:by|before)\s+"
    r"(Monday|Tuesday|Wednesday|Thursday|Friday|"
    r"Saturday|Sunday)"
    r"(?:\s+(morning|afternoon|evening))?",
    re.IGNORECASE
)


def split_sentences(text):
    return [
        match.group().strip()
        for match in re.finditer(r"[^.!?\n]+[.!?]?", text)
        if match.group().strip()
    ]


def get_deadline(text):
    match = DEADLINE_PATTERN.search(text)

    if not match:
        return None

    deadline = match.group(1)

    if match.group(2):
        deadline += " " + match.group(2)

    return deadline


def infer_action_from_context(sentence):
    patterns = [
        (
            r"(?:the|this|that|our|my)\s+(.+?)\s+"
            r"(?:needs to be|has to be|must be|should be)\s+"
            r"(completed|finished|ready|updated|prepared|"
            r"submitted|reviewed|sent|finalized)",
            {
                "completed": "Complete",
                "finished": "Finish",
                "ready": "Prepare",
                "updated": "Update",
                "prepared": "Prepare",
                "submitted": "Submit",
                "reviewed": "Review",
                "sent": "Send",
                "finalized": "Finalize"
            }
        )
    ]

    for pattern, verbs in patterns:
        match = re.search(pattern, sentence, re.IGNORECASE)

        if match:
            subject = match.group(1).strip()
            verb = verbs[match.group(2).lower()]
            return f"{verb} {subject}"

    return None


def clean_action(quote, commitment_type):
    action = quote.strip().rstrip(".!?")

    if commitment_type == "explicit":
        action = re.sub(
            r"^(?:Yes,\s*)?(?:I will|I'll|I can|"
            r"I'm going to|I am going to)\s+",
            "",
            action,
            flags=re.IGNORECASE
        )

    else:
        patterns = [
            (r"^(?:Please\s+)?(?:leave|assign|give)\s+(.+?)\s+to me$",
             r"Handle \1"),
            (r"^count on me to\s+(.+)$", r"\1"),
            (r"^(?:I'm|I am) taking responsibility for\s+(.+)$",
             r"Take responsibility for \1"),
            (r"^(?:I'll|I will)\s+handle\s+(.+)$",
             r"Handle \1"),
            (r"^(?:I'll|I will)\s+take on\s+(.+)$",
             r"Take on \1"),
            (r"^I can own\s+(.+)$", r"Own \1")
        ]

        for pattern, replacement in patterns:
            updated = re.sub(
                pattern,
                replacement,
                action,
                flags=re.IGNORECASE
            )

            if updated != action:
                action = updated
                break

    action = re.sub(
        r"\s+(?:by|before)\s+"
        r"(?:Monday|Tuesday|Wednesday|Thursday|Friday|"
        r"Saturday|Sunday)"
        r"(?:\s+(?:morning|afternoon|evening))?",
        "",
        action,
        flags=re.IGNORECASE
    ).strip()

    if not action:
        return None

    return action[0].upper() + action[1:]


def extract_actions(transcript: str):
    results = []
    seen_quotes = set()

    for line in transcript.splitlines():

        speaker_match = SPEAKER_PATTERN.match(line)

        if speaker_match:
            speaker = speaker_match.group("speaker").strip()
            text = speaker_match.group("text")
        else:
            speaker = None
            text = line

        sentences = split_sentences(text)

        for index, sentence in enumerate(sentences):

            quote = sentence
            evidence_quote = sentence
            commitment_type = None
            confidence = None
            action = None

            # 1. Check vague commitments FIRST.
            # They need the preceding sentence to identify the task.
            if VAGUE_PATTERN.match(sentence):

                if index == 0:
                    continue

                previous_sentence = sentences[index - 1]

                inferred_action = infer_action_from_context(
                    previous_sentence
                )

                if not inferred_action:
                    continue

                action = inferred_action
                commitment_type = "implicit"
                confidence = 0.62

                evidence_quote = (
                    previous_sentence + " " + sentence
                )

            # 2. Check explicit commitments.
            elif EXPLICIT_PATTERN.match(sentence):

                # Avoid treating implicit patterns as explicit.
                if IMPLICIT_PATTERN.match(sentence):
                    commitment_type = "implicit"
                    confidence = 0.76
                    action = clean_action(
                        sentence,
                        commitment_type
                    )

                else:
                    commitment_type = "explicit"
                    confidence = 0.88 if get_deadline(sentence) else 0.76
                    action = clean_action(
                        sentence,
                        commitment_type
                    )

            # 3. Check other implicit commitments.
            elif IMPLICIT_PATTERN.match(sentence):

                commitment_type = "implicit"
                confidence = 0.76
                action = clean_action(
                    sentence,
                    commitment_type
                )

            else:
                continue

            if not action:
                continue

            # Verify exact evidence in the original transcript.
            if evidence_quote not in transcript:
                continue

            if evidence_quote in seen_quotes:
                continue

            seen_quotes.add(evidence_quote)

            results.append({
                "action": action,
                "owner": speaker,
                "deadline": get_deadline(evidence_quote),
                "confidence": confidence,
                "commitment_type": commitment_type,
                "evidence": {
                    "quote": evidence_quote,
                    "speaker": speaker,
                    "verified": evidence_quote in transcript
                },
                "status": "needs_review"
            })

    return results
