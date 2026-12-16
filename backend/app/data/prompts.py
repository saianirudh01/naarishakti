from dataclasses import dataclass

from app.schemas.chat import PromptId


@dataclass(frozen=True, slots=True)
class PromptDefinition:
    prompt_id: PromptId
    topic: str
    question: str


PROMPTS: tuple[PromptDefinition, ...] = (
    PromptDefinition("cycle_tracking", "Menstrual cycle tracking", "How can I track my menstrual cycle?"),
    PromptDefinition(
        "reproductive_health_visit",
        "Reproductive health",
        "What questions can I ask at a reproductive health visit?",
    ),
    PromptDefinition("first_prenatal_visit", "Pregnancy", "What can I ask at my first prenatal visit?"),
    PromptDefinition(
        "perimenopause_changes",
        "Menopause",
        "What changes are common during perimenopause?",
    ),
    PromptDefinition("pcos_overview", "PCOS", "What is PCOS?"),
    PromptDefinition(
        "cycle_wellness",
        "Women's wellness",
        "How can I track changes in my sleep or energy across my cycle?",
    ),
)

PROMPT_BY_ID: dict[str, PromptDefinition] = {prompt.prompt_id: prompt for prompt in PROMPTS}
VALID_PROMPT_IDS = tuple(prompt.prompt_id for prompt in PROMPTS)


def get_prompt(prompt_id: str) -> PromptDefinition:
    return PROMPT_BY_ID[prompt_id]

