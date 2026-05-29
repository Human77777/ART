from dataclasses import dataclass


IMPORTANT_HEADINGS = [
    "responsibilities",
    "requirements",
    "qualifications",
    "preferred",
    "skills",
    "what you will do",
    "what you'll do",
    "what we are looking for",
    "role",
    "岗位职责",
    "任职要求",
    "职位要求",
    "资格要求",
    "优先条件",
    "加分项",
    "技能要求",
]

NOISE_HEADINGS = [
    "about us",
    "company overview",
    "who we are",
    "why join us",
    "benefits",
    "perks",
    "compensation",
    "salary",
    "equal opportunity",
    "diversity",
    "privacy",
    "location",
    "公司介绍",
    "关于我们",
    "福利",
    "薪资",
    "待遇",
    "平等机会",
    "隐私",
]

NOISE_PHRASES = [
    "equal opportunity employer",
    "we are an equal opportunity",
    "medical insurance",
    "dental insurance",
    "vision insurance",
    "401k",
    "paid time off",
    "salary range",
    "background check",
    "accommodation",
    "privacy policy",
    "福利待遇",
    "五险一金",
    "公司文化",
    "团建",
    "带薪年假",
]


@dataclass
class CleanedJobDescription:
    raw_text: str
    cleaned_text: str
    removed_sections: list[str]
    summary: str


def clean_job_description(job_description: str) -> CleanedJobDescription:
    blocks = split_blocks(job_description)
    kept: list[str] = []
    removed: list[str] = []
    skipping_noise_section = False

    for block in blocks:
        if is_noise_heading(block):
            removed.append(block)
            skipping_noise_section = True
        elif skipping_noise_section and not is_important_block(block):
            removed.append(block)
        elif is_noise_block(block):
            removed.append(block)
            skipping_noise_section = False
        elif is_important_block(block) or not kept:
            kept.append(block)
            skipping_noise_section = False
        else:
            kept.append(block)
            skipping_noise_section = False

    cleaned = "\n\n".join(kept).strip()
    if len(cleaned) < max(80, len(job_description.strip()) * 0.1):
        cleaned = job_description.strip()
        removed = []

    return CleanedJobDescription(
        raw_text=job_description,
        cleaned_text=cleaned,
        removed_sections=summarize_removed_sections(removed),
        summary=build_cleaning_summary(cleaned, removed),
    )


def split_blocks(text: str) -> list[str]:
    normalized_lines = [line.strip() for line in text.splitlines()]
    blocks: list[str] = []
    current: list[str] = []

    for line in normalized_lines:
        if not line:
            if current:
                blocks.append("\n".join(current).strip())
                current = []
            continue
        current.append(line)

    if current:
        blocks.append("\n".join(current).strip())

    return blocks or [text.strip()]


def is_noise_block(block: str) -> bool:
    lowered = block.lower()
    first_line = lowered.splitlines()[0].strip(" :-")
    return any(heading in first_line for heading in NOISE_HEADINGS) or any(
        phrase in lowered for phrase in NOISE_PHRASES
    )


def is_noise_heading(block: str) -> bool:
    lowered = block.lower().strip(" :-")
    return len(block.splitlines()) == 1 and any(
        heading == lowered or heading in lowered for heading in NOISE_HEADINGS
    )


def is_important_block(block: str) -> bool:
    lowered = block.lower()
    first_line = lowered.splitlines()[0].strip(" :-")
    return any(heading in first_line for heading in IMPORTANT_HEADINGS)


def summarize_removed_sections(removed: list[str]) -> list[str]:
    summaries: list[str] = []
    for block in removed:
        first_line = next((line.strip() for line in block.splitlines() if line.strip()), "")
        if first_line:
            summaries.append(first_line[:120])
    return summaries[:8]


def build_cleaning_summary(cleaned: str, removed: list[str]) -> str:
    kept_words = len(cleaned.split())
    if removed:
        return (
            f"Kept job-relevant content for matching and removed {len(removed)} likely non-requirement section(s). "
            f"Cleaned JD length: about {kept_words} words."
        )
    return f"Used the full JD for matching. Cleaned JD length: about {kept_words} words."
