"""Approved credit arithmetic and request envelopes; no account/session balances.

Not activated by importing this module. Durable reservations must authorize every
funded request before this policy is connected to the live provider boundary.
"""
from dataclasses import dataclass
from typing import Tuple

VERSION = 'wbs-credits-20261219-v2'
MODEL = 'gemini-3.5-flash-lite'
NUSD_PER_USD = 1_000_000_000
NUSD_PER_CREDIT = 20_000_000
INPUT_NUSD_PER_TOKEN = 300
OUTPUT_NUSD_PER_TOKEN = 2_500
TOKEN_HEADROOM = 1_024
ASSESSMENT_INPUT_CAP = 1_031_168
ASSESSMENT_OUTPUT_CAP = 16_384


@dataclass(frozen=True)
class Membership:
    name: str
    credits: int
    funding_nusd: int
    project_limit: int | None
    revision_limit: int | None
    stages: Tuple[int, ...]


MEMBERSHIPS = {
    'trial': Membership('7-Day Free Trial', 25, 500_000_000, 1, 0, (1, 2, 3)),
    'developer': Membership('Developer Edition', 150, 3_000_000_000, 5, 5, (1, 2, 3, 4)),
    'studio': Membership('Studio Edition', 300, 6_000_000_000, None, None, (1, 2, 3, 4, 5, 6)),
}

# Input budgets include instructions, references, continuity and count headroom.
FORMAT_UNITS = {
    'short_story': (16_384, 2_048),
    'novel_prose_novella': (65_536, 8_192),
    'biography_memoir': (65_536, 8_192),
    'poetry': (16_384, 2_048),
    'screenplay': (49_152, 4_096),
    'stage_play': (49_152, 4_096),
    'audiobook': (65_536, 8_192),
    'podcast_script': (32_768, 4_096),
    'youtube_shorts': (16_384, 2_048),
    'childrens_picture_book': (16_384, 2_048),
    'childrens_interactive_educational': (32_768, 4_096),
}


def nonnegative(value):
    if type(value) is not int or value < 0:
        raise ValueError('Credit arithmetic requires nonnegative integer values.')
    return value


def expense(input_tokens, output_tokens, thinking_tokens=0):
    """Exact nano-USD at the approved rates; thinking is billed output."""
    return (nonnegative(input_tokens) * INPUT_NUSD_PER_TOKEN
            + (nonnegative(output_tokens) + nonnegative(thinking_tokens)) * OUTPUT_NUSD_PER_TOKEN)


def credits_for(cost_nusd):
    """Ceil(1.25 * USD / 0.02), without binary floating-point rounding."""
    value = nonnegative(cost_nusd)
    return 0 if value == 0 else max(1, (value * 5 + 4 * NUSD_PER_CREDIT - 1) // (4 * NUSD_PER_CREDIT))


@dataclass(frozen=True)
class CallBudget:
    input_cap: int
    output_cap: int
    count_headroom: int = TOKEN_HEADROOM

    def __post_init__(self):
        if (type(self.input_cap) is not int or type(self.output_cap) is not int
                or type(self.count_headroom) is not int or self.count_headroom < 0
                or self.input_cap <= self.count_headroom or self.output_cap <= 0
                or self.input_cap > 1_048_576 or self.output_cap > 65_536):
            raise ValueError('Unsupported Gemini request allowance.')

    @property
    def maximum_nusd(self):
        return expense(self.input_cap, self.output_cap)

    def validate(self, counted_tokens):
        if nonnegative(counted_tokens) + self.count_headroom > self.input_cap:
            raise ValueError('The complete request needs a larger credit quote. No source was truncated.')


@dataclass(frozen=True)
class Quote:
    action: str
    format_id: str
    calls: Tuple[CallBudget, ...]

    @property
    def maximum_nusd(self):
        return sum(call.maximum_nusd for call in self.calls)

    @property
    def maximum_credits(self):
        return credits_for(self.maximum_nusd)

    def document(self):
        return {'version': VERSION, 'model': MODEL, 'action': self.action,
                'format_id': self.format_id, 'maximum_credits': self.maximum_credits,
                'maximum_nusd': self.maximum_nusd,
                'calls': [{'input_cap': c.input_cap, 'output_cap': c.output_cap,
                           'count_headroom': c.count_headroom} for c in self.calls]}


def quote(action, format_id, *, assessment_input=None):
    if format_id not in FORMAT_UNITS:
        raise ValueError('No approved funded-credit schedule for this format.')
    if action == 'concept':
        # One initial proposal and at most ONE conditional cleanup, under ONE quote.
        calls = (CallBudget(16_384, 1_536), CallBudget(4_096, 1_536))
    elif action == 'quill':
        calls = (CallBudget(32_768, 2_048),)
    elif action in ('plot_options', 'outline'):
        calls = (CallBudget(32_768, 8_192),)
    elif action in ('draft_unit', 'rewrite_unit', 'polish_unit', 'production_unit', 'page_turn_preview'):
        calls = (CallBudget(*FORMAT_UNITS[format_id]),)
    elif action == 'full_short_story_rewrite' and format_id == 'short_story':
        calls = (CallBudget(16_384, 8_192),)
    elif action == 'large_unit':
        calls = (CallBudget(65_536, 16_384),)
    elif action == 'extended_unit':
        calls = (CallBudget(131_072, 16_384),)
    elif action in ('editorial_assessment', 'publisher_assessment'):
        cap = nonnegative(assessment_input) if assessment_input is not None else 32_000
        if cap > ASSESSMENT_INPUT_CAP:
            raise ValueError('The complete assessment exceeds the existing model preflight allowance.')
        # Existing assessment preflight separately reserves 1,024 context tokens.
        # Price the complete counted prompt, without subtracting that margin twice.
        calls = (CallBudget(max(cap, 1), ASSESSMENT_OUTPUT_CAP, count_headroom=0),)
    else:
        raise ValueError('The action requires an explicit approved credit quote.')
    return Quote(action, format_id, calls)


def low_credit_notice(edition, remaining):
    nonnegative(remaining)
    membership = MEMBERSHIPS.get(edition)
    if edition not in ('developer', 'studio') or remaining * 5 > membership.credits:
        return ''
    return (f'{remaining} of your {membership.credits} included Writer Credits are currently available (20% or less). '
            'No personal Gemini API key is required while sufficient included credits remain. '
            'To prepare for continued AI use after they are exhausted, follow the Personal API Key Setup guide. '
            'Google bills authorized personal-key use separately; a failed personal key does not switch to included funding.')


def permitted(edition, format_id, stage, *, legacy_rights=None):
    """Only use a server-verified edition. Never infer it from email or price."""
    if legacy_rights is not None:
        return (format_id, stage) in legacy_rights
    member = MEMBERSHIPS.get(edition)
    return bool(member and format_id in FORMAT_UNITS and stage in member.stages
                and (edition != 'trial' or format_id == 'short_story'))

# Deliberately NO new word-count ceiling: the existing Short Story rules remain
# authoritative. Token request budgets are not membership manuscript word limits.
