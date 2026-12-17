"""Actual Gemini model/token preflight, without character estimates or truncation."""
from datetime import datetime, timezone

NO_RETRY = {'retry_options': {'attempts': 1}}
OUTPUT_BUDGET = 16_384
SAFETY_TOKENS = 1_024


def preflight(backend, prompt):
    client = getattr(backend, 'client', None)
    requested = getattr(backend, 'model_name', None)
    if client is None or not isinstance(requested, str) or not requested:
        raise ValueError('The assessment AI is not configured.')
    try:
        model = client.models.get(model=requested, config={'http_options': NO_RETRY})
        input_limit = model.input_token_limit
        output_limit = model.output_token_limit
        if (type(input_limit) is not int or type(output_limit) is not int
                or input_limit <= 0 or output_limit < 4_096):
            raise ValueError('The model did not supply usable input/output token limits.')
        resolved = getattr(model, 'name', None)
        if not isinstance(resolved, str) or not resolved:
            raise ValueError('The model capability response did not identify its model.')
        output_budget = min(OUTPUT_BUDGET, output_limit)
        count = client.models.count_tokens(model=resolved, contents=prompt,
            config={'http_options': NO_RETRY})
        tokens = count.total_tokens
        if type(tokens) is not int or tokens <= 0:
            raise ValueError('The model tokenizer did not return a valid complete-request token count.')
    except Exception as exc:
        raise ValueError('Incomplete assessment: actual Gemini capabilities/token count could not be verified. No assessment-generation request was made.') from exc
    # Input/output limits are reported separately. Reserving output and a margin
    # inside the input ceiling is deliberately conservative and never truncates data.
    if tokens + output_budget + SAFETY_TOKENS > input_limit:
        raise ValueError(f'Incomplete assessment: complete request is {tokens} input tokens; model limit is {input_limit}, with {output_budget} output tokens and {SAFETY_TOKENS} safety tokens reserved. No material was truncated and no assessment-generation request was made.')
    return dict(requested_model=requested, resolved_model=resolved,
        model_version=str(getattr(model, 'version', '') or ''), input_token_limit=input_limit,
        output_token_limit=output_limit, complete_input_tokens=tokens,
        output_budget=output_budget, safety_tokens=SAFETY_TOKENS,
        checked_at=datetime.now(timezone.utc).isoformat(), strategy='complete-manuscript-single-request')
