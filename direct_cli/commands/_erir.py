"""ERIR options shared by clients and agencyclients update."""

import re

import click

from ..i18n import t
from ..utils import (
    build_erir_attributes,
    build_erir_contragent,
    build_erir_contract,
    build_erir_organization,
    CONTRACT_ACTION_TYPES,
    CONTRACT_SUBJECT_TYPES,
    CONTRACT_TYPES,
    parse_positive_decimal_amount,
    parse_tin_info,
)


def erir_options(func):
    """Expose the shared update fields, excluding Contragent.Kpp (#889)."""
    options = (
        click.option(
            "--erir-organization-name", help="ErirAttributes.Organization.Name"
        ),
        click.option("--erir-organization-kpp", help="ErirAttributes.Organization.Kpp"),
        click.option(
            "--erir-organization-epay-number",
            help="ErirAttributes.Organization.EpayNumber",
        ),
        click.option(
            "--erir-organization-reg-number",
            help="ErirAttributes.Organization.RegNumber",
        ),
        click.option(
            "--erir-organization-oksm-number",
            help="ErirAttributes.Organization.OksmNumber",
        ),
        click.option(
            "--erir-organization-okved-code",
            help="ErirAttributes.Organization.OkvedCode",
        ),
        click.option("--erir-contract-number", help="ErirAttributes.Contract.Number"),
        click.option(
            "--erir-contract-date", help="ErirAttributes.Contract.Date (YYYY-MM-DD)"
        ),
        click.option(
            "--erir-contract-type",
            type=click.Choice(sorted(CONTRACT_TYPES), case_sensitive=False),
            help="ErirAttributes.Contract.Type",
        ),
        click.option(
            "--erir-contract-action-type",
            type=click.Choice(sorted(CONTRACT_ACTION_TYPES), case_sensitive=False),
            help="ErirAttributes.Contract.ActionType",
        ),
        click.option(
            "--erir-contract-subject-type",
            type=click.Choice(sorted(CONTRACT_SUBJECT_TYPES), case_sensitive=False),
            help="ErirAttributes.Contract.SubjectType",
        ),
        click.option(
            "--erir-contract-is-agency-payment",
            type=click.Choice(["YES", "NO"], case_sensitive=False),
            help="ErirAttributes.Contract.IsAgencyPayment",
        ),
        click.option(
            "--erir-contract-price-amount",
            help="ErirAttributes.Contract.Price.Amount",
        ),
        click.option(
            "--erir-contract-price-including-vat",
            type=click.Choice(["YES", "NO"], case_sensitive=False),
            help="ErirAttributes.Contract.Price.IncludingVat",
        ),
        click.option("--erir-contragent-name", help="ErirAttributes.Contragent.Name"),
        click.option("--erir-contragent-phone", help="ErirAttributes.Contragent.Phone"),
        click.option(
            "--erir-contragent-epay-number",
            help="ErirAttributes.Contragent.EpayNumber",
        ),
        click.option(
            "--erir-contragent-reg-number",
            help="ErirAttributes.Contragent.RegNumber",
        ),
        click.option(
            "--erir-contragent-oksm-number",
            help="ErirAttributes.Contragent.OksmNumber",
        ),
        click.option(
            "--erir-contragent-tin-type",
            help="ErirAttributes.Contragent.TinInfo.TinType",
        ),
        click.option(
            "--erir-contragent-tin",
            help="ErirAttributes.Contragent.TinInfo.Tin",
        ),
    )
    for option in reversed(options):
        func = option(func)
    return func


def parse_erir_attributes(
    *,
    erir_organization_name,
    erir_organization_kpp,
    erir_organization_epay_number,
    erir_organization_reg_number,
    erir_organization_oksm_number,
    erir_organization_okved_code,
    erir_contract_number,
    erir_contract_date,
    erir_contract_type,
    erir_contract_action_type,
    erir_contract_subject_type,
    erir_contract_is_agency_payment,
    erir_contract_price_amount,
    erir_contract_price_including_vat,
    erir_contragent_name,
    erir_contragent_phone,
    erir_contragent_epay_number,
    erir_contragent_reg_number,
    erir_contragent_oksm_number,
    erir_contragent_tin_type,
    erir_contragent_tin,
    erir_contragent_kpp=None,
):
    price_amount = None
    if erir_contract_price_amount is not None:
        price_amount = parse_positive_decimal_amount(
            erir_contract_price_amount,
            "--erir-contract-price-amount",
        )
    if erir_contragent_kpp is not None and not re.fullmatch(
        r"\d{9}", erir_contragent_kpp
    ):
        raise click.UsageError(
            t("--erir-contragent-kpp must be exactly 9 digits (КПП format NNPPXXXCC)")
            + f", got {erir_contragent_kpp!r}"
        )
    return build_erir_attributes(
        organization=build_erir_organization(
            erir_organization_name,
            erir_organization_kpp,
            erir_organization_epay_number,
            erir_organization_reg_number,
            erir_organization_oksm_number,
            erir_organization_okved_code,
        ),
        contract=build_erir_contract(
            erir_contract_number,
            erir_contract_date,
            erir_contract_type,
            erir_contract_action_type,
            erir_contract_subject_type,
            erir_contract_is_agency_payment,
            price_amount,
            erir_contract_price_including_vat,
        ),
        contragent=build_erir_contragent(
            erir_contragent_name,
            erir_contragent_kpp,
            erir_contragent_phone,
            erir_contragent_epay_number,
            erir_contragent_reg_number,
            erir_contragent_oksm_number,
            parse_tin_info(
                erir_contragent_tin_type,
                erir_contragent_tin,
                "--erir-contragent-tin-type",
            ),
        ),
    )
