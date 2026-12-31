"""Revision-specific scalar witnesses for previously decoded containers."""

from __future__ import annotations

from typing import Any

from opendoc_formats.errors import InvalidDocumentError, ResourceLimitError, UnsupportedDocumentError
from opendoc_formats.native.pdf_source_integers import FilterNames, FilterParameters, SourceIntegers, reported
from opendoc_formats.native.pdf_syntax import Reference
from opendoc_formats.support.cancellation import checkpoint

Key = tuple[int, int, int]
ParameterValue = int | FilterNames | FilterParameters
Parameters = dict[str, tuple[Reference, ParameterValue]]


def assess_context(parameters: Parameters, integers: SourceIntegers, context: int, *,
                   item_limit: int, byte_limit: int, scope: str) -> dict[str, Any]:
    location = f'pdf:{scope}-parameters:xref={context}: '
    checkpoint()
    if integers.items >= item_limit:
        raise ResourceLimitError(location+'max_items exceeded by parameter assessment')
    integers.items += 1
    values: dict[str, Any] = {}
    row: dict[str, Any] = {'context_xref': context, 'status': 'matched-decoded-parameters',
                           'decoded_parameter_values': {}, f'{scope}_parameter_values': values,
                           'source_integer_observations': {}}
    changed_parents: set[str] = set()
    for field, (reference, decoded) in parameters.items():
        checkpoint()
        row['decoded_parameter_values'][field] = reported(decoded)
        # Parents precede children. A replaced array/dictionary no longer
        # witnesses the old child references in this revision.
        stage = field.partition('/')[0]
        if stage.partition('[')[0] in changed_parents or stage in changed_parents:
            continue
        try:
            read = (integers.read_filter if field.startswith('Filter')
                    else integers.read_parameters if isinstance(decoded, (dict, list))
                    else integers.read_length if field == 'Length' else integers.read)
            value, observations = read(reference, {context}, item_limit=item_limit,
                                       byte_limit=byte_limit, location=location+field+': ', explicit_primary=True)
        except (InvalidDocumentError, UnsupportedDocumentError) as error:
            reason = 'invalid' if isinstance(error, InvalidDocumentError) else 'unsupported'
            row.update(status=f'{reason}-{scope}-parameter', parameter=field, error=str(error),
                       parameter_reference={'object': reference.object, 'generation': reference.generation})
            break
        values[field] = observations[0]['value']
        row['source_integer_observations'][field] = observations
        if value != decoded:
            if isinstance(decoded, (list, dict)):
                changed_parents.add(field)
            row['status'] = 'changed-from-decoded-parameters'
    return row


def assess(parameters: dict[str, Parameters], integers: SourceIntegers,
           *, item_limit: int, byte_limit: int) -> dict[Key, dict[str, Any]]:
    if not parameters:
        return {}
    current = integers.sections[0]['offset']
    location = f'pdf:current-parameters:xref={current}: '
    _, index = integers.selection(current, item_limit=item_limit, location=location, explicit_primary=True)
    selected = set()
    for entry in index.values():
        checkpoint()
        integers.budget.tokens += 1
        if integers.budget.tokens > integers.budget.maximum:
            raise ResourceLimitError(location+'max_pdf_tokens exceeded by container selection')
        if entry['state'] != 'compressed':
            continue
        container = index.get(entry['object_stream'])
        if container is not None and container['state'] == 'uncompressed':
            key = entry['object_stream'], container['generation'], container['offset']
            if integers.view(key, current) in parameters:
                selected.add(key)
    return {key: assess_context(parameters[integers.view(key, current)], integers, current,
                                item_limit=item_limit,
                                byte_limit=byte_limit, scope='current') for key in sorted(selected)}
