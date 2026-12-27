"""Status presentation and client command adapters."""

from __future__ import annotations

from ..client_command_service import ClientCommandPlan, ClientCommandService
from ..presentation import ClientStatusPresenter


class ClientPresentationMixin:
    """Status presentation and client command adapters."""

    def _get_client_command_service(self) -> ClientCommandService:
        service = self.__dict__.get("client_command_service")
        if not isinstance(service, self._client_api.ClientCommandService):
            service = self._create_client_command_service()
            self.client_command_service = service
        return service

    def _get_client_status_presenter(self) -> ClientStatusPresenter:
        presenter = getattr(self, "client_status_presenter", None)
        if not isinstance(presenter, self._client_api.ClientStatusPresenter):
            presenter = self._client_api.ClientStatusPresenter(self)
            self.client_status_presenter = presenter
        return presenter

    def open_bridge_dir(self) -> None:
        self._apply_client_facade_plan(
            self._get_client_command_service().plan_facade_command(
                self._client_api.ClientCommandKind.OPEN_BRIDGE_DIRECTORY,
                self._client_api.FacadeCommandInput(bridge_initialized=self.bridge_dir is not None),
            )
        )

    def open_kh3_mods_dir(self) -> None:
        self._apply_client_facade_plan(
            self._get_client_command_service().plan_facade_command(
                self._client_api.ClientCommandKind.OPEN_KH3_MODS_DIRECTORY,
            )
        )

    def _apply_client_facade_plan(self, plan: ClientCommandPlan) -> bool:
        return self._create_client_command_executor().apply_plan(plan)
