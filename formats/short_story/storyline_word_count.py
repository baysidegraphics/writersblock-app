"""Short Story Concept editor count; no content or persistence changes."""
import re

# Keep apostrophes and word-internal hyphens within a word. Punctuation alone
# is not a word. This page-specific convention leaves shared counters intact.
_WORD = re.compile(r"\b\w+(?:['\u2019\u2010\u2011-]\w+)*\b", re.UNICODE)

def count_words(text):
    return len(_WORD.findall(str(text or '')))

def working_count(context):
    from core.word_count import working_content
    return count_words(working_content(context,'concept_development').text)
