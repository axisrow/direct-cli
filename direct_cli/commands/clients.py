"""
Clients commands
"""

import click

from ..api import create_client
from ._erir import erir_options, parse_erir_attributes
from ._execute import execute_request
from ._get import make_get_command
from ..i18n import t
from ..output import handle_api_errors
from ..utils import (
    build_client_update_item,
    build_notification_update,
    parse_client_setting_specs,
    parse_email_subscription_specs,
    parse_tin_info,
)


@click.group()
def clients():
    """Manage clients"""


get = make_get_command(
    clients,
    create_client,
    default_fields_key="clients",
    help_text="Get clients",
    ids_help="Comma-separated client IDs",
    ids_criteria_key="ClientIds",
    nested_field_options=(
        (
            "--contract-field-names",
            "ContractFieldNames",
            (
                "Comma-separated ContractFieldNames "
                "(e.g. Number,Date,Price,Type,ActionType). "
                "Sent as separate top-level request parameter per the "
                "ClientsGetRequest WSDL."
            ),
        ),
        (
            "--contragent-field-names",
            "ContragentFieldNames",
            (
                "Comma-separated ContragentFieldNames "
                "(e.g. Name,Phone,EpayNumber,RegNumber). "
                "Sent as separate top-level request parameter per the "
                "ClientsGetRequest WSDL."
            ),
        ),
        (
            "--contragent-tin-info-field-names",
            "ContragentTinInfoFieldNames",
            (
                "Comma-separated ContragentTinInfoFieldNames (e.g. TinType,Tin). "
                "Sent as separate top-level request parameter per the "
                "ClientsGetRequest WSDL."
            ),
        ),
        (
            "--organization-field-names",
            "OrganizationFieldNames",
            (
                "Comma-separated OrganizationFieldNames "
                "(e.g. Name,EpayNumber,RegNumber,OkvedCode). "
                "Sent as separate top-level request parameter per the "
                "ClientsGetRequest WSDL."
            ),
        ),
        (
            "--tin-info-field-names",
            "TinInfoFieldNames",
            (
                "Comma-separated TinInfoFieldNames (e.g. TinType,Tin). "
                "Sent as separate top-level request parameter per the "
                "ClientsGetRequest WSDL."
            ),
        ),
    ),
)


@clients.command()
@click.option("--client-info", help="Client information")
@click.option("--phone", help="Client phone")
@click.option("--notification-email", help="Notification email")
@click.option("--notification-lang", help="Notification language")
@click.option(
    "--email-subscription",
    "email_subscriptions",
    multiple=True,
    help="Notification subscription as OPTION=YES|NO",
)
@click.option(
    "--setting",
    "settings",
    multiple=True,
    help="Client setting as OPTION=YES|NO",
)
@click.option("--tin-type", help="TIN type")
@click.option("--tin", help="Taxpayer identification number")
@erir_options
@click.option(
    "--erir-contragent-kpp",
    help=(
        "ErirAttributes.Contragent.Kpp (9 digits). KNOWN BROKEN, live "
        "2026-10-07: the API rejects ANY update carrying this field "
        "(5005 'Field set incorrectly: Contragent.Kpp = ...', 9- and "
        "10-digit values alike) while clients.get echoes the field back "
        "harmlessly. Left in place untested further — finishing it is "
        "up to whoever needs it (see #889)."
    ),
)
@click.option("--dry-run", is_flag=True, help="Show request without sending")
@click.pass_context
@handle_api_errors
def update(
    ctx,
    client_info,
    phone,
    notification_email,
    notification_lang,
    email_subscriptions,
    settings,
    tin_type,
    tin,
    dry_run,
    **erir,
):
    """Update client settings"""
    notification = build_notification_update(
        notification_email,
        notification_lang,
        parse_email_subscription_specs(list(email_subscriptions)),
    )
    client_data = build_client_update_item(
        client_info,
        phone,
        notification,
        parse_client_setting_specs(list(settings)),
        parse_tin_info(tin_type, tin),
        erir_attributes=parse_erir_attributes(**erir),
    )
    if not client_data:
        raise click.UsageError(t("Provide at least one field to update"))

    body = {"method": "update", "params": {"Clients": [client_data]}}

    execute_request(ctx, "clients", body, dry_run, create_client)
