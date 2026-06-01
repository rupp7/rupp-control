from __future__ import annotations

from .models import ModelRoleConfig, ModelRoleConfigPatch, ModelRoleName
from .openai_provider import openai_status
from .storage import SQLiteStore
from .utils import now_iso


def ensure_model_role_defaults(store: SQLiteStore) -> None:
    existing = {config.id for config in store.list_model_role_configs()}
    now = now_iso()
    openai = openai_status(store)
    openai_provider = "openai-cloud"
    local_provider = "ollama-local"
    fallback_provider = "deterministic-local"
    for config in [
        ModelRoleConfig(id="alfonzo_executive", roleName="alfonzo_executive", primaryProvider=openai_provider, primaryModel="gpt-5.1-mini", secondaryProvider=local_provider, secondaryModel="llama3.1:8b", fallbackProvider=fallback_provider, fallbackModel="local-orchestrator-rules", reasoningLevel="high", notes="Primary executive planning path. Guided live default uses a cheaper OpenAI model, Ollama secondary, and deterministic emergency fallback.", updatedAt=now),
        ModelRoleConfig(id="critic_risk", roleName="critic_risk", primaryProvider=openai_provider, primaryModel="gpt-5.1-mini", secondaryProvider=local_provider, secondaryModel="llama3.1:8b", fallbackProvider=fallback_provider, fallbackModel="risk-rules", reasoningLevel="high", notes="Risk and policy reasoning on cheaper OpenAI default.", updatedAt=now),
        ModelRoleConfig(id="research", roleName="research", primaryProvider=openai_provider, primaryModel="gpt-5.1-mini", secondaryProvider=local_provider, secondaryModel="llama3.1:8b", fallbackProvider=fallback_provider, fallbackModel="research-rules", reasoningLevel="medium", notes="Research and trend synthesis. Use cheaper model by default.", updatedAt=now),
        ModelRoleConfig(id="drafting", roleName="drafting", primaryProvider=openai_provider, primaryModel="gpt-5.1-mini", secondaryProvider=local_provider, secondaryModel="llama3.1:8b", fallbackProvider=fallback_provider, fallbackModel="draft-rules", reasoningLevel="medium", notes="Drafting and copy support.", updatedAt=now),
        ModelRoleConfig(id="classification", roleName="classification", primaryProvider=fallback_provider, primaryModel="classification-rules", secondaryProvider=openai_provider, secondaryModel="gpt-5.1-nano", fallbackProvider=fallback_provider, fallbackModel="classification-rules", reasoningLevel="low", notes="Cheap deterministic classification by default.", updatedAt=now),
        ModelRoleConfig(id="summarization", roleName="summarization", primaryProvider=openai_provider, primaryModel="gpt-5.1-mini", secondaryProvider=local_provider, secondaryModel="llama3.1:8b", fallbackProvider=fallback_provider, fallbackModel="summary-rules", reasoningLevel="low", notes="Short summaries.", updatedAt=now),
        ModelRoleConfig(id="ecommerce_ideation", roleName="ecommerce_ideation", primaryProvider=openai_provider, primaryModel="gpt-5.1-mini", secondaryProvider=local_provider, secondaryModel="llama3.1:8b", fallbackProvider=fallback_provider, fallbackModel="commerce-ideation-rules", reasoningLevel="medium", notes="Product ideation should use a real model when configured; fallback is clearly labeled.", updatedAt=now),
        ModelRoleConfig(id="mail_drafting", roleName="mail_drafting", primaryProvider=openai_provider, primaryModel="gpt-5.1-mini", secondaryProvider=local_provider, secondaryModel="llama3.1:8b", fallbackProvider=fallback_provider, fallbackModel="email-draft-rules", reasoningLevel="medium", notes="Draft-only mail writing. Sending remains approval-gated.", updatedAt=now),
        ModelRoleConfig(id="code_review_planning", roleName="code_review_planning", primaryProvider=openai_provider, primaryModel="gpt-5.1", secondaryProvider="codex-cli", secondaryModel="Codex CLI", fallbackProvider=fallback_provider, fallbackModel="coding-plan-stub", reasoningLevel="high", notes="Planning only. File edits require approval.", updatedAt=now),
        ModelRoleConfig(id="fallback", roleName="fallback", primaryProvider=fallback_provider, primaryModel="local-fallback-rules", secondaryProvider=fallback_provider, secondaryModel="local-fallback-rules", fallbackProvider=fallback_provider, fallbackModel="local-fallback-rules", reasoningLevel="low", notes="Emergency/offline/test mode.", updatedAt=now),
    ]:
        if config.id not in existing:
            store.save_model_role_config(config)
    if openai.status in {"not_configured", "disabled", "configured"}:
        return


def update_model_role_config(store: SQLiteStore, config_id: str, patch: ModelRoleConfigPatch) -> ModelRoleConfig | None:
    return store.update_model_role_config(config_id, patch)


def role_name_for_agent_task(agent_name: str, division: str, task_type: str) -> ModelRoleName:
    lower_task = task_type.lower()
    lower_agent = agent_name.lower()
    if "alfonzo" in lower_agent or "boss agent" in lower_agent:
        return "alfonzo_executive"
    if "critic" in lower_agent or "risk" in lower_agent:
        return "critic_risk"
    if "e-commerce" in division or "commerce" in lower_agent or "etsy" in lower_agent or "shopify" in lower_agent:
        if "draft" in lower_task or "listing" in lower_task:
            return "drafting"
        return "ecommerce_ideation"
    if "mail" in division or "email" in lower_agent or "inbox" in lower_agent:
        return "mail_drafting" if "draft" in lower_task or "reply" in lower_task else "summarization"
    if "coding" in division or "builder" in lower_agent or "code" in lower_task:
        return "code_review_planning"
    if "class" in lower_task or "score" in lower_task:
        return "classification"
    if "summar" in lower_task:
        return "summarization"
    if "research" in lower_task or "trend" in lower_task or "scan" in lower_task:
        return "research"
    return "drafting" if "draft" in lower_task else "classification"
