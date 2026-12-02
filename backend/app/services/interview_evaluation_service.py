import re


def normalize_text(text):

    text = text.lower()

    text = re.sub(
        r"[^a-z0-9\s]",
        " ",
        text
    )

    return text


def evaluate_answer(answer_text, expected_topics):

    normalized_answer = normalize_text(answer_text)

    words = normalized_answer.split()

    word_count = len(words)

    # Find expected topics present in the answer.
    matched_topics = []

    for topic in expected_topics:

        normalized_topic = normalize_text(topic)

        if normalized_topic in normalized_answer:
            matched_topics.append(topic)

    # Topic coverage score.
    if expected_topics:

        topic_score = (
            len(matched_topics) / len(expected_topics)
        ) * 100

    else:
        topic_score = 0

    # Answer detail score.
    if word_count >= 80:
        detail_score = 100

    elif word_count >= 50:
        detail_score = 80

    elif word_count >= 25:
        detail_score = 60

    elif word_count >= 10:
        detail_score = 40

    else:
        detail_score = 20

    # Final score.
    final_score = (
        topic_score * 0.70
        + detail_score * 0.30
    )

    strengths = []

    improvements = []

    if matched_topics:

        strengths.append(
            "The answer covers some important expected concepts."
        )

    else:

        improvements.append(
            "Include more concepts relevant to the question."
        )

    if word_count >= 25:

        strengths.append(
            "The answer contains a reasonable amount of detail."
        )

    else:

        improvements.append(
            "Provide a more detailed explanation with examples."
        )

    if len(matched_topics) < len(expected_topics):

        improvements.append(
            "Cover the remaining important concepts."
        )

    feedback = (
        "Your answer has been evaluated based on expected topic coverage "
        "and answer detail. Improve the explanation by covering all "
        "important concepts and providing relevant examples."
    )

    return {

        "score": round(final_score, 2),

        "topic_score": round(topic_score, 2),

        "detail_score": round(detail_score, 2),

        "matched_topics": matched_topics,

        "word_count": word_count,

        "strengths": strengths,

        "improvements": improvements,

        "feedback": feedback
    }