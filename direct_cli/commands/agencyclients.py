"""
AgencyClients commands
"""

import click

from ..api import create_client
from ._execute import execute_request
from ._get import make_get_command
from ..i18n import t
from ..output import handle_api_errors, print_error
from ..utils import (
    assert_not_runtime_deprecated,
    build_client_update_item,
    build_notification_update,
    parse_client_setting_specs,
    parse_csv_strings,
    parse_email_subscription_specs,
    parse_grant_specs,
    parse_tin_info,
)


def _build_notification(
    notification_email,
    notification_lang,
    send_account_news,
    send_warnings,
):
    """Build Notification object from typed flags."""
    notification = {}
    if notification_email:
        notification["Email"] = notification_email
    if notification_lang:
        notification["Lang"] = notification_lang
    if notification_email:
        subscriptions = []
        if send_account_news is not None:
            subscriptions.append(
                {
                    "Option": "RECEIVE_RECOMMENDATIONS",
                    "Value": "YES" if send_account_news else "NO",
                }
            )
        if send_warnings is not None:
            subscriptions.append(
                {
                    "Option": "TRACK_POSITION_CHANGES",
                    "Value": "YES" if send_warnings else "NO",
                }
            )
        if subscriptions:
            notification["EmailSubscriptions"] = subscriptions
    return notification


@click.group()
def agencyclients():
    """Manage agency clients"""


def _agencyclients_criteria(ids, logins=None, archived=None, **_):
    """SelectionCriteria for ``agencyclients get``: mandatory ``Archived`` plus
    an optional ``Logins`` list (this resource has no ``--ids`` filter)."""
    criteria = {"Archived": archived}
    if logins:
        criteria["Logins"] = parse_csv_strings(logins)
    return criteria


get = make_get_command(
    agencyclients,
    create_client,
    default_fields_key="agencyclients",
    help_text="Get agency clients",
    include_ids=False,
    extra_options=(
        click.option("--logins", help="Comma-separated client logins"),
        click.option(
            "--archived",
            type=click.Choice(["YES", "NO"]),
            default="NO",
            show_default=True,
            help="Filter archived clients",
        ),
    ),
    criteria_builder=_agencyclients_criteria,
    nested_field_options=(
        (
            "--contract-field-names",
            "ContractFieldNames",
            (
                "Comma-separated ContractFieldNames "
                "(e.g. Number,Date,Price,Type,ActionType). "
                "Sent as separate top-level request parameter per the "
                "AgencyClientsGetRequest WSDL."
            ),
        ),
        (
            "--contragent-field-names",
            "ContragentFieldNames",
            (
                "Comma-separated ContragentFieldNames "
                "(e.g. Name,Phone,EpayNumber,RegNumber). "
                "Sent as separate top-level request parameter per the "
                "AgencyClientsGetRequest WSDL."
            ),
        ),
        (
            "--contragent-tin-info-field-names",
            "ContragentTinInfoFieldNames",
            (
                "Comma-separated ContragentTinInfoFieldNames (e.g. TinType,Tin). "
                "Sent as separate top-level request parameter per the "
                "AgencyClientsGetRequest WSDL."
            ),
        ),
        (
            "--organization-field-names",
            "OrganizationFieldNames",
            (
                "Comma-separated OrganizationFieldNames "
                "(e.g. Name,EpayNumber,RegNumber,OkvedCode). "
                "Sent as separate top-level request parameter per the "
                "AgencyClientsGetRequest WSDL."
            ),
        ),
        (
            "--tin-info-field-names",
            "TinInfoFieldNames",
            (
                "Comma-separated TinInfoFieldNames (e.g. TinType,Tin). "
                "Sent as separate top-level request parameter per the "
                "AgencyClientsGetRequest WSDL."
            ),
        ),
    ),
)


@agencyclients.command()
@click.option("--login", required=True, help="Client login")
@click.option("--first-name", required=True, help="First name")
@click.option("--last-name", required=True, help="Last name")
@click.option("--currency", required=True, help="Account currency")
@click.option("--notification-email", help="Notification email")
@click.option("--notification-lang", help="Notification language")
@click.option(
    "--send-account-news/--no-send-account-news",
    default=None,
    help="Enable or disable account news notifications",
)
@click.option(
    "--send-warnings/--no-send-warnings",
    default=None,
    help="Enable or disable warning notifications",
)
@click.option("--dry-run", is_flag=True, help="Show request without sending")
@click.pass_context
@handle_api_errors
def add(
    ctx,
    login,
    first_name,
    last_name,
    currency,
    notification_email,
    notification_lang,
    send_account_news,
    send_warnings,
    dry_run,
):
    """Add agency client"""
    assert_not_runtime_deprecated("agencyclients", "add")

    body = {
        "method": "add",
        "params": {
            "Login": login,
            "FirstName": first_name,
            "LastName": last_name,
            "Currency": currency,
            "Notification": _build_notification(
                notification_email,
                notification_lang,
                send_account_news,
                send_warnings,
            ),
        },
    }

    execute_request(ctx, "agencyclients", body, dry_run, create_client)


@agencyclients.command(name="add-passport-organization")
@click.option("--name", required=True, help="Organization name")
@click.option("--currency", required=True, help="Account currency")
@click.option("--notification-email", required=True, help="Notification email")
@click.option(
    "--notification-lang",
    required=True,
    type=click.Choice(["RU", "UK", "EN", "TR"]),
    help="Notification language",
)
@click.option(
    "--email-subscription",
    "email_subscriptions",
    multiple=True,
    help="Notification subscription as OPTION=YES|NO",
)
@click.option(
    "--setting", "settings", multiple=True, help="Client setting as OPTION=YES|NO"
)
@click.option("--grant", "grants", multiple=True, help="Grant as PRIVILEGE=YES|NO")
@click.option("--tin-type", help="TIN type")
@click.option("--tin", help="Taxpayer identification number")
@click.option(
    "--send-account-news/--no-send-account-news",
    default=None,
    help="Enable or disable account news notifications",
)
@click.option(
    "--send-warnings/--no-send-warnings",
    default=None,
    help="Enable or disable warning notifications",
)
@click.option("--dry-run", is_flag=True, help="Show request without sending")
@click.pass_context
@handle_api_errors
def add_passport_organization(
    ctx,
    name,
    currency,
    notification_email,
    notification_lang,
    email_subscriptions,
    settings,
    grants,
    tin_type,
    tin,
    send_account_news,
    send_warnings,
    dry_run,
):
    """Add passport organization agency client"""
    if not notification_email.strip():
        raise click.UsageError(t("Provide a non-empty --notification-email"))
    notification = _build_notification(
        notification_email, notification_lang, send_account_news, send_warnings
    )
    subscriptions = notification.get("EmailSubscriptions", [])
    subscriptions.extend(
        parse_email_subscription_specs(list(email_subscriptions)) or []
    )
    if not subscriptions:
        raise click.UsageError(
            t("Provide --email-subscription or an account news or warning flag")
        )
    if len({item["Option"] for item in subscriptions}) != len(subscriptions):
        raise click.UsageError(t("Specify each email subscription only once"))
    notification["EmailSubscriptions"] = subscriptions

    params = {"Name": name, "Currency": currency, "Notification": notification}
    if settings:
        params["Settings"] = parse_client_setting_specs(list(settings))
    if grants:
        permissions = parse_grant_specs(list(grants)) or []
        values = {item["Privilege"]: item["Value"] for item in permissions}
        if len(values) != len(permissions):
            raise click.UsageError(t("Specify each grant privilege only once"))
        if values.get("IMPORT_XLS") == "YES" and values.get("EDIT_CAMPAIGNS") != "YES":
            raise click.UsageError(t("IMPORT_XLS=YES requires EDIT_CAMPAIGNS=YES"))
        params["Grants"] = permissions
    if tin and not tin_type:
        raise click.UsageError(t("--tin requires --tin-type"))
    if tin_type:
        params["TinInfo"] = parse_tin_info(tin_type, tin)

    body = {"method": "addPassportOrganization", "params": params}

    execute_request(ctx, "agencyclients", body, dry_run, create_client)


@agencyclients.command(name="add-passport-organization-member")
@click.option(
    "--passport-organization-login", required=True, help="Passport organization login"
)
@click.option("--role", required=True, help="Organization member role")
@click.option("--invite-email", help="Invitation email")
@click.option("--invite-phone", help="Invitation phone")
@click.option("--dry-run", is_flag=True, help="Show request without sending")
@click.pass_context
@handle_api_errors
def add_passport_organization_member(
    ctx, passport_organization_login, role, invite_email, invite_phone, dry_run
):
    """Invite user to passport organization"""
    if not invite_email and not invite_phone:
        raise click.UsageError(
            t("Provide at least one of --invite-email or --invite-phone")
        )

    send_invite_to = {}
    if invite_email:
        send_invite_to["Email"] = invite_email
    if invite_phone:
        send_invite_to["Phone"] = invite_phone

    body = {
        "method": "addPassportOrganizationMember",
        "params": {
            "PassportOrganizationLogin": passport_organization_login,
            "Role": role,
            "SendInviteTo": send_invite_to,
        },
    }

    execute_request(ctx, "agencyclients", body, dry_run, create_client)


@agencyclients.command()
@click.option(
    "--client-id", required=True, type=click.IntRange(min=1), help="Client ID"
)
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
@click.option("--grant", "grants", multiple=True, help="Grant as PRIVILEGE=YES|NO")
@click.option("--clear-grants", is_flag=True, help="Clear all grants")
@click.option("--dry-run", is_flag=True, help="Show request without sending")
@click.pass_context
@handle_api_errors
def update(
    ctx,
    client_id,
    client_info,
    phone,
    notification_email,
    notification_lang,
    email_subscriptions,
    settings,
    tin_type,
    tin,
    grants,
    clear_grants,
    dry_run,
):
    """Update agency client"""
    if grants and clear_grants:
        raise click.UsageError(t("--grant and --clear-grants are mutually exclusive"))

    notification = build_notification_update(
        notification_email,
        notification_lang,
        parse_email_subscription_specs(list(email_subscriptions)),
    )
    client_data = {
        "ClientId": client_id,
        **build_client_update_item(
            client_info,
            phone,
            notification,
            parse_client_setting_specs(list(settings)),
            parse_tin_info(tin_type, tin),
        ),
    }
    if grants:
        client_data["Grants"] = parse_grant_specs(list(grants))
    if clear_grants:
        client_data["Grants"] = []
    if len(client_data) == 1:
        raise click.UsageError(t("Provide at least one field to update"))

    body = {"method": "update", "params": {"Clients": [client_data]}}

    execute_request(ctx, "agencyclients", body, dry_run, create_client)


@agencyclients.command()
@click.option(
    "--id", "client_id", required=True, type=click.IntRange(min=1), help="Client ID"
)
@click.pass_context
def delete(ctx, client_id):
    """Delete agency client (not supported by API)"""
    print_error(
        t(
            "Agency clients cannot be deleted via the Yandex Direct API. "
            "The API only supports add, update, and get operations."
        )
    )
    raise click.Abort()
