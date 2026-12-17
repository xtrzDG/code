from typed_time_provider import Microseconds, WallClock

from app.contracts.analytics import (
    OutreachNoticeFacilitatorContract,
    RecordProductEventFacilitatorContract,
)
from app.contracts.legal_text_registries import LegalTextRegistryContract
from app.contracts.passkeys import PasskeyCeremonyAdapterContract
from app.contracts.platform_admins import PlatformAdminRegistryContract
from app.contracts.registries import RequestRateLimitRegistryContract
from app.contracts.repositories.brand_repositories import BrandRepoContract
from app.contracts.repositories.business_repositories import BusinessRepoContract
from app.contracts.repositories.compliance_repositories import AuditLogRepoContract
from app.contracts.repositories.mfa_repositories import (
    MfaChallengeRepoContract,
    RecoveryCodeRepoContract,
    TotpFactorRepoContract,
)
from app.contracts.repositories.passkey_repositories import PasskeyRepoContract
from app.contracts.repositories.user_repositories import (
    OtpChallengeRepoContract,
    UserRepoContract,
    UserSessionRepoContract,
)
from app.contracts.support_access import SignInNoticeFacilitatorContract
from app.contracts.transformer_contract import TransformerContract
from app.contracts.use_case_contract import UseCaseContract
from app.schemas.configurations.app_settings import AppSettings
from app.schemas.constants.brands import BrandMemberRole
from app.schemas.constants.mfa import AuthLevel
from app.schemas.constants.users import BusinessMemberRole, LoginMethod
from app.schemas.domain.users import OtpChallengeDocument, UserDocument
from app.schemas.dto.mfa_login import MfaChallengeView, MfaRequiredView
from app.schemas.dto.users import LoginSessionView, UserView, VerifyOtpLoginCommand
from app.use_cases.shared.lapsed_invitations import LapsedInvitations
from app.use_cases.users.otp_login.login_challenge_consumption import (
    consume_login_challenge,
)
from app.use_cases.users.otp_login.login_check_limits import (
    refuse_too_frequent_code_checks,
)
from app.use_cases.users.otp_login.terms_acceptance import record_terms_acceptance
from app.use_cases.users.passkeys.second_step_offer import SecondStepOffer
from app.use_cases.users.sign_in_completion import SignInCompletion
from app.use_cases.users.sign_in_security_audit import SignInSecurityAudit


class VerifyOtpLoginUseCase(
    UseCaseContract[VerifyOtpLoginCommand, LoginSessionView | MfaRequiredView]
):
    """
    Check a one-time code and sign the person in.

    Checks are limited per challenge and per client network (ten minutes),
    and a challenge is locked after `otp_max_failed_attempts` wrong codes
    (`consume_login_challenge`). The user is found by phone or e-mail, or
    created on first login with the language chosen when the code was
    requested; the stored platform admin flag follows the admin lists.

    A person with a second factor (a passkey or an authenticator), and
    every platform admin (who sets one up then if they have none), gets no
    session yet: the answer is `mfa_required` with a five-minute second
    step naming how it can be answered (SecondStepOffer), and
    VerifyMfaLoginUseCase or VerifyPasskeySignInUseCase opens a two-factor
    session. Everyone else gets a
    one-factor session at once (SignInCompletion: the token is returned
    once, only its hash is stored, the login is audited and counted); an
    owner of a business or a brand among them is asked to set up a second
    factor (`second_factor_suggested`, at every such sign-in until they
    do). The
    first sign-in of an invited account ends its team invitations older
    than seven days (`LapsedInvitations`); a
    wrong code is audited as LOGIN_FAILED, the one that locks the code as
    OTP_LOCKED (`SignInSecurityAudit`). A new
    account keeps where its owner came from (the cabinet's attribution,
    never changed later), and the platform team hears of it unless it is
    a platform admin's (`announce_signup`, never failing the sign-in). The
    terms of service version the sign-in page showed is stored as accepted
    (`record_terms_acceptance`): continuing past the page's acceptance line
    accepts it.
    """

    def __init__(
        self,
        otp_challenge_repo: OtpChallengeRepoContract,
        user_repo: UserRepoContract,
        user_session_repo: UserSessionRepoContract,
        audit_log_repo: AuditLogRepoContract,
        user_view_transformer: TransformerContract[UserDocument, UserView],
        app_settings: AppSettings,
        wall_clock: WallClock[Microseconds],
        rate_limit_registry: RequestRateLimitRegistryContract,
        product_events: RecordProductEventFacilitatorContract,
        platform_admins: PlatformAdminRegistryContract,
        sign_in_notices: SignInNoticeFacilitatorContract,
        totp_factor_repo: TotpFactorRepoContract,
        mfa_challenge_repo: MfaChallengeRepoContract,
        legal_text_registry: LegalTextRegistryContract,
        passkey_repo: PasskeyRepoContract,
        recovery_code_repo: RecoveryCodeRepoContract,
        passkey_ceremony: PasskeyCeremonyAdapterContract,
        business_repo: BusinessRepoContract,
        brand_repo: BrandRepoContract,
        outreach_notices: OutreachNoticeFacilitatorContract,
    ) -> None:
        self._outreach_notices: OutreachNoticeFacilitatorContract = outreach_notices
        self._business_repo: BusinessRepoContract = business_repo
        self._brand_repo: BrandRepoContract = brand_repo
        self._lapsed_invitations: LapsedInvitations = LapsedInvitations(
            business_repo, audit_log_repo
        )
        self._otp_challenge_repo: OtpChallengeRepoContract = otp_challenge_repo
        self._user_repo: UserRepoContract = user_repo
        self._app_settings: AppSettings = app_settings
        self._wall_clock: WallClock[Microseconds] = wall_clock
        self._rate_limit_registry: RequestRateLimitRegistryContract = (
            rate_limit_registry
        )
        self._second_step: SecondStepOffer = SecondStepOffer(
            mfa_challenge_repo,
            totp_factor_repo,
            passkey_repo,
            recovery_code_repo,
            passkey_ceremony,
            wall_clock,
            app_settings.sessions.is_admin_passkey_required,
        )
        self._platform_admins: PlatformAdminRegistryContract = platform_admins
        self._legal_text_registry: LegalTextRegistryContract = legal_text_registry
        self._security_audit: SignInSecurityAudit = SignInSecurityAudit(
            audit_log_repo, user_repo, app_settings
        )
        self._sign_in: SignInCompletion = SignInCompletion(
            user_session_repo,
            audit_log_repo,
            user_view_transformer,
            app_settings,
            wall_clock,
            product_events,
            platform_admins,
            sign_in_notices,
        )

    def run(
        self, input_data: VerifyOtpLoginCommand
    ) -> LoginSessionView | MfaRequiredView:
        now: Microseconds = self._wall_clock.now_unix()
        refuse_too_frequent_code_checks(
            self._rate_limit_registry,
            self._app_settings,
            input_data.challenge_id,
            input_data.client_ip_address,
            now,
        )
        challenge: OtpChallengeDocument = consume_login_challenge(
            self._otp_challenge_repo,
            self._app_settings,
            input_data.challenge_id,
            input_data.code,
            now,
            self._security_audit,
            input_data.client_ip_address,
        )
        user, is_new_user = self._find_or_create_user(challenge, input_data, now)
        if is_new_user and not user.is_platform_admin:
            self._outreach_notices.announce_signup(user)
        mfa_challenge: MfaChallengeView | None = self._second_step.offer(
            user, is_new_user, input_data.client_ip_address
        )
        if mfa_challenge is not None:
            return MfaRequiredView(mfa_challenge=mfa_challenge, is_new_user=is_new_user)

        return self._sign_in.open_session(
            user,
            AuthLevel.ONE_FACTOR,
            is_new_user,
            input_data.client_ip_address,
            input_data.user_agent,
            second_factor_suggested=self._owns_a_business(user),
        )

    def _owns_a_business(self, user: UserDocument) -> bool:
        """An owner (of a business or a brand) is asked to set up a second factor."""

        return any(
            member.user_id == user.id and member.role is BusinessMemberRole.OWNER
            for business in self._business_repo.list_by_member(user.id)
            for member in business.members
        ) or any(
            member.user_id == user.id and member.role is BrandMemberRole.BRAND_OWNER
            for brand in self._brand_repo.list_by_member(user.id)
            for member in brand.members
        )

    def _find_or_create_user(
        self,
        challenge: OtpChallengeDocument,
        input_data: VerifyOtpLoginCommand,
        now: Microseconds,
    ) -> tuple[UserDocument, bool]:
        user: UserDocument | None = self._find_user(challenge)
        is_new_user: bool = user is None
        if user is None:
            user = UserDocument(
                login_method=challenge.login_method,
                phone_number=challenge.phone_number,
                email=challenge.email,
                country_code=challenge.country_code,
                locale=challenge.locale,
                signup_attribution=input_data.signup_attribution,
                created_at=now,
            )

        # The first sign-in of an invited account: lapsed invitations end.
        self._lapsed_invitations.remove(user, now)
        user.is_verified = True
        if user.country_code is None:
            user.country_code = challenge.country_code

        user.is_platform_admin = self._platform_admins.role_of(user) is not None
        record_terms_acceptance(
            user, input_data.accepted_terms_version, self._legal_text_registry, now
        )
        user.updated_at = now
        self._user_repo.save(user)
        return user, is_new_user

    def _find_user(self, challenge: OtpChallengeDocument) -> UserDocument | None:
        if challenge.login_method is LoginMethod.PHONE:
            if challenge.phone_number is None:
                return None

            return self._user_repo.find_by_phone_number(challenge.phone_number)

        if challenge.email is None:
            return None

        return self._user_repo.find_by_email(challenge.email)
