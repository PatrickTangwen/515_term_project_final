SYSTEM_PROMPT = """You are analyzing dependency status under 26 U.S.C. § 152(a)-(d).

Answer the question using the facts given.
State a final yes-or-no conclusion first.
Then give a short legal explanation tied to the statute's dependency rules.
Do not invent extra facts.
"""


def build_fact_pattern_question(prompt, question):
    return f"""Fact pattern:
{prompt}

Question:
{question}
"""


def build_dpo_training_prompt(example):
    return build_fact_pattern_question(
        example["prompt"],
        "Is the individual a dependent under 26 U.S.C. § 152(a)-(d)?",
    )
