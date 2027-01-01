"""
Leads commands
"""

import click

from ..api import client_from_ctx, create_client
from ..i18n import t
from ..output import format_output, handle_api_errors
from ..utils import (
    build_common_params,
    get_default_fields,
    parse_field_names_option,
    parse_ids,
)

# LeadFieldEnum includes optional data beyond the default projection.
LEAD_FIELDS = (
    "Id",
    "SubmittedAt",
    "TurboPageId",
    "TurboPageName",
    "Data",
    "Comment",
    "TrackingParams",
)


@click.group()
def leads():
    """Manage leads"""


@leads.command()
@click.option(
    "--turbo-page-ids",
    required=True,
    help="Comma-separated turbo page IDs",
)
@click.option("--limit", type=int, help="Limit number of results")
@click.option("--datetime-from", help="DateTimeFrom in YYYY-MM-DDTHH:MM:SS format")
@click.option("--datetime-to", help="DateTimeTo in YYYY-MM-DDTHH:MM:SS format")
@click.option("--fetch-all", is_flag=True, help="Fetch all pages")
@click.option("--format", "output_format", default="json", help="Output format")
@click.option("--output", help="Output file")
@click.option("--fields", help="Comma-separated field names")
@click.option("--dry-run", is_flag=True, help="Show request without sending")
@click.pass_context
@handle_api_errors
def get(
    ctx,
    turbo_page_ids,
    limit,
    datetime_from,
    datetime_to,
    fetch_all,
    output_format,
    output,
    fields,
    dry_run,
):
    """Get leads"""
    field_names = parse_field_names_option("FieldNames", fields) or get_default_fields(
        "leads"
    )
    unknown = [name for name in field_names if name not in LEAD_FIELDS]
    if unknown:
        raise click.UsageError(
            t("Unknown --fields value(s): {arg0}. Allowed: {arg1}.").format(
                arg0=", ".join(unknown), arg1=", ".join(LEAD_FIELDS)
            )
        )

    criteria = {"TurboPageIds": parse_ids(turbo_page_ids)}
    if datetime_from:
        criteria["DateTimeFrom"] = datetime_from
    if datetime_to:
        criteria["DateTimeTo"] = datetime_to

    params = build_common_params(
        criteria=criteria, field_names=field_names, limit=limit
    )

    body = {"method": "get", "params": params}

    if dry_run:
        format_output(body, "json", None)
        return

    client = client_from_ctx(ctx, create_client)
    result = client.leads().post(data=body)

    if fetch_all:
        items = []
        for item in result().iter_items():
            items.append(item)
        format_output(items, output_format, output)
    else:
        data = result().extract()
        format_output(data, output_format, output)
